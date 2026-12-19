"""Whole study sessions, from placement to holding, without a browser."""
import json
import sqlite3
import unittest
from fractions import Fraction

from .helpers import AppCase, Service, Store, make_pdf
from syllabusiq import library
from syllabusiq.content import BadContent
from syllabusiq.library import Refused


class Sessions(AppCase):
    def states(self, concept):
        return {s["skill"]: s["state"] for s in self.app.concept_page(concept)["states"]}

    def test_new_learner_goes_to_the_lesson_then_a_fresh_question(self):
        s = self.app.step("projection")
        self.assertEqual((s["do"], s["purpose"]), ("question", "placement"))
        self.app.answer("projection", s["key"], "", "placement", None, 0, False, 5, gave_up=True)
        s = self.app.step("projection")
        self.assertEqual((s["do"], s["stage"]), ("learn", "before"))
        s = self.lesson("projection")
        self.assertEqual((s["do"], s["skill"], s["purpose"]), ("question", "explain", "repair"))
        self.assertEqual(self.reply("projection", step=s)["outcome"], "pass")
        self.assertEqual(self.states("projection"), {"explain": "shown_once", "compute": "not_tested", "reason": "not_tested"})

    def test_strong_start_is_solid_but_other_skills_are_still_tested(self):
        self.reply("projection")
        s = self.app.step("projection")
        self.assertEqual((s["purpose"], s["familiarity"]), ("confirm", "unfamiliar"))
        self.reply("projection", step=s)
        self.assertEqual(self.app.concept("projection")["path"]["path"], "solid")
        self.assertEqual(self.app.step("projection")["skill"], "compute")

    def test_two_weeks_of_study_reach_holding(self):
        self.reply("projection")
        while self.app.step("projection")["do"] == "question":
            self.reply("projection")
        self.assertEqual(set(self.states("projection").values()), {"shown_once"})
        self.assertEqual(self.app.step("projection")["do"], "done")
        self.later(2)
        self.assertTrue(any(t["kind"] == "retest" for t in self.app.today()["today"]))
        for wait in (0, 5):
            self.later(wait)
            while self.app.step("projection")["do"] == "question":
                self.reply("projection")
        self.assertEqual(set(self.states("projection").values()), {"holding"})

    def test_a_miss_is_repaired_then_asked_differently(self):
        self.reply("projection")
        self.reply("projection")
        s = self.app.step("projection")
        bad = self.reply("projection", False, step=s)
        self.assertEqual(bad["outcome"], "miss")
        s = self.app.step("projection")
        self.assertEqual((s["do"], s["attempt"]["id"]), ("repair", bad["id"]))
        self.app.repaired(bad["id"])
        again = self.app.step("projection")
        self.assertEqual((again["purpose"], again["skill"]), ("repair", "compute"))

    def test_two_misses_in_a_row_go_back_to_the_lesson_once(self):
        self.reply("projection", lines=["yes", "no"])
        self.app.repaired(1)
        self.reply("projection", False)
        self.assertEqual(self.app.step("projection")["do"], "learn")
        s = self.lesson("projection")
        self.assertEqual((s["do"], s["skill"]), ("question", "compute"), "two misses on Explain are enough for one day")

    def test_a_hint_makes_it_practice(self):
        self.reply("projection")
        self.reply("projection")
        r = self.reply("projection", hints=1)
        self.assertTrue(r["aided"])
        self.assertEqual(self.states("projection")["compute"], "not_tested")

    def test_no_question_is_asked_twice_while_fresh_ones_remain(self):
        seen = []
        for _ in range(14):
            s = self.app.step("projection", more=True)
            if s["do"] != "question":
                break
            self.assertFalse(s["seen_before"])
            self.assertNotIn(s["key"], seen)
            seen.append(s["key"])
            self.reply("projection", step=s)
            self.later(1)
        self.assertGreater(len(seen), 10)

    def test_faulty_question_is_withdrawn_and_says_nothing(self):
        first = self.app.step("projection")["key"]
        r = self.reply("projection", verdict="faulty")
        self.assertEqual(r["outcome"], "ignored")
        s = self.app.step("projection")
        self.assertEqual(s["purpose"], "placement")
        self.assertNotEqual(s["key"], first)

    def test_draft_questions_need_a_verdict(self):
        s = self.app.step("projection")
        a = self.app.answer("projection", s["key"], "x", "placement", "fairly", 0, False, 9)["attempt"]
        with self.assertRaises(Refused):
            self.app.mark(a["id"], ["yes", "yes"], None, False, None, None, None)

    def test_an_unmarked_answer_comes_back(self):
        s = self.app.step("projection")
        one = self.app.answer("projection", s["key"], "x", "placement", "fairly", 0, False, 9)
        two = self.app.answer("projection", s["key"], "x", "placement", "fairly", 0, False, 9)
        self.assertEqual(one["attempt"]["id"], two["attempt"]["id"])
        self.assertEqual(self.app.step("projection")["do"], "mark")

    def test_rounding_gets_one_correction(self):
        self.reply("projection")
        self.reply("projection")
        s = self.app.step("projection")
        c = next(c for c in self.app._candidates(self.app.concept("projection")) if c["key"] == s["key"])
        near = ", ".join(f"{float(Fraction(a)) + 0.03:.4f}" for a in c["variant"]["answer"])
        send = lambda **k: self.app.answer("projection", s["key"], near, s["purpose"], "fairly", 0, False, 9, **k)
        self.assertEqual(send(), {"close": True})
        self.assertEqual(send(correction=True)["attempt"]["result"], "incorrect")

    def test_disagreeing_keeps_the_original(self):
        r = self.reply("projection", False)
        self.assertEqual(self.app.note(r["id"], "pass")["outcome"], "pass")
        self.assertEqual(self.states("projection")["explain"], "shown_once")
        self.assertEqual(self.app.note(r["id"], "clear")["outcome"], "miss")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.run("UPDATE attempts SET answer = 'changed'")

    def test_corrected_content_puts_old_answers_up_for_review(self):
        self.reply("projection")
        item = self.store.one("SELECT * FROM items WHERE id = 'projection-explain-1'")
        body = json.loads(item["body"]) | {"must_establish": ["a new line"]}
        self.app._put_item("projection", item["id"], item["skill"], item["familiarity"], "written", "pack", body)
        self.assertEqual(self.app.attempts("projection")[0]["outcome"], "review")

    def test_feedback_that_a_question_is_wrong_stops_it_counting(self):
        r = self.reply("projection")
        self.app.add_feedback("wrong", "typo", "study", "projection", "projection-explain-1")
        self.assertEqual(self.app.attempt_view(r["id"])["outcome"], "review")
        self.assertIn("typo", self.app.report())

    def test_report_leaves_answers_out(self):
        self.reply("projection", text="SECRET-ANSWER")
        self.assertNotIn("SECRET-ANSWER", self.app.report())
        self.assertIn("SECRET-ANSWER", json.dumps(self.app.export()))

    def test_drafts_survive_a_restart(self):
        key = self.app.step("projection")["key"]
        self.app.save_draft(key, "half an ans")
        self.store.close()
        self.store = Store(self.folder)
        self.app = Service(self.store, clock=lambda: self.day)
        self.assertEqual(self.app.step("projection")["draft"], "half an ans")


class OwnConcepts(AppCase):
    def make(self, title="Gradient descent", skills=("explain", "compute", "reason")):
        return self.app.create_concept(title, self.subject(), list(skills))

    def test_own_concept_from_reading_to_holding(self):
        c = self.make()
        s = self.app.step(c)
        self.assertEqual((s["do"], s["stage"]), ("learn", "read"))
        s = self.lesson(c)
        self.assertEqual(s["do"], "question")
        self.assertIn("Gradient descent", s["question"])
        for wait in (0, 2, 5):
            self.later(wait)
            while (s := self.app.step(c))["do"] == "question":
                self.reply(c, step=s)
        self.assertEqual({s["state"] for s in self.app.concept_page(c)["states"]}, {"holding"})

    def test_key_points_become_the_marking_list(self):
        c = self.make()
        self.app.learned(c, "read")
        with self.assertRaises(Refused):
            self.app.learned(c, "points")
        self.app.edit_concept(c, points=["Steps go downhill"])
        self.app.learned(c, "points")
        s = self.app.step(c)
        a = self.app.answer(c, s["key"], "x", s["purpose"], "fairly", 0, False, 9)["attempt"]
        self.assertIn("Steps go downhill", a["lines"])

    def test_pasted_questions_come_before_general_prompts_and_are_drafts(self):
        c = self.make()
        self.lesson(c)
        n = self.app.add_questions(c, json.dumps({"questions": [{"skill": "explain", "familiarity": "same", "question": "Why a step size?", "must_show": ["control"]}]}))
        self.assertEqual(n, 1)
        s = self.app.step(c)
        self.assertEqual(s["question"], "Why a step size?")
        self.assertIn("Not checked", s["label"])
        with self.assertRaises(BadContent):
            self.app.add_questions(c, '{"questions": []}')

    def test_ids_with_history_are_never_used_again(self):
        c = self.make()
        self.lesson(c)
        self.reply(c)
        with self.assertRaises(Refused):
            self.app.remove_concept(c)
        self.store.run("DELETE FROM concepts WHERE id = ?", c)
        self.assertNotEqual(self.make(), c)

    def test_prerequisites_cannot_loop(self):
        a, b, c = self.make("A"), self.make("B"), self.make("C")
        self.app.edit_concept(b, needs=[a])
        self.app.edit_concept(c, needs=[b])
        with self.assertRaises(Refused):
            self.app.edit_concept(a, needs=[c])
        self.assertEqual(self.app.concept(a)["needs"], [])

    def test_names_in_any_script(self):
        self.assertTrue(self.make("ಸದಿಶ"))
        self.assertTrue(self.make("線形代数"))


class Books(AppCase):
    def add(self, **more):
        path = make_pdf(self.folder / "in.pdf", **more)
        with open(path, "rb") as f:
            part, sha = library.receive(self.store, f, path.stat().st_size)
        return library.add_pdf(self.store, part, sha, "My Book.pdf", self.subject())

    def test_import_sections_and_concepts(self):
        r = self.add()
        if r["no_reader"]:
            self.skipTest("this Python has neither PyMuPDF nor pypdf")
        b = self.app.book_page(r["book_id"])
        self.assertEqual([(s["title"], s["first_page"], s["last_page"]) for s in b["files"][0]["sections"]], [("1 Vectors", 1, 5), ("2 Matrices", 5, 9), ("3 Vectors", 9, 12)])
        made = self.app.from_sections([s["id"] for s in b["files"][0]["sections"]], self.subject(), ["explain"])
        self.assertEqual((made["made"], made["linked"]), (["vectors", "matrices"], ["vectors"]), "one concept, two places to read")
        self.assertTrue(self.add()["already"])

    def test_removing_a_book_changes_no_progress(self):
        book = self.add()["book_id"]
        f = self.app.library_list()["books"][0]["files"][0]["id"]
        self.app.add_link("projection", f, 2, 3)
        self.reply("projection")
        before = self.app.progress()["concepts"]
        self.app.remove_book(book)
        self.assertEqual(self.app.progress()["concepts"], before)
        self.assertEqual(self.app.links("projection"), [])
        self.assertEqual(list(self.store.library.iterdir()), [])

    def test_links_must_be_inside_the_file(self):
        self.add()
        f = self.app.library_list()["books"][0]["files"][0]
        if f["pages"]:
            with self.assertRaises(Refused):
                self.app.add_link("projection", f["id"], 1, 99)

    def test_printed_page_numbers(self):
        self.assertEqual(library.place({"label_offset": 7}, 87, 88), "pp. 81–82 (PDF 87–88)")
        self.assertEqual(library.place({"label_offset": None, "labels": '["i", "1"]'}, 1, 1), "p. i (PDF 1)")
        self.assertEqual(library.place({"label_offset": None, "labels": None}, 4, 4), "PDF 4")

    def test_bad_files_are_refused_and_leave_nothing(self):
        import io
        for data in (b"", b"hello, not a pdf", b"%PDF-1.4\n" + b"garbage" * 50):
            with self.assertRaises(Refused):
                part, sha = library.receive(self.store, io.BytesIO(data), len(data))
                if library.add_pdf(self.store, part, sha, "x.pdf", self.subject()).get("no_reader"):
                    raise Refused("cannot be told apart without a reader")
        with self.assertRaises(Refused):
            library.receive(self.store, io.BytesIO(b"%PDF-"), 600 * 1024 * 1024)
        self.assertEqual(list(self.store.incoming.iterdir()), [])


class Safety(AppCase):
    def test_backup_restores_every_answer(self):
        self.reply("projection", text="first")
        name = self.store.backup("by-hand").name
        self.reply("projection", text="second")
        self.store.restore(name)
        self.assertEqual([a["answer"] for a in self.app.attempts()], ["first"])
        self.assertEqual(self.store.one("PRAGMA integrity_check")["integrity_check"], "ok")
        self.assertTrue(any("before-restore" in b["name"] for b in self.store.list_backups()))

    def test_bad_backup_changes_nothing(self):
        self.reply("projection", text="keep me")
        (self.store.backups / "bad.db").write_bytes(b"not a database at all" * 100)
        for name in ("bad.db", "missing.db", "../syllabusiq.db"):
            with self.assertRaises(Exception):
                self.store.restore(name)
        self.assertEqual(self.app.attempts()[0]["answer"], "keep me")

    def test_seven_backups_are_kept_and_the_oldest_can_still_be_restored(self):
        self.reply("projection", text="oldest")
        for _ in range(10):
            self.store.backup()
        self.assertEqual(len(self.store.list_backups()), 7)
        self.store.restore(self.store.list_backups()[-1]["name"])
        self.assertEqual(self.app.attempts()[0]["answer"], "oldest")

    def test_failed_migration_is_undone(self):
        import shutil
        extra = self.folder / "migrations"
        shutil.copytree(self.store.migrations, extra)
        (extra / "0002_bad.sql").write_text("CREATE TABLE half (x);\nCREATE TABLE half (x);", "utf-8")
        self.reply("projection", text="safe")
        self.store.close()
        with self.assertRaises(Exception):
            Store(self.folder, extra)
        self.store = Store(self.folder)
        self.assertIsNone(self.store.one("SELECT 1 AS x FROM sqlite_master WHERE name = 'half'"))
        self.assertEqual(self.store.one("SELECT answer FROM attempts")["answer"], "safe")

    def test_edited_migration_is_refused(self):
        import shutil
        extra = self.folder / "migrations"
        shutil.copytree(self.store.migrations, extra)
        first = next(extra.glob("0001*"))
        first.write_text(first.read_text("utf-8") + "\n-- changed\n", "utf-8")
        with self.assertRaises(Exception):
            Store(self.folder, extra)

    def test_delete_everything(self):
        self.reply("projection", text="PRIVATE-PHRASE")
        self.store.backup()
        (self.store.library / "x.pdf").write_bytes(b"PRIVATE-PHRASE")
        self.store.delete_everything()
        self.app.load_packs()
        self.assertEqual(self.app.attempts(), [])
        left = [p for p in self.folder.rglob("*") if p.is_file() and b"PRIVATE-PHRASE" in p.read_bytes()]
        self.assertEqual((left, self.store.list_backups()), ([], []))


if __name__ == "__main__":
    unittest.main()
