"""Joins storage, content and the study rules. Every method here is one thing a screen can ask for."""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta

from . import __version__, answers, content, engine, library
from .courses import Courses
from .library import Refused
from .localai import LocalAI
from .reading import Reading
from .research import Research
from .teachdata import TeachingData
from .tutor import Tutor
from .store import Store, now

LEARN_PACK = ("before", "guess", "idea", "example", "read")
LEARN_OWN = ("read", "points")
FEEDBACK = ("confusing", "wrong", "too_hard", "too_easy", "slow", "bug", "idea", "good")


def today() -> date:
    return date.today()


class Service:
    def __init__(self, store: Store, clock=today, ai: LocalAI | None = None, background=False):
        self.s = store
        self.clock = clock
        self.reading = Reading(store, background)
        self.courses = Courses(store, self.reading)
        self.reading.course_pages = self.courses.pages
        self.research = Research(store, self.courses, lambda: self.clock())
        self.ai = ai or LocalAI()
        self.tutor = Tutor(store, self.reading, self.ai, self.courses)
        self.teaching = TeachingData(store)
        self.load_packs()
        self.reading.start()

    def stop(self):
        self.reading.stop()
        self.ai.stop()

    # ------------------------------------------------------------ packs
    def load_packs(self):
        s = self.s
        with s.write():
            if not s.one("SELECT 1 AS x FROM subjects") and s.setting("packs_loaded") is None:
                s.run("INSERT INTO subjects (name, created_at) VALUES ('Linear algebra', ?)", now())
            subject = s.one("SELECT id FROM subjects ORDER BY id LIMIT 1")
            packs = content.packs()
            order = {"projection": 1, "eigenvectors": 2, "svd": 3}
            for p in packs:
                body = {k: p.get(k) for k in ("points", "explanation", "intuition", "prediction", "worked_example", "notation",
                                              "objectives", "prerequisite_checks", "needs_text", "book_links", "written_by")}
                old = s.one("SELECT revision FROM concepts WHERE id = ?", p["id"])
                if old is None:
                    s.run("INSERT INTO concepts (id, title, subject_id, origin, position, revision, body, created_at) VALUES (?,?,?,'pack',?,?,?,?)",
                          p["id"], p["title"], subject and subject["id"], order.get(p["id"], 50), p["revision"], json.dumps(body), now())
                    for n, k in enumerate(p["skills"]):
                        s.run("INSERT INTO concept_skills VALUES (?,?,?)", p["id"], k, n)
                    for name in p.get("aliases", []):
                        s.run("INSERT OR IGNORE INTO concept_names VALUES (?,?)", p["id"], name)
                else:
                    s.run("UPDATE concepts SET title = ?, revision = ?, body = ? WHERE id = ?", p["title"], p["revision"], json.dumps(body), p["id"])
                kept = set()
                for item in p["items"]:
                    kept.add(item["id"])
                    self._put_item(p["id"], item["id"], item["skill"], item["familiarity"],
                                   "numeric" if "variants" in item else "written", "pack", item)
                for gone in s.all("SELECT id FROM items WHERE concept_id = ? AND origin = 'pack'", p["id"]):
                    if gone["id"] not in kept:
                        s.run("UPDATE items SET retired = 1 WHERE id = ?", gone["id"])
            for p in packs:
                for n in p.get("needs", []):
                    s.run("INSERT OR IGNORE INTO needs VALUES (?,?)", p["id"], n)
            s.set("packs_loaded", now())

    def _put_item(self, concept, item_id, skill, familiarity, kind, origin, body) -> bool:
        meaning = content.meaning(body)
        old = self.s.one("SELECT meaning, meaning_revision FROM items WHERE id = ?", item_id)
        if old is None:
            self.s.run("INSERT INTO items (id, concept_id, skill, familiarity, kind, origin, body, meaning, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                       item_id, concept, skill, familiarity, kind, origin, json.dumps(body), meaning, now())
            return True
        revision = old["meaning_revision"] + (old["meaning"] != meaning)
        self.s.run("UPDATE items SET skill=?, familiarity=?, body=?, meaning=?, meaning_revision=?, retired=0 WHERE id=?",
                   skill, familiarity, json.dumps(body), meaning, revision, item_id)
        return False

    # ------------------------------------------------------------ evidence
    def attempts(self, concept_id=None, attempt_id=None) -> list:
        where, args = "", []
        if concept_id is not None:
            where, args = "WHERE a.concept_id = ?", [concept_id]
        elif attempt_id is not None:
            where, args = "WHERE a.id = ?", [attempt_id]
        rows = self.s.all(f"""
            SELECT a.*, m.lines, m.method, m.also_right, m.mistake, m.difficulty, m.id AS mark_id,
              (SELECT decision FROM attempt_notes n WHERE n.attempt_id = a.id ORDER BY n.id DESC LIMIT 1) AS note,
              (SELECT verdict FROM item_checks c WHERE c.item_id = a.item_id AND c.meaning_revision = a.meaning_revision
                 ORDER BY c.id DESC LIMIT 1) AS item_check,
              i.origin AS item_origin, i.meaning_revision AS current_revision,
              (SELECT 1 FROM attempt_tags t WHERE t.attempt_id = a.id) AS repaired
            FROM attempts a
            LEFT JOIN marks m ON m.id = (SELECT max(id) FROM marks WHERE attempt_id = a.id)
            LEFT JOIN items i ON i.id = a.item_id
            {where} ORDER BY a.id""", *args)
        for r in rows:
            r["lines"] = json.loads(r["lines"]) if r["lines"] else []
            r["snapshot"] = json.loads(r["snapshot"])
            mark = {"lines": r["lines"], "method": r["method"], "also_right": r["also_right"]} if r["mark_id"] else None
            r["outcome"] = engine.judge(
                skill=r["skill"], answer_result=r["answer_result"], gave_up=r["gave_up"], mark=mark,
                note=None if r["note"] == "clear" else r["note"], check=r["item_check"],
                needs_check=r["item_origin"] in ("pack", "imported"),
                stale=r["current_revision"] is not None and r["current_revision"] != r["meaning_revision"])
            r["aided"] = bool(r["hints_used"] or r["book_opened"])
        return rows

    @staticmethod
    def _evidence(rows) -> list:
        return [engine.Evidence(
            id=r["id"], skill=r["skill"], key=r["item_key"], day=date.fromisoformat(r["day"]), outcome=r["outcome"],
            aided=r["aided"], seen=bool(r["seen_before"]), familiarity=r["familiarity"], confidence=r["confidence"],
            purpose=r["purpose"], mistake=r["mistake"], difficulty=r["difficulty"], seconds=r["active_seconds"],
            repaired=bool(r["repaired"])) for r in rows]

    def _picture(self) -> dict:
        """Everything needed to judge all concepts at once."""
        rows = self.attempts()
        by_concept = {}
        for r, e in zip(rows, self._evidence(rows)):
            by_concept.setdefault(r["concept_id"], []).append(e)
        every = [e for es in by_concept.values() for e in es]
        keep = engine.retention([(c, e) for c, es in by_concept.items() for e in es])
        return {"by_concept": by_concept, "every": every, "retention": keep,
                "minutes": {k: engine.minutes_for(k, every) for k in engine.SKILLS}}

    def _states(self, concept, picture) -> dict:
        goal = self._goal(concept["subject_id"])
        es = picture["by_concept"].get(concept["id"], [])
        return {k: engine.skill_state(k, es, picture["retention"]["factor"], goal) for k in concept["skills"]}

    def _goal(self, subject_id):
        r = self.s.one("SELECT goal_date FROM subjects WHERE id = ?", subject_id) if subject_id else None
        goal = date.fromisoformat(r["goal_date"]) if r and r["goal_date"] else None
        return goal if goal and goal >= self.clock() else None

    def concept(self, concept_id) -> dict:
        c = self.s.one("SELECT c.*, s.name AS subject FROM concepts c LEFT JOIN subjects s ON s.id = c.subject_id WHERE c.id = ?", concept_id)
        if not c:
            raise Refused("There is no concept with that name any more.")
        c["body"] = json.loads(c["body"])
        c["skills"] = [r["skill"] for r in self.s.all("SELECT skill FROM concept_skills WHERE concept_id = ? ORDER BY position", concept_id)]
        c["path"] = self.s.one("SELECT path, stage FROM paths WHERE concept_id = ?", concept_id)
        c["needs"] = self.s.all("SELECT c.id, c.title FROM needs n JOIN concepts c ON c.id = n.needs_id WHERE n.concept_id = ?", concept_id)
        return c

    def concepts(self) -> list:
        return [self.concept(r["id"]) for r in self.s.all("SELECT id FROM concepts ORDER BY position, title")]

    # ------------------------------------------------------------ questions
    def _candidates(self, concept) -> list:
        rows = self.s.all("""SELECT i.*, (SELECT verdict FROM item_checks c WHERE c.item_id = i.id AND c.meaning_revision = i.meaning_revision
                             ORDER BY c.id DESC LIMIT 1) AS verdict FROM items i WHERE concept_id = ? AND retired = 0 ORDER BY rowid""", concept["id"])
        items = [{**r, "body": json.loads(r["body"]), "generic": False, "fresh_each_time": False} for r in rows if r["verdict"] != "faulty"]
        items += [{**g, "origin": "general", "meaning_revision": 1, "verdict": None}
                  for g in content.general_items(concept["id"], concept["title"], concept["skills"], self._own_points(concept))]
        seen, used = {}, Counter()
        for a in self.s.all("SELECT item_id, item_key, day, gave_up FROM attempts WHERE concept_id = ?", concept["id"]):
            used[a["item_id"]] += 1
            if not a["gave_up"]:                         # giving up does not show the answer
                seen[a["item_key"]] = max(seen.get(a["item_key"], date.min), date.fromisoformat(a["day"]))
        found = []
        for n, item in enumerate(items):
            variants = item["body"].get("variants") or [None]
            for v in variants:
                key = item["id"] + (f"#{v['id']}" if v else f"#{used[item['id']] + 1}" if item["fresh_each_time"] else "")
                found.append({"key": key, "item": item, "variant": v, "skill": item["skill"], "familiarity": item["familiarity"],
                              "generic": item["generic"], "seen_on": seen.get(key), "shown": used[item["id"]], "order": n})
        return found

    @staticmethod
    def _own_points(concept) -> list:
        return [p["text"] for p in concept["body"].get("own_points", [])]

    def step(self, concept_id, more=False) -> dict:
        """What to do now on this concept."""
        concept = self.concept(concept_id)
        picture = self._picture()
        states = self._states(concept, picture)
        head = {"concept": {"id": concept["id"], "title": concept["title"], "subject": concept["subject"], "origin": concept["origin"]}}
        rows = self.attempts(concept_id)
        for r in reversed(rows):                          # an answer that was locked but never marked
            if r["outcome"] == "open":
                return head | {"do": "mark", "attempt": self.attempt_view(r["id"])}
        day = self.clock()
        es = picture["by_concept"].get(concept_id, [])
        misses = Counter(e.skill for e in es if e.day == day and e.outcome == "miss" and not e.aided)
        tested = Counter(e.skill for e in es if e.day == day)
        candidates = self._candidates(concept)

        def pick(skill, purpose):
            pool = [c for c in candidates if c["skill"] == skill]
            return engine.choose_question(pool, purpose=purpose, state=states[skill], today=day, level=engine.difficulty_level(es, skill))

        can = {k: pick(k, "first")[0] is not None for k in concept["skills"]}
        path = concept["path"]
        if path is None and concept["origin"] == "own" and not self._own_points(concept) and not rows:
            self._set_path(concept_id, "learn", "", "rules")     # nothing to place you with yet
            path = {"path": "learn", "stage": ""}
        do = engine.next_step(path=path, skills=concept["skills"], states=states, misses_today=misses, tested_today=tested,
                              has_question=can, today=day, wants_more=more)
        if do["do"] == "learn":
            if path is None:
                self._set_path(concept_id, "learn", "", "rules")
            return head | self._learn_screen(concept, (path or {}).get("stage", ""))
        if do["do"] == "repair":
            return head | self._repair_screen(concept, do["attempt"], rows)
        if do["do"] == "question":
            chosen, seen = pick(do["skill"], do["purpose"])
            return head | {"do": "question"} | self._question(concept, chosen, do["purpose"], seen)
        return head | {"do": do["do"], "blocked": do["skills"]} | self._summary(concept, states, es)

    def _question(self, concept, c, purpose, seen) -> dict:
        body, item = c["item"]["body"], c["item"]
        points = concept["body"].get("points") or {}
        draft = self.s.one("SELECT text FROM drafts WHERE item_key = ?", c["key"])
        checked = item["verdict"] == "sound"
        label = {"pack": "Checked by you" if checked else "Draft written by AI. No person has checked it yet",
                 "imported": "Checked by you" if checked else f"Written by {body['written_by']}. Not checked yet" if body.get("written_by") else "Pasted in. Not checked yet",
                 "own": "Your own question", "general": "General prompt. You compare with your source"}[item["origin"]]
        return {"key": c["key"], "skill": c["skill"], "purpose": purpose, "familiarity": c["familiarity"], "seen_before": seen,
                "question": content.question_text(body, c["variant"]), "numeric": c["variant"] is not None,
                "hints": [points[p]["hint"] for p in body.get("essential") or [] if points.get(p, {}).get("hint")],
                "draft": draft["text"] if draft else "", "label": label, "minutes": self._picture()["minutes"][c["skill"]],
                "notation": self._notation(concept) if item["origin"] == "pack" else None}

    @staticmethod
    def _notation(concept):
        n = concept["body"].get("notation")
        return {"setting": n.get("setting", ""), "symbols": n.get("symbols", {})} if n else None

    # ------------------------------------------------------------ answering
    def answer(self, concept_id, key, text, purpose, confidence, hints, book_opened, seconds, correction=False, gave_up=False) -> dict:
        concept = self.concept(concept_id)
        for r in self.attempts(concept_id):
            if r["outcome"] == "open" and r["item_key"] == key:         # sent twice
                return {"attempt": self.attempt_view(r["id"])}
        c = next((c for c in self._candidates(concept) if c["key"] == key), None)
        if c is None:
            raise Refused("This question is no longer in use. Go back and start again.")
        if not gave_up and not text.strip():
            raise Refused("Write something first, even a few words. If you worked on paper, say what you concluded.")
        body, variant, result = c["item"]["body"], c["variant"], "not_applicable"
        if variant and not gave_up:
            try:
                result = answers.check(text, variant["answer"], body["check"], body["tolerance"])
            except answers.Unreadable as e:
                raise Refused(str(e)) from None
            if result == "close":
                if not correction:
                    return {"close": True}
                result = "incorrect"
        item, day = c["item"], self.clock()
        points = concept["body"].get("points") or {}
        snapshot = {"question": content.question_text(body, variant), "must_establish": body.get("must_establish") or [],
                    "model_solution": body.get("model_solution") or "", "also_valid": body.get("also_valid") or [],
                    "not_enough": body.get("not_enough", ""), "illustration": body.get("illustration", ""),
                    "method": body.get("method", ""), "answer": variant and variant["answer"], "solution": (variant or {}).get("solution", ""),
                    "essential": [{"id": p, "text": points[p]["text"], "hint": points[p].get("hint", ""), "misconception": points[p].get("misconception", "")}
                                  for p in body.get("essential") or [] if p in points],
                    "origin": item["origin"], "written_by": body.get("written_by", ""), "concept_title": concept["title"]}
        with self.s.write() as s:
            attempt = s.run("""INSERT INTO attempts (concept_id, skill, item_id, item_key, meaning_revision, snapshot, purpose, familiarity,
                seen_before, gave_up, answer, confidence, hints_used, book_opened, active_seconds, answer_result, corrected_rounding, at, day)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                concept_id, c["skill"], item["id"], key, item["meaning_revision"], json.dumps(snapshot),
                {"confirm": "placement"}.get(purpose, purpose), c["familiarity"], int(c["seen_on"] is not None), int(gave_up), text,
                confidence, hints, int(book_opened), max(0, min(int(seconds), 3600)), result, int(correction), now(), day.isoformat()).lastrowid
            s.run("DELETE FROM drafts WHERE item_key = ?", key)
            if gave_up:
                self._after(concept, attempt)
        return {"attempt": self.attempt_view(attempt)}

    def mark(self, attempt_id, lines, method, also_right, mistake, difficulty, verdict) -> dict:
        r = self._attempt(attempt_id)
        wanted = len(r["snapshot"]["must_establish"])
        if r["gave_up"]:
            raise Refused("There is nothing to mark here.")
        if r["answer_result"] == "not_applicable":
            if len(lines) != wanted or any(v not in ("yes", "partly", "no") for v in lines):
                raise Refused("Answer every line first.")
        elif method not in ("valid", "invalid", "unsure"):
            raise Refused("Say whether your method was valid.")
        else:
            lines = []
        if r["item_origin"] in ("pack", "imported") and r["item_check"] is None and not verdict:
            raise Refused("Say whether the question itself is sound. No person has checked it yet.")
        first_time = r["mark_id"] is None
        with self.s.write() as s:
            s.run("INSERT INTO marks (attempt_id, lines, method, also_right, mistake, difficulty, at) VALUES (?,?,?,?,?,?,?)",
                  attempt_id, json.dumps(lines), method, int(also_right), mistake, difficulty, now())
            if verdict:
                self._check_item(r, verdict)
            if first_time:
                self._after(self.concept(r["concept_id"]), attempt_id)
        return self.attempt_view(attempt_id)

    def _check_item(self, r, verdict, note=""):
        self.s.run("INSERT INTO item_checks (item_id, meaning_revision, verdict, note, at) VALUES (?,?,?,?,?)",
                   r["item_id"], r["meaning_revision"], verdict, note, now())

    def _after(self, concept, attempt_id):
        """Move between the paths once an attempt has been judged."""
        rows = self.attempts(concept["id"])
        r = next(x for x in rows if x["id"] == attempt_id)
        path, outcome = concept["path"], r["outcome"]
        if outcome == "ignored":                          # a faulty question says nothing about you
            return
        if outcome == "pass" and r["aided"]:
            outcome = "helped"
        if path is None:
            if outcome == "pass":
                self._set_path(concept["id"], "revise", f"confirm:{r['skill']}", "placement")
            elif outcome == "miss" and not any(v in ("yes", "partly") for v in r["lines"]):
                self._set_path(concept["id"], "learn", "", "placement")
            else:
                self._set_path(concept["id"], "revise", "done", "placement")
        elif path["stage"].startswith("confirm:"):
            self._set_path(concept["id"], "solid" if outcome == "pass" else "revise", "done", "placement")
        elif outcome == "miss":
            counted = [x for x in rows if x["outcome"] in ("pass", "miss") and not x["aided"]][-2:]
            learned = self.s.one("SELECT max(day) AS d FROM activity WHERE concept_id = ? AND kind = 'learn_done'", concept["id"])["d"]
            recent = learned and (self.clock() - date.fromisoformat(learned)).days < 7
            if len(counted) == 2 and all(x["outcome"] == "miss" for x in counted) and not recent:
                self._set_path(concept["id"], "learn", "", "rules")

    def _set_path(self, concept_id, path, stage, by):
        self.s.run("""INSERT INTO paths VALUES (?,?,?,?,?) ON CONFLICT(concept_id) DO UPDATE SET path=excluded.path, stage=excluded.stage,
                      chosen_by=excluded.chosen_by, at=excluded.at""", concept_id, path, stage, by, now())

    def choose_path(self, concept_id, choice):
        self.concept(concept_id)
        with self.s.write():
            if choice == "basics":
                self._set_path(concept_id, "learn", "", "you")
            elif choice == "know":
                self._set_path(concept_id, "revise", "done", "you")
            else:
                raise Refused("Unknown choice.")

    def _attempt(self, attempt_id) -> dict:
        rows = self.attempts(attempt_id=attempt_id)
        if not rows:
            raise Refused("That answer does not exist.")
        return rows[0]

    def attempt_view(self, attempt_id) -> dict:
        r = self._attempt(attempt_id)
        snap = r["snapshot"]
        needs_check = r["item_origin"] in ("pack", "imported") and r["item_check"] is None
        missed = [line for line, v in zip(snap["must_establish"], r["lines"]) if v != "yes"]
        return {"id": r["id"], "concept_id": r["concept_id"], "title": snap["concept_title"], "skill": r["skill"], "answer": r["answer"],
                "question": snap["question"], "lines": snap["must_establish"], "marked": r["lines"], "method": r["method"],
                "model_solution": snap["model_solution"], "also_valid": snap["also_valid"], "not_enough": snap["not_enough"],
                "illustration": snap["illustration"], "numeric": snap["answer"] is not None, "result": r["answer_result"],
                "right_answer": content.show(snap["answer"]) if snap["answer"] else None, "solution": snap["solution"], "how": snap["method"],
                "origin": snap["origin"], "written_by": snap.get("written_by", ""), "needs_check": needs_check, "item_check": r["item_check"], "outcome": r["outcome"],
                "aided": r["aided"], "seen_before": bool(r["seen_before"]), "gave_up": bool(r["gave_up"]), "confidence": r["confidence"],
                "missed": missed, "mistake": r["mistake"], "difficulty": r["difficulty"], "note": None if r["note"] == "clear" else r["note"],
                "also_right": bool(r["also_right"]), "familiarity": r["familiarity"], "day": r["day"], "purpose": r["purpose"],
                "after": self._after_text(r) if r["outcome"] != "open" else None,
                "stale": r["current_revision"] is not None and r["current_revision"] != r["meaning_revision"]}

    def _after_text(self, r) -> dict:
        concept = self.concept(r["concept_id"])
        if r["skill"] not in concept["skills"]:
            return {"state": "not_tested", "due": None}
        st = self._states(concept, self._picture())[r["skill"]]
        return {"state": st.state, "due": st.due and st.due.isoformat(), "reasons": st.reasons,
                "path": concept["path"] and concept["path"]["path"], "stage": concept["path"] and concept["path"]["stage"]}

    def note(self, attempt_id, decision, reason="", verdict=None):
        r = self._attempt(attempt_id)
        with self.s.write() as s:
            if verdict:
                if r["item_origin"] is None:
                    raise Refused("General prompts are not checked as questions.")
                self._check_item(r, verdict)
            else:
                s.run("INSERT INTO attempt_notes (attempt_id, decision, reason, at) VALUES (?,?,?,?)", attempt_id, decision, reason, now())
        return self.attempt_view(attempt_id)

    def save_draft(self, key, text):
        if text:
            self.s.run("INSERT INTO drafts VALUES (?,?,?) ON CONFLICT(item_key) DO UPDATE SET text=excluded.text, at=excluded.at", key, text, now())
        else:
            self.s.run("DELETE FROM drafts WHERE item_key = ?", key)

    # ------------------------------------------------------------ learning and repair
    def _stages(self, concept) -> list:
        if concept["origin"] == "own":
            return list(LEARN_OWN)
        have = {"before": concept["body"].get("prerequisite_checks"), "guess": concept["body"].get("prediction"),
                "idea": concept["body"].get("explanation"), "example": concept["body"].get("worked_example"), "read": True}
        return [k for k in LEARN_PACK if have[k]]

    def _learn_screen(self, concept, stage) -> dict:
        stages = self._stages(concept)
        stage = stage if stage in stages else stages[0]
        b = concept["body"]
        screen = {"do": "learn", "stage": stage, "number": stages.index(stage) + 1, "of": len(stages),
                  "written_by": b.get("written_by", "")}
        if stage == "before":
            screen["checks"] = b["prerequisite_checks"]
            screen["needs_text"] = b.get("needs_text", [])
        elif stage == "guess":
            screen |= b["prediction"]
        elif stage == "idea":
            screen |= {"text": b["explanation"]["text"], "intuition": b.get("intuition", []),
                       "points": [p["text"] for p in b["points"].values()]}
        elif stage == "example":
            screen |= b["worked_example"]
        elif stage == "read":
            screen |= {"links": self.links(concept["id"]), "suggested": self.suggested(concept), "own": concept["origin"] == "own",
                       "objectives": b.get("objectives", [])}
        elif stage == "points":
            screen |= {"points_now": self._own_points(concept), "links": self.links(concept["id"])}
        return screen

    def learned(self, concept_id, stage):
        concept = self.concept(concept_id)
        stages = self._stages(concept)
        if stage not in stages:
            raise Refused("That step does not exist.")
        if stage == "points" and not self._own_points(concept):
            raise Refused("Write at least one key point. Your answers are marked against them.")
        n = stages.index(stage) + 1
        with self.s.write() as s:
            if n < len(stages):
                self._set_path(concept_id, "learn", stages[n], "rules")
            else:
                self._set_path(concept_id, "learn", "done", "rules")
                s.run("INSERT INTO activity (concept_id, kind, seconds, at, day) VALUES (?,'learn_done',0,?,?)", concept_id, now(), self.clock().isoformat())
                s.run("INSERT OR IGNORE INTO attempt_tags SELECT id, ? FROM attempts WHERE concept_id = ?", now(), concept_id)

    def _repair_screen(self, concept, attempt_id, rows) -> dict:
        view = self.attempt_view(attempt_id)
        snap = next(r for r in rows if r["id"] == attempt_id)["snapshot"]
        waiting = []
        if sum(1 for r in rows if r["outcome"] == "miss" and not r["aided"]) >= 2:
            picture = self._picture()
            for n in concept["needs"]:
                need = self.concept(n["id"])
                if not self._shown(need, self._states(need, picture)):
                    waiting.append({"id": n["id"], "title": n["title"]})
        return {"do": "repair", "attempt": view, "essential": snap["essential"], "links": self.links(concept["id"]),
                "suggested": self.suggested(concept), "waiting_for": waiting,
                "own_points": self._own_points(concept) if snap["origin"] == "general" else []}

    def repaired(self, attempt_id):
        self._attempt(attempt_id)
        self.s.run("INSERT OR IGNORE INTO attempt_tags VALUES (?,?)", attempt_id, now())

    def _summary(self, concept, states, es) -> dict:
        day = self.clock()
        return {"shown_today": sorted({e.skill for e in es if e.day == day and e.outcome == "pass" and e.counts and not e.seen}, key=engine.SKILLS.index),
                "states": self._state_rows(concept, states),
                "never": [k for k in concept["skills"] if states[k].state == "not_tested"]}

    @staticmethod
    def _shown(concept, states) -> bool:
        return any(s.state in ("shown_once", "holding") for s in states.values())

    def _state_rows(self, concept, states) -> list:
        return [{"skill": k, "state": s.state, "due": s.due and s.due.isoformat(), "due_now": bool(s.due and s.due <= self.clock()),
                 "passes": s.passes, "misses": s.misses, "practice": s.practice, "in_review": s.in_review, "unfamiliar": s.unfamiliar,
                 "reasons": s.reasons} for k, s in ((k, states[k]) for k in concept["skills"])]

    # ------------------------------------------------------------ today
    def _plan(self, minutes) -> dict:
        picture, day, rows = self._picture(), self.clock(), []
        all_concepts = [c for c in self.concepts() if c["status"] == "active"]
        states = {c["id"]: self._states(c, picture) for c in all_concepts}
        by_id = {c["id"]: c for c in all_concepts}
        for n, c in enumerate(all_concepts):
            es = picture["by_concept"].get(c["id"], [])
            rows.append({"id": c["id"], "title": c["title"], "path": c["path"], "skills": c["skills"], "states": states[c["id"]], "order": n,
                         "goal": self._goal(c["subject_id"]), "started": bool(c["path"] or es),
                         "waiting_for": [x["title"] for x in c["needs"] if x["id"] in by_id and not self._shown(by_id[x["id"]], states[x["id"]])],
                         "misses_today": Counter(e.skill for e in es if e.day == day and e.outcome == "miss" and not e.aided)})
        p = engine.plan(rows, today=day, minutes=minutes, minutes_by_skill=picture["minutes"])
        for t in p["today"] + p["later"]:
            t["subject"] = by_id[t["concept"]]["subject"]
        return p

    def today(self, minutes=None) -> dict:
        usual = int(self.s.setting("daily_minutes", 45))
        p = self._plan(minutes or usual)
        day = self.clock()
        last = self.s.one("SELECT max(day) AS d FROM attempts WHERE day < ?", day.isoformat())["d"]
        away = (day - date.fromisoformat(last)).days if last else 0
        open_reviews = sum(1 for r in self.attempts() if r["outcome"] == "review")
        return p | {"date": day.isoformat(), "usual_minutes": usual, "away": away if away >= 7 else 0, "first_time": last is None
                    and not self.s.one("SELECT 1 AS x FROM attempts"), "needs_review": open_reviews,
                    "answered_today": self.s.one("SELECT count(*) AS n FROM attempts WHERE day = ?", day.isoformat())["n"],
                    "has_books": bool(self.s.one("SELECT 1 AS x FROM files")), "reading": self.reading.recent(),
                    "hard": self.hard()}

    def hard(self) -> list:
        """What you said is still hard, newest first."""
        return self.s.all("""SELECT d.id, d.file_id, d.page, d.concept_id, d.text, d.at, b.title AS book FROM difficulties d LEFT JOIN files f ON f.id = d.file_id
                             LEFT JOIN books b ON b.id = f.book_id WHERE d.status = 'open' ORDER BY d.id DESC LIMIT 12""")

    def started(self, concept_id, source):
        """Keep what was offered beside what was chosen, so that the rules can be judged later."""
        self.concept(concept_id)
        p = self._plan(int(self.s.setting("daily_minutes", 45)))
        offered = [{k: t[k] for k in ("concept", "kind", "skill", "score")} for t in p["today"] + p["later"]][:30]
        top = p["today"][0]["concept"] if p["today"] else None
        self.s.run("INSERT INTO decisions (policy, at, day, candidates, recommended, chosen, propensity) VALUES (?,?,?,?,?,?,?)",
                   engine.POLICY, now(), self.clock().isoformat(), json.dumps(offered), top, concept_id,
                   1.0 if source == "plan" and top == concept_id else None)

    # ------------------------------------------------------------ concepts
    def concept_list(self) -> dict:
        picture = self._picture()
        return {"subjects": self.subjects(), "concepts": [
            {"id": c["id"], "title": c["title"], "subject_id": c["subject_id"], "status": c["status"], "origin": c["origin"],
             "names": [r["name"] for r in self.s.all("SELECT name FROM concept_names WHERE concept_id = ?", c["id"])],
             "path": c["path"] and c["path"]["path"], "links": len(self.links(c["id"])),
             "states": self._state_rows(c, self._states(c, picture))} for c in self.concepts()]}

    def concept_page(self, concept_id) -> dict:
        c = self.concept(concept_id)
        states = self._states(c, self._picture())
        items = self.s.all("""SELECT i.skill, i.kind, i.origin, i.retired, (SELECT verdict FROM item_checks k WHERE k.item_id = i.id AND
                     k.meaning_revision = i.meaning_revision ORDER BY k.id DESC LIMIT 1) AS verdict FROM items i WHERE concept_id = ?""", concept_id)
        live = [i for i in items if not i["retired"] and i["verdict"] != "faulty"]
        fresh = Counter(x["skill"] for x in self._candidates(c) if x["seen_on"] is None and not x["generic"])
        return {"id": c["id"], "title": c["title"], "subject_id": c["subject_id"], "subject": c["subject"], "origin": c["origin"], "status": c["status"],
                "skills": c["skills"], "path": c["path"], "needs": c["needs"], "needs_text": c["body"].get("needs_text", []),
                "leads_to": self.s.all("SELECT c.id, c.title FROM needs n JOIN concepts c ON c.id = n.concept_id WHERE n.needs_id = ?", concept_id),
                "states": self._state_rows(c, states), "links": self.links(concept_id), "suggested": self.suggested(c),
                "own_points": self._own_points(c), "names": [r["name"] for r in self.s.all("SELECT name FROM concept_names WHERE concept_id = ?", concept_id)],
                "questions": {"total": len(live), "checked": sum(i["verdict"] == "sound" for i in live), "faulty": len(items) - len(live),
                              "unused": dict(fresh)},
                "attempts": [{k: r[k] for k in ("id", "skill", "day", "outcome", "aided", "seen_before", "confidence", "gave_up")} | {"question": r["snapshot"]["question"]}
                             for r in reversed(self.attempts(concept_id))]}

    def subjects(self) -> list:
        return self.s.all("SELECT id, name, goal_date FROM subjects ORDER BY position, id")

    def add_subject(self, name, goal_date=None) -> int:
        if self.s.one("SELECT 1 AS x FROM subjects WHERE lower(name) = lower(?)", name):
            raise Refused("You already have a subject with that name.")
        return self.s.run("INSERT INTO subjects (name, goal_date, created_at) VALUES (?,?,?)", name, goal_date, now()).lastrowid

    def edit_subject(self, subject_id, name, goal_date):
        if self.s.one("SELECT 1 AS x FROM subjects WHERE lower(name) = lower(?) AND id <> ?", name, subject_id):
            raise Refused("You already have a subject with that name.")
        self.s.run("UPDATE subjects SET name = ?, goal_date = ? WHERE id = ?", name, goal_date, subject_id)

    def remove_subject(self, subject_id):
        if self.s.one("SELECT 1 AS x FROM concepts WHERE subject_id = ?", subject_id):
            raise Refused("Move or remove its concepts first. Nothing was removed.")
        self.s.run("DELETE FROM subjects WHERE id = ?", subject_id)

    def add_concept(self, title, subject_id, skills, body=None) -> str:
        base = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()).strip("-")[:60] or "concept"
        concept_id, n = base, 2
        while self.s.one("SELECT 1 AS x FROM concepts WHERE id = ? UNION SELECT 1 FROM attempts WHERE concept_id = ?", concept_id, concept_id):
            concept_id, n = f"{base}-{n}", n + 1           # an ID that has history is never used again
        last = self.s.one("SELECT coalesce(max(position), 0) AS p FROM concepts")["p"]
        self.s.run("INSERT INTO concepts (id, title, subject_id, origin, position, body, created_at) VALUES (?,?,?,'own',?,?,?)",
                   concept_id, title, subject_id, last + 1, json.dumps(body or {}), now())
        for n, k in enumerate(skills):
            self.s.run("INSERT INTO concept_skills VALUES (?,?,?)", concept_id, k, n)
        return concept_id

    def create_concept(self, title, subject_id, skills) -> str:
        if self._same_title(title):
            raise Refused("You already have a concept with that name.")
        with self.s.write():
            return self.add_concept(title, subject_id, skills)

    def _same_title(self, title):
        return self.s.one("""SELECT id FROM concepts WHERE lower(title) = lower(?)
                             UNION SELECT concept_id FROM concept_names WHERE lower(name) = lower(?)""", title, title)

    def from_sections(self, section_ids, subject_id, skills) -> dict:
        """One concept per ticked section. If the concept exists already, the section becomes another place to read it."""
        made, linked = [], []
        with self.s.write() as s:
            for section_id in section_ids:
                sec = s.one("SELECT * FROM sections WHERE id = ?", section_id)
                if not sec:
                    raise Refused("One of those sections no longer exists. Nothing was added.")
                title = re.sub(r"^\s*(?:chapter|section)?\s*[0-9]+(?:\.[0-9]+)*\.?[\s:–-]+", "", sec["title"], flags=re.I).strip() or sec["title"]
                old = self._same_title(title)
                concept_id = old["id"] if old else self.add_concept(title, subject_id, skills)
                (linked if old else made).append(concept_id)
                if not s.one("SELECT 1 AS x FROM source_links WHERE concept_id=? AND file_id=? AND first_page=?", concept_id, sec["file_id"], sec["first_page"]):
                    s.run("INSERT INTO source_links (concept_id, file_id, label, first_page, last_page, created_at) VALUES (?,?,?,?,?,?)",
                          concept_id, sec["file_id"], sec["title"], sec["first_page"], sec["last_page"], now())
        return {"made": made, "linked": linked}

    def edit_concept(self, concept_id, *, title=None, subject_id=None, skills=None, status=None, first=False, needs=None, points=None, names=None):
        c = self.concept(concept_id)
        with self.s.write() as s:
            if title and title != c["title"]:
                if c["origin"] == "pack":
                    raise Refused("Prepared concepts keep their name. Add another name instead.")
                s.run("UPDATE concepts SET title = ? WHERE id = ?", title, concept_id)
            if subject_id:
                s.run("UPDATE concepts SET subject_id = ? WHERE id = ?", subject_id, concept_id)
            if status:
                s.run("UPDATE concepts SET status = ? WHERE id = ?", status, concept_id)
            if first:
                s.run("UPDATE concepts SET position = (SELECT min(position) - 1 FROM concepts), status = 'active' WHERE id = ?", concept_id)
            if skills:
                s.run("DELETE FROM concept_skills WHERE concept_id = ?", concept_id)
                for n, k in enumerate(skills):
                    s.run("INSERT INTO concept_skills VALUES (?,?,?)", concept_id, k, n)
            if names is not None:
                s.run("DELETE FROM concept_names WHERE concept_id = ?", concept_id)
                for name in names:
                    s.run("INSERT OR IGNORE INTO concept_names VALUES (?,?)", concept_id, name)
            if needs is not None:
                s.run("DELETE FROM needs WHERE concept_id = ?", concept_id)
                for other in needs:
                    if other == concept_id or self._depends(other, concept_id):
                        raise Refused("Those two would each need the other. Nothing was changed.")
                    s.run("INSERT OR IGNORE INTO needs VALUES (?,?)", concept_id, other)
            if points is not None:
                body = c["body"] | {"own_points": [{"text": p} for p in points]}
                s.run("UPDATE concepts SET body = ? WHERE id = ?", json.dumps(body), concept_id)

    def _depends(self, start, target) -> bool:
        return bool(self.s.one("""WITH RECURSIVE up(id) AS (SELECT ? UNION SELECT needs_id FROM needs JOIN up ON needs.concept_id = up.id)
                                  SELECT 1 AS x FROM up WHERE id = ?""", start, target))

    def remove_concept(self, concept_id):
        c = self.concept(concept_id)
        if c["origin"] == "pack" or self.attempts(concept_id):
            raise Refused("This concept has prepared questions or past answers. Put it aside instead, and nothing is lost.")
        self.s.run("DELETE FROM concepts WHERE id = ?", concept_id)

    def add_questions(self, concept_id, text) -> int:
        self.concept(concept_id)
        items = content.read_question_set(text, concept_id)
        return self._add_items(concept_id, items, "imported")

    def add_question(self, concept_id, q) -> int:
        self.concept(concept_id)
        return self._add_items(concept_id, [content.own_item(q, concept_id)], "own")

    def _add_items(self, concept_id, items, origin) -> int:
        with self.s.write() as s:
            new = sum(self._put_item(concept_id, i["id"], i["skill"], i["familiarity"], i["kind"], origin, i["body"]) for i in items)
            have = {r["skill"] for r in s.all("SELECT skill FROM concept_skills WHERE concept_id = ?", concept_id)}
            for k in engine.SKILLS:
                if k not in have and any(i["skill"] == k for i in items):
                    s.run("INSERT INTO concept_skills VALUES (?,?,(SELECT coalesce(max(position),0)+1 FROM concept_skills WHERE concept_id = ?))", concept_id, k, concept_id)
        return new

    def drafting_prompt(self, concept_id) -> str:
        c = self.concept(concept_id)
        points = self._own_points(c) or [p["text"] for p in (c["body"].get("points") or {}).values()]
        return content.drafting_prompt(c["title"], c["skills"], points)

    # ------------------------------------------------------------ library
    def links(self, concept_id) -> list:
        rows = self.s.all("""SELECT l.id, l.label, l.first_page, l.last_page, l.file_id, b.title AS book, b.edition, f.labels, f.label_offset, f.pages
                             FROM source_links l JOIN files f ON f.id = l.file_id JOIN books b ON b.id = f.book_id
                             WHERE l.concept_id = ? ORDER BY l.id""", concept_id)
        return [{k: r[k] for k in ("id", "label", "first_page", "last_page", "file_id", "book", "edition")}
                | {"place": library.place(r, r["first_page"], r["last_page"])} for r in rows]

    def suggested(self, concept) -> list:
        """Places a pack knows, only for that exact file, and only until you accept them."""
        found = []
        have = {(x["file_id"], x["first_page"]) for x in self.links(concept["id"])}
        for b in concept["body"].get("book_links") or []:
            for sec in self.s.all("SELECT s.*, b.title AS book, f.labels, f.label_offset FROM sections s JOIN files f ON f.id = s.file_id JOIN books b ON b.id = f.book_id WHERE s.file_id = ?", b["file_sha256"]):
                if sec["title"].split(" ")[0] == b["section"] and (sec["file_id"], sec["first_page"]) not in have:
                    found.append({"section_id": sec["id"], "label": sec["title"], "book": sec["book"], "place": library.place(sec, sec["first_page"], sec["last_page"])})
        return found

    def add_link(self, concept_id, file_id, first, last, label="", section_id=None):
        self.concept(concept_id)
        if section_id:
            sec = self.s.one("SELECT * FROM sections WHERE id = ?", section_id)
            if not sec:
                raise Refused("That section no longer exists.")
            file_id, first, last, label = sec["file_id"], sec["first_page"], sec["last_page"], sec["title"]
        f = self.s.one("SELECT pages FROM files WHERE id = ?", file_id)
        if not f:
            raise Refused("That file is not in your library.")
        if first < 1 or last < first or (f["pages"] and last > f["pages"]):
            raise Refused(f"Pages must be between 1 and {f['pages']}, counted from the start of the PDF." if f["pages"] else "Those pages are not valid.")
        self.s.run("INSERT INTO source_links (concept_id, file_id, label, first_page, last_page, created_at) VALUES (?,?,?,?,?,?)",
                   concept_id, file_id, label, first, last, now())

    def library_list(self) -> dict:
        books = self.s.all("SELECT * FROM books ORDER BY title")
        for b in books:
            b["course"] = bool(self.s.one("SELECT 1 AS x FROM courses c JOIN files f ON f.id = c.file_id WHERE f.book_id = ?", b["id"]))
            b["files"] = self.s.all("SELECT id, pages, bytes, text_layer, label_offset, (labels IS NOT NULL) AS has_labels, (SELECT count(*) FROM sections WHERE file_id = files.id) AS sections FROM files WHERE book_id = ?", b["id"])
            for f in b["files"]:
                f["text"] = self.reading.status(f["id"])
                f["read"] = self.s.one("SELECT count(*) AS n FROM page_reads WHERE file_id = ? AND seconds >= 20", f["id"])["n"]
            b["shelves"] = self.s.all("SELECT subject_id, role FROM shelves WHERE book_id = ?", b["id"])
            b["concepts"] = self.s.one("SELECT count(DISTINCT concept_id) AS n FROM source_links l JOIN files f ON f.id = l.file_id WHERE f.book_id = ?", b["id"])["n"]
        return {"subjects": self.subjects(), "books": books, "courses": self.courses.listing()}

    def book_page(self, book_id) -> dict:
        b = self.s.one("SELECT * FROM books WHERE id = ?", book_id)
        if not b:
            raise Refused("That book is not in your library.")
        b["shelves"] = self.s.all("SELECT subject_id, role FROM shelves WHERE book_id = ?", book_id)
        b["files"] = []
        for f in self.s.all("SELECT * FROM files WHERE book_id = ?", book_id):
            linked = {}
            for r in self.s.all("SELECT l.first_page, c.id, c.title FROM source_links l JOIN concepts c ON c.id = l.concept_id WHERE l.file_id = ?", f["id"]):
                linked.setdefault(r["first_page"], []).append({"id": r["id"], "title": r["title"]})
            b["files"].append({"id": f["id"], "pages": f["pages"], "text_layer": f["text_layer"], "label_offset": f["label_offset"], "has_labels": bool(f["labels"]),
                               "sections": [{"id": r["id"], "level": r["level"], "title": r["title"], "first_page": r["first_page"], "last_page": r["last_page"],
                                             "place": library.place(f, r["first_page"], r["last_page"]), "concepts": linked.get(r["first_page"], [])}
                                            for r in self.s.all("SELECT * FROM sections WHERE file_id = ? ORDER BY position", f["id"])]})
        return b | {"subjects": self.subjects()}

    def edit_book(self, book_id, title, edition, kind, shelves, label_offset):
        with self.s.write() as s:
            s.run("UPDATE books SET title=?, edition=?, kind=? WHERE id=?", title, edition, kind, book_id)
            s.run("UPDATE files SET label_offset=? WHERE book_id=?", label_offset, book_id)
            s.run("DELETE FROM shelves WHERE book_id=?", book_id)
            for x in shelves:
                s.run("INSERT INTO shelves VALUES (?,?,?)", book_id, x["subject_id"], x["role"])

    def add_section(self, file_id, title, first, last):
        f = self.s.one("SELECT pages FROM files WHERE id = ?", file_id)
        if not f or first < 1 or last < first or (f["pages"] and last > f["pages"]):
            raise Refused("Those pages are not in this file.")
        n = self.s.one("SELECT coalesce(max(position), -1) + 1 AS n FROM sections WHERE file_id = ?", file_id)["n"]
        self.s.run("INSERT INTO sections (file_id, position, level, title, first_page, last_page) VALUES (?,?,1,?,?,?)", file_id, n, title, first, last)

    def remove_book(self, book_id) -> list:
        files = [r["id"] for r in self.s.all("SELECT id FROM files WHERE book_id = ?", book_id)]
        self.reading.let_go(files)
        for f in files:                                    # the file first: if Windows refuses, nothing is lost
            try:
                (self.s.library / f"{f}.pdf").unlink(missing_ok=True)
            except PermissionError:
                raise Refused("The book is open somewhere. Close its tab, then try again.") from None
        self.s.run("DELETE FROM books WHERE id = ?", book_id)
        return files

    # ------------------------------------------------------------ feedback, time and progress
    def add_feedback(self, kind, text, screen, concept_id, item_key):
        item_id = item_key.split("#")[0] if item_key else None
        with self.s.write() as s:
            s.run("INSERT INTO feedback (kind, text, screen, concept_id, item_id, app_version, at) VALUES (?,?,?,?,?,?,?)",
                  kind, text, screen, concept_id, item_id, __version__, now())
            item = s.one("SELECT meaning_revision FROM items WHERE id = ?", item_id) if item_id else None
            if kind == "wrong" and item:                   # stop counting it until it is settled
                s.run("INSERT INTO item_checks (item_id, meaning_revision, verdict, note, at) VALUES (?,?,'unsure','from feedback',?)", item_id, item["meaning_revision"], now())

    def spent(self, concept_id, kind, seconds):
        if 0 < seconds <= 7200:
            self.s.run("INSERT INTO activity (concept_id, kind, seconds, at, day) VALUES (?,?,?,?,?)", concept_id, kind, seconds, now(), self.clock().isoformat())

    def progress(self) -> dict:
        picture = self._picture()
        rows, counts, never = [], Counter(), []
        for c in self.concepts():
            if c["status"] != "active":
                continue
            states = self._states(c, picture)
            for k in c["skills"]:
                counts[states[k].state] += 1
                if states[k].state == "not_tested" and (c["path"] or c["id"] in picture["by_concept"]):
                    never.append({"id": c["id"], "title": c["title"], "skill": k})
            rows.append({"id": c["id"], "title": c["title"], "subject_id": c["subject_id"], "states": self._state_rows(c, states)})
        since = (self.clock() - timedelta(days=6)).isoformat()
        answering = self.s.one("SELECT coalesce(sum(active_seconds),0) AS n FROM attempts WHERE day >= ?", since)["n"]
        other = {r["kind"]: r["n"] for r in self.s.all("SELECT kind, sum(seconds) AS n FROM activity WHERE day >= ? AND kind <> 'learn_done' GROUP BY kind", since)}
        every = picture["every"]
        return {"subjects": self.subjects(), "concepts": rows, "counts": dict(counts), "never": never,
                "calibration": engine.calibration(every), "retention": {k: picture["retention"][k] for k in ("tests", "kept", "factor", "needed")},
                "mistakes": dict(Counter(e.mistake for e in every if e.mistake and e.outcome == "miss")),
                "adapting": self._adapting(picture), "minutes_week": {"answering": round(answering / 60)} | {k: round(v / 60) for k, v in other.items()},
                "review": [{"id": r["id"], "title": r["snapshot"]["concept_title"], "skill": r["skill"], "day": r["day"]} for r in self.attempts() if r["outcome"] == "review"],
                "feedback": self.s.all("SELECT id, kind, text, screen, concept_id, status, at FROM feedback ORDER BY id DESC LIMIT 50")}

    def _adapting(self, picture) -> list:
        """What is different because of what you did. Each line can be traced to a rule."""
        said = []
        keep = picture["retention"]
        if keep["factor"] != 1.0:
            word = "shorter" if keep["factor"] < 1 else "longer"
            said.append(f"Later retests come at {word} gaps (× {keep['factor']}), because {keep['kept']} of your last {keep['tests']} delayed retests passed.")
        for k, m in picture["minutes"].items():
            if m != engine.DEFAULT_MINUTES[k]:
                said.append(f"{engine.SKILL_NAMES[k]} questions are planned at {m} min, your own median, instead of {engine.DEFAULT_MINUTES[k]}.")
        for c in self.concepts():
            es = picture["by_concept"].get(c["id"], [])
            for k, s in self._states(c, picture).items():
                where = f"{c['title']}, {engine.SKILL_NAMES[k]}"
                said += [f"{where}: {r}" for r in s.reasons]
                if s.state in ("learning", "slipped") and s.last_miss_certain:
                    said.append(f"{where}: moved up, because you were certain and it was missed.")
                level = engine.difficulty_level(es, k)
                if level:
                    said.append(f"{where}: the next question will be {'less familiar' if level == 'harder' else 'more familiar'}, because you called recent ones {'easy' if level == 'harder' else 'hard'}.")
            p = self.s.one("SELECT chosen_by FROM paths WHERE concept_id = ? AND path = 'learn' AND stage <> 'done' AND chosen_by = 'rules'", c["id"])
            if p and sum(e.outcome == "miss" for e in es) >= 2:
                said.append(f"{c['title']}: back to the lesson, after two misses in a row.")
        return said

    def report(self) -> str:
        """A summary to paste into a chat with whoever maintains the app. No answers and no book text."""
        p = self.progress()
        out = [f"SyllabusIQ {__version__}, usage report, {self.clock().isoformat()}", ""]
        n = self.s.one("SELECT count(*) AS n, count(DISTINCT day) AS d FROM attempts")
        out.append(f"Answers: {n['n']} on {n['d']} days. Concepts: {len(p['concepts'])}. Skills: " + ", ".join(f"{v} {k.replace('_', ' ')}" for k, v in sorted(p["counts"].items())))
        for c in p["calibration"]:
            if c["answers"]:
                out.append(f"When {c['confidence']}: {c['passed']} of {c['answers']} passed")
        r = p["retention"]
        out.append(f"Delayed retests passed: {r['kept']} of {r['tests']}")
        d = self.s.one("SELECT count(*) AS n, coalesce(sum(recommended = chosen),0) AS same FROM decisions")
        out.append(f"Sessions started: {d['n']}, of which {d['same']} followed the top recommendation")
        bad = self.s.all("SELECT item_id, verdict FROM item_checks WHERE verdict <> 'sound' ORDER BY id")
        out += [f"Question marked {b['verdict']}: {b['item_id']}" for b in bad]
        out += self._tutor_report()
        out += ["", "Adapting:"] + [f"- {a}" for a in p["adapting"]] + ["", "Feedback:"]
        out += [f"- [{f['status']}] {f['kind']} on {f['screen'] or '?'}{' / ' + f['concept_id'] if f['concept_id'] else ''}: {f['text'] or '(no text)'}" for f in p["feedback"]]
        return "\n".join(out)

    def _tutor_report(self) -> list:
        """How the local AI is doing: speed, sources and your ratings. No questions, answers or page text."""
        exam = json.loads(self.s.setting("ai_check", "null"))
        done = [f"AI check: {exam['passed']} of {exam['of']} passed, {exam['model']}, first word {exam['first_word_s']} s, {exam['tokens_per_s']} tokens/s, lowest free memory {exam['free_ram_lowest_mb']} MB"] if exam else []
        runs = [json.loads(r["about"]) for r in self.s.all("SELECT about FROM messages WHERE role = 'ai'")]
        if not runs:
            return [*done, "AI answers: none yet"]
        timed = [r["run"] for r in runs if r.get("run")]
        mid = lambda key: sorted(r[key] for r in timed)[len(timed) // 2] if timed else "?"
        book = [r["checks"] for r in runs if r.get("kind") == "book"]
        rated = Counter(r["rating"] for r in self.s.all("SELECT rating FROM answer_ratings"))
        return [*done, f"AI answers: {len(runs)}. Models: {', '.join(sorted({r['model'] for r in timed})) or '?'}. On the processor only: {sum(r['cpu'] for r in timed)}",
                f"First word after {mid('first_word_s')} s, {mid('tokens_per_s')} tokens/s (medians). Cut off: {sum(r['cut_off'] for r in timed)}. Stopped: {sum(bool(r.get('stopped')) for r in runs)}",
                f"Book answers: {len(book)}. With a source: {sum(bool(c['cited']) for c in book)}. Wrong source numbers: {sum(bool(c['unknown']) for c in book)}. Quotations not in the book: {sum(bool(c['false_quotes']) for c in book)}. Hints held back: {sum(bool(r.get('held_back')) for r in runs)}",
                f"Your ratings: {', '.join(f'{v} {k}' for k, v in sorted(rated.items())) or 'none'}"]

    def keep_drafts(self, concept_id, items) -> int:
        return self._add_items(concept_id, items, "imported")

    def export(self) -> dict:
        tables = ("subjects", "books", "shelves", "files", "sections", "concepts", "concept_names", "concept_skills", "needs", "source_links", "items",
                  "item_checks", "paths", "attempts", "marks", "attempt_notes", "attempt_tags", "activity", "feedback", "decisions", "settings",
                  "reading", "page_reads", "bookmarks", "notes", "difficulties", "conversations", "messages", "answer_ratings", "course_lessons", "course_progress",
                  "research_projects", "research_answers", "research_searches", "research_findings", "research_links", "research_repo_snapshots")
        return {"app": "SyllabusIQ", "version": __version__, "exported_at": datetime.now().isoformat(timespec="seconds"),
                "tables": {t: self.s.all(f"SELECT * FROM {t}") for t in tables}}
