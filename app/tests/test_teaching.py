"""Teaching data: opt-in, three separate layers, nothing approved by itself, nothing leaves the data folder."""
import json
import unittest
from pathlib import Path

from .helpers import AppCase
from syllabusiq import teachdata
from syllabusiq.library import Refused


class Teaching(AppCase):
    def kept(self, reply="An eigenvector keeps its direction under the matrix [1]. Why does that matter?", **ask):
        f, fake = self.book(), self.model()
        fake.reply = lambda b: reply
        self.app.teaching.set_capture(True)
        events, m = self.ask(file_id=f, page=3, selection="The residual x minus p is orthogonal to every vector in U.", ask="explain", **ask)
        return f, m, self.app.teaching.nominate(m["id"])

    def test_nothing_is_kept_until_the_owner_switches_it_on(self):
        f, fake = self.book(), self.model()
        events, m = self.ask(file_id=f, page=3, selection="closest to x", ask="explain")
        with self.assertRaises(Refused):
            self.app.teaching.nominate(m["id"])
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM teaching_candidates")["n"], 0)
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM snippets")["n"], 0)

    def test_a_candidate_is_not_an_example_and_raw_messages_stay_raw(self):
        f, m, cid = self.kept()
        self.assertEqual(self.app.teaching.status()["examples"], 0)
        with self.assertRaises(Refused):
            self.app.teaching.export()
        self.assertEqual(self.app.teaching.status()["candidates"], 1)

    def test_approval_needs_the_owner_to_say_they_read_it(self):
        f, m, cid = self.kept()
        with self.assertRaises(Refused):
            self.app.teaching.decide(cid, "approve")
        n = self.app.teaching.decide(cid, "approve", read_and_correct=True)
        self.assertEqual(self.app.teaching.status()["examples"], 1)
        self.assertEqual(self.app.teaching.status()["candidates"], 0)
        self.assertTrue(n)

    def test_an_answer_with_a_false_source_or_quotation_cannot_be_approved_unless_fixed(self):
        f, m, cid = self.kept('The book says "every orthogonal complement is always a subspace of dimension five". See [7].')
        with self.assertRaises(Refused) as e:
            self.app.teaching.decide(cid, "approve", read_and_correct=True)
        self.assertIn("quotation", str(e.exception))
        self.app.teaching.decide(cid, "approve", answer="The residual is orthogonal to U [1]. Why does that make p the closest point?", read_and_correct=True)
        ex = self.app.teaching.examples()[0]
        self.assertTrue(ex["edited"])

    def test_a_hint_that_gives_the_answer_away_is_refused(self):
        f, fake = self.book(), self.model()
        self.app.teaching.set_capture(True)
        fake.reply = lambda b: "The eigenvalues are 4 and 9. Does that help?"
        events, m = self.ask(file_id=f, page=5, question="Find the eigenvalues of [[4,0],[0,9]]", mode="guide")
        # the guard replaces a hint that gives the answer away with the stock hint, which is not a teaching example either
        cid = self.app.teaching.nominate(m["id"])
        with self.assertRaises(Refused):
            self.app.teaching.decide(cid, "approve", read_and_correct=True)

    def test_a_wrong_rating_blocks_approval_until_the_owner_corrects_it(self):
        f, m, cid = self.kept()
        self.app.tutor.rate(m["id"], "wrong")
        c2 = self.store.one("SELECT id FROM teaching_candidates")["id"]
        self.store.run("UPDATE teaching_candidates SET signals = ? WHERE id = ?", json.dumps({"rating": "wrong", "checks": {}}), c2)
        with self.assertRaises(Refused):
            self.app.teaching.decide(c2, "approve", read_and_correct=True)
        self.app.teaching.decide(c2, "approve", answer="The residual is orthogonal to every vector in U [1]. Can you say why that fixes p?", read_and_correct=True)
        self.assertEqual(self.app.teaching.examples()[0]["kind"], "correction")

    def test_export_is_local_filled_in_and_split_without_leaks(self):
        f, m, cid = self.kept()
        self.app.teaching.decide(cid, "approve", read_and_correct=True)
        out = self.app.teaching.export()
        folder = Path(out["folder"])
        self.assertTrue(str(folder).startswith(str(self.store.folder)))
        self.assertTrue((folder.parent / ".gitignore").exists())
        rows = [json.loads(l) for name in ("train.jsonl", "heldout.jsonl") for l in (folder / name).read_text("utf-8").splitlines()]
        self.assertEqual(len(rows), 1)
        roles = [x["role"] for x in rows[0]["messages"]]
        self.assertEqual(roles[0], "system"); self.assertEqual(roles[-2:], ["user", "assistant"])
        self.assertIn("<book>", rows[0]["messages"][-2]["content"])
        self.assertIn("residual", rows[0]["messages"][-2]["content"])
        self.assertNotIn("<<BOOK>>", rows[0]["messages"][-2]["content"])
        self.assertIn("Do not upload", json.loads((folder / "MANIFEST.json").read_text("utf-8"))["notice"])

    def test_the_split_follows_the_page_so_neighbours_never_straddle_it(self):
        self.assertEqual(teachdata.HELDOUT_PERCENT, 20)
        f, m, cid = self.kept()
        a = self.app.teaching.decide(cid, "approve", read_and_correct=True)
        split = self.store.one("SELECT split FROM teaching_examples WHERE id = ?", a)["split"]
        # the same page and book always lands on the same side, whatever the answer says
        _, m2 = self.ask(file_id=f, page=3, selection="Another selection on the same page.", ask="explain")
        c2 = self.app.teaching.nominate(m2["id"])
        b = self.app.teaching.decide(c2, "approve", answer="This is a different answer about the same page [1]. What does it add?", read_and_correct=True)
        self.assertEqual(self.store.one("SELECT split FROM teaching_examples WHERE id = ?", b)["split"], split)

    def test_removing_the_book_removes_its_passages_and_the_example_cannot_be_exported(self):
        f, m, cid = self.kept()
        self.app.teaching.decide(cid, "approve", read_and_correct=True)
        from syllabusiq import library
        self.store.run("DELETE FROM files WHERE id = ?", f)
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM snippets")["n"], 0)
        out = self.app.teaching.export()
        self.assertEqual(out["counts"], {"train": 0, "heldout": 0})
        self.assertEqual(out["skipped_missing_book"], 1)

    def test_passages_are_stored_once_however_many_answers_use_them(self):
        f, m, cid = self.kept()
        _, m2 = self.ask(file_id=f, page=3, selection="The residual x minus p is orthogonal to every vector in U.", ask="simpler")
        self.app.teaching.nominate(m2["id"])
        total = self.store.one("SELECT count(*) AS n FROM snippets")["n"]
        distinct = self.store.one("SELECT count(DISTINCT hash) AS n FROM snippets")["n"]
        self.assertEqual(total, distinct)

    def test_withdraw_and_forget_leave_raw_conversations_alone(self):
        f, m, cid = self.kept()
        n = self.app.teaching.decide(cid, "approve", read_and_correct=True)
        self.app.teaching.withdraw(n)
        self.assertEqual(self.app.teaching.status()["examples"], 0)
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM messages")["n"], 2)
        self.app.teaching.forget_all()
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM snippets")["n"], 0)

    def test_patterns_report_recurring_mistakes_and_how_answers_were_received(self):
        f, m, cid = self.kept()
        self.app.tutor.rate(m["id"], "clear")
        p = self.app.teaching.patterns()
        self.assertEqual(p["answers_rated"][0]["rating"], "clear")
        self.assertIsInstance(p["recurring_mistakes"], list)


from . import test_server


class OverHttp(test_server.Http):
    def test_the_whole_route_from_switch_to_export(self):
        f, fake = self.book(), self.model()
        self.assertFalse(self.ok("GET", "/api/teaching")["capture"])
        events = [json.loads(x) for x in self.ask("POST", "/api/ask", {"mode": "explain", "ask": "explain", "file_id": f, "page": 3, "selection": "closest"})[1].splitlines()]
        mid = events[-1]["message"]["id"]
        self.assertEqual(self.ask("POST", f"/api/messages/{mid}/keep", {})[0].status, 400)
        self.ok("POST", "/api/teaching/capture", {"on": True})
        cid = self.ok("POST", f"/api/messages/{mid}/keep", {})["candidate"]
        self.assertEqual(self.ask("POST", f"/api/teaching/candidates/{cid}", {"verdict": "approve"})[0].status, 400)
        self.ok("POST", f"/api/teaching/candidates/{cid}", {"verdict": "approve", "read_and_correct": True})
        self.assertEqual(self.ok("GET", "/api/teaching")["examples"], 1)
        self.assertTrue(self.ok("POST", "/api/teaching/export", {})["folder"])
        self.assertEqual(self.ask("POST", "/api/teaching/forget", {"word": "no"})[0].status, 400)
        self.assertEqual(self.ask("POST", "/api/teaching/export", {}, headers={"Origin": "http://evil.example"})[0].status, 403)


for name in [n for n in dir(test_server.Http) if n.startswith("test_") and n != "test_the_whole_route_from_switch_to_export"]:
    setattr(OverHttp, name, None)


if __name__ == "__main__":
    unittest.main()
