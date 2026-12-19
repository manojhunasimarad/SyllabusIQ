"""Courses from a website, such as the owner's own LLM from Zero.

The website stays the original: every lesson and exercise links to its own address there, exercises run there, and solutions are never
copied. Here the lessons are kept as text, so that they can be read offline, searched, cited, asked about and tied to concepts.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from . import library, textbook
from .library import Refused
from .store import Store, now

WORKER = Path(__file__).resolve().parents[1] / "courseworker" / "fetch_course.py"
KNOWN = {"llm-from-zero": {"title": "LLM from Zero", "home": "https://manojhunasimarad.github.io/llm-from-zero/", "about": "Your own course: Python, neural networks, transformers, generative AI, data engineering and projects."}}
SECONDS = 150


def file_id(source) -> str:
    """Shaped like a file's checksum, and the same at every update, so that notes and links keep pointing at it."""
    return hashlib.sha256(f"course:{source}".encode()).hexdigest()


def fetch(source, folder=None) -> dict:
    """Runs the only code that contacts the internet, in its own process."""
    if source not in KNOWN:
        raise Refused("SyllabusIQ does not know that course.")
    flags = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    try:
        done = subprocess.run([sys.executable, str(WORKER), source, *([str(folder)] if folder else [])], capture_output=True, timeout=SECONDS, **flags)
        got = json.loads(done.stdout.decode("utf-8"))
    except (subprocess.TimeoutExpired, ValueError, OSError):
        raise Refused("The course could not be read. Nothing was changed.") from None
    if got.get("error") == "offline":
        raise Refused("The course's website could not be reached. Check your connection. Everything you already have still works.")
    if got.get("error") or not got.get("lessons"):
        raise Refused("The course's website has changed in a way this version cannot read. Nothing was changed.")
    return got


class Courses:
    def __init__(self, store: Store, reading):
        self.s, self.reading = store, reading
        self.kept = {}                                          # the parsed body of each course, until it changes

    # ------------------------------------------------------------ getting and updating
    def save(self, source, got) -> dict:
        """Add a course, or bring it up to date. Lessons keep their page number for good, and nothing of yours is removed."""
        f, title = file_id(source), KNOWN[source]["title"]
        with self.s.lock, self.s.write() as s:
            old = s.one("SELECT file_id FROM courses WHERE file_id = ?", f)
            if not old:
                subject = s.one("SELECT id FROM subjects WHERE name = ?", title)
                subject = subject["id"] if subject else s.run("INSERT INTO subjects (name, position, created_at) VALUES (?, 99, ?)", title, now()).lastrowid
                book = s.run("INSERT INTO books (title, kind, created_at) VALUES (?, 'other', ?)", title, now()).lastrowid
                s.run("INSERT INTO files (id, book_id, original_name, bytes, pages, text_layer, added_at) VALUES (?,?,?,0,0,'yes',?)", f, book, source, now())
                s.run("INSERT INTO shelves VALUES (?,?,'primary')", book, subject)
            s.run("""INSERT INTO courses VALUES (?,?,?,?,?,?) ON CONFLICT(file_id) DO UPDATE SET home = excluded.home, version = excluded.version, body = excluded.body, fetched_at = excluded.fetched_at""",
                  f, source, got["home"], got["version"], json.dumps(got, ensure_ascii=False), now())
            have = {r["lesson_id"]: r for r in s.all("SELECT * FROM course_lessons WHERE file_id = ?", f)}
            page, new, changed = max((r["page"] for r in have.values()), default=0), 0, 0
            for x in got["lessons"]:
                digest = hashlib.sha256(x["text"].encode()).hexdigest()
                if x["id"] not in have:
                    page += 1
                    new += 1
                    s.run("INSERT INTO course_lessons (file_id, lesson_id, page, hash) VALUES (?,?,?,?)", f, x["id"], page, digest)
                elif have[x["id"]]["hash"] != digest:
                    changed += 1
                    s.run("UPDATE course_lessons SET hash = ?, changed_at = ?, gone = 0 WHERE file_id = ? AND lesson_id = ?", digest, now(), f, x["id"])
                else:
                    s.run("UPDATE course_lessons SET gone = 0 WHERE file_id = ? AND lesson_id = ?", f, x["id"])
            here = {x["id"] for x in got["lessons"]}
            gone = [i for i in have if i not in here]
            for i in gone:                                      # taken off the website: your notes about it stay, its text is no longer used
                s.run("UPDATE course_lessons SET gone = 1 WHERE file_id = ? AND lesson_id = ?", f, i)
            self.kept.pop(f, None)
            rows = s.all("SELECT lesson_id, page FROM course_lessons WHERE file_id = ? ORDER BY page", f)
            s.run("UPDATE files SET pages = ?, labels = ? WHERE id = ?", page, json.dumps([r["lesson_id"] for r in rows]), f)
            titles = {x["id"]: x["title"] for x in got["lessons"]}
            s.run("DELETE FROM sections WHERE file_id = ?", f)
            for n, r in enumerate(rows):
                if r["lesson_id"] in titles:
                    s.run("INSERT INTO sections (file_id, position, level, title, first_page, last_page) VALUES (?,?,1,?,?,?)", f, n, titles[r["lesson_id"]], r["page"], r["page"])
            s.run("INSERT INTO file_text (file_id, status, at) VALUES (?, 'waiting', ?) ON CONFLICT(file_id) DO UPDATE SET status = 'waiting', at = excluded.at", f, now())
        self.reading.add(f)
        return {"file_id": f, "new": new, "changed": changed, "gone": len(gone), "version": got["version"]}

    def pages(self, f):
        """(page, text) for the reader that fills the search index. None if this file is not a course."""
        if not self.s.one("SELECT 1 AS x FROM courses WHERE file_id = ?", f):
            return None
        body = self.body(f)
        page = {r["lesson_id"]: r["page"] for r in self.s.all("SELECT lesson_id, page FROM course_lessons WHERE file_id = ?", f)}
        return sorted((page[x["id"]], f"{x['title']}\n\n{x['text']}") for x in body["lessons"])

    # ------------------------------------------------------------ looking things up
    def body(self, f) -> dict:
        if f not in self.kept:
            r = self.s.one("SELECT body FROM courses WHERE file_id = ?", f)
            if not r:
                raise Refused("That course is not in your library.")
            self.kept[f] = json.loads(r["body"])
        return self.kept[f]

    def listing(self) -> list:
        have = {r["source"]: r for r in self.s.all("SELECT file_id, source, version, fetched_at FROM courses")}
        return [{"source": k, **v} | ({"file_id": have[k]["file_id"], "version": have[k]["version"], "fetched_at": have[k]["fetched_at"], **self._counts(have[k]["file_id"])} if k in have else {"file_id": None}) for k, v in KNOWN.items()]

    def _done(self, f) -> dict:
        return {(r["kind"], r["item_id"]): r for r in self.s.all("SELECT * FROM course_progress WHERE file_id = ?", f)}

    def _counts(self, f) -> dict:
        done = self._done(f)
        return {"lessons": len(self.body(f)["lessons"]), "lessons_done": sum(k == "lesson" and r["status"] == "done" for (k, _), r in done.items())}

    def _topics(self, f) -> list:
        """The course's map, with what your ticks say about each topic. A topic counts as studied when all its lessons are."""
        body, done = self.body(f), self._done(f)
        real = {x["id"] for x in body["lessons"]}
        out = []
        for t in body["topics"]:
            lessons = [i for i in t["lessons"] if i in real]
            ticked = sum(done.get(("lesson", i), {}).get("status") == "done" for i in lessons)
            out.append(t | {"lessons": lessons, "practice": [i for i in t["practice"] if i in body["exercises"]], "state": "studied" if lessons and ticked == len(lessons) else "started" if ticked else "new"})
        return out

    def outline(self, f) -> dict:
        body, done = self.body(f), self._done(f)
        lesson = {x["id"]: x for x in body["lessons"]}
        rows = {r["lesson_id"]: r for r in self.s.all("SELECT * FROM course_lessons WHERE file_id = ?", f)}
        show = lambda i: {"id": i, "title": lesson[i]["title"], "minutes": lesson[i]["minutes"], "page": rows[i]["page"], "status": done.get(("lesson", i), {}).get("status"),
                          "changed": bool(rows[i]["changed_at"] and (d := done.get(("lesson", i))) and rows[i]["changed_at"] > d["at"])}
        c = self.s.one("SELECT c.*, f.book_id FROM courses c JOIN files f ON f.id = c.file_id WHERE c.file_id = ?", f)
        at = self.s.one("SELECT page FROM reading WHERE file_id = ?", f)
        last = next((i for i, r in rows.items() if at and r["page"] == at["page"] and i in lesson), None)
        return {"file_id": f, "book_id": c["book_id"], "title": KNOWN[c["source"]]["title"], "source": c["source"], "home": c["home"], "version": c["version"], "fetched_at": c["fetched_at"],
                "stages": [s | {"lessons": [show(i) for i in s["lessons"] if i in lesson]} for s in body["stages"]], "topics": self._topics(f), "last": show(last) if last else None, "text": self.reading.status(f),
                "papers": body["papers"], **self._counts(f)}

    def lesson(self, f, lesson_id) -> dict:
        body, done = self.body(f), self._done(f)
        if lesson_id.isdigit():                                 # a citation knows the page, not the name
            r = self.s.one("SELECT lesson_id FROM course_lessons WHERE file_id = ? AND page = ?", f, int(lesson_id))
            lesson_id = r["lesson_id"] if r else lesson_id
        x = next((x for x in body["lessons"] if x["id"] == lesson_id), None)
        if not x:
            raise Refused("That lesson is not in this course any more.")
        page = self.s.one("SELECT page FROM course_lessons WHERE file_id = ? AND lesson_id = ?", f, lesson_id)["page"]
        order = [i for s in body["stages"] for i in s["lessons"]]
        n = order.index(lesson_id) if lesson_id in order else None
        topics = {t["id"]: t for t in self._topics(f)}
        mine = [t for t in topics.values() if lesson_id in t["lessons"]]
        first = [topics[i] for i in dict.fromkeys(i for t in mine for i in t["needs"]) if i in topics and topics[i] not in mine]
        mark = done.get(("lesson", lesson_id), {})
        exercises = [{"id": i, "url": f"{body['home']}index.html#/ex/{i}", "status": done.get(("exercise", i), {}).get("status"), "title": (e := body["exercises"].get(i)) and e["title"],
                      "difficulty": e and e["difficulty"], "body": e and e["body"], "starter": e and e["starter"], "language": "sql" if e and e["set"] == "sql" else "python"} for i in x["exercises"]]
        section = self.s.one("SELECT id FROM sections WHERE file_id = ? AND first_page = ?", f, page)
        return {"id": lesson_id, "file_id": f, "page": page, "title": x["title"], "minutes": x["minutes"], "body": x["body"], "url": f"{body['home']}index.html#/lesson/{lesson_id}", "course": KNOWN[self.s.one("SELECT source FROM courses WHERE file_id = ?", f)["source"]]["title"],
                "stage": next((s["title"] for s in body["stages"] if lesson_id in s["lessons"]), ""), "previous": order[n - 1] if n else None, "next": order[n + 1] if n is not None and n + 1 < len(order) else None,
                "status": mark.get("status"), "place": mark.get("place", 0), "exercises": exercises, "reading": x["reading"], "section_id": section and section["id"],
                "topics": [{k: t[k] for k in ("id", "title", "summary", "project", "source")} for t in mine], "first": [{"id": t["id"], "title": t["title"], "lesson": t["lessons"][0] if t["lessons"] else None, "state": t["state"]} for t in first],
                "papers": [p for p in body["papers"] if any(t["source"] and t["source"].rstrip("/") == p["url"].rstrip("/") for t in mine)], "elsewhere": self.elsewhere(f, x, mine),
                "concepts": self.s.all("SELECT DISTINCT c.id, c.title FROM source_links l JOIN concepts c ON c.id = l.concept_id WHERE l.file_id = ? AND ? BETWEEN l.first_page AND l.last_page", f, page),
                "notes": self.s.all("SELECT id, text, quote, kind FROM notes WHERE file_id = ? AND page = ? ORDER BY id", f, page)}

    def elsewhere(self, f, x, topics) -> list:
        """Places in your own books that are about the same thing. Found by words, so each is a suggestion."""
        names = " ".join([x["title"], *(t["title"] for t in topics)])
        return self.places(names, skip=f, most=3)

    def places(self, names, skip=None, most=4) -> list:
        want, found, seen = set(textbook.terms(names)), [], set()
        need = min(2, len(want))
        for r in self.reading.search(names, None, 60) if want else []:
            section = self.reading.section(r["file_id"], r["page"]) or {"id": (r["file_id"], r["page"]), "title": ""}
            here = set(textbook.terms(section["title"] + " " + r["text"], 400))
            if r["file_id"] == skip or section["id"] in seen or len(want & here) < need:
                continue
            seen.add(section["id"])
            file = self.s.one("SELECT f.labels, f.label_offset, b.title FROM files f JOIN books b ON b.id = f.book_id WHERE f.id = ?", r["file_id"])
            found.append({"file_id": r["file_id"], "page": r["page"], "book": file["title"], "section": section["title"], "place": library.printed(file, r["page"])})
            if len(found) == most:
                break
        return found

    def exercise(self, f, exercise_id) -> dict:
        e = self.body(f)["exercises"].get(exercise_id)
        if not e:
            raise Refused("That exercise is only on the course's website.")
        return e

    # ------------------------------------------------------------ what you did
    def mark(self, f, kind, item, status, place=None):
        body = self.body(f)
        known = {x["id"] for x in body["lessons"]} if kind == "lesson" else {i for x in body["lessons"] for i in x["exercises"]} | set(body["exercises"])
        if item not in known:
            raise Refused("That is not in this course.")
        with self.s.write() as s:
            old = s.one("SELECT status, place FROM course_progress WHERE file_id = ? AND kind = ? AND item_id = ?", f, kind, item)
            if status == "open":                                # read again from the start
                s.run("DELETE FROM course_progress WHERE file_id = ? AND kind = ? AND item_id = ?", f, kind, item)
                return
            if status is None:                                  # only the place changed: a finished lesson stays finished
                status = old["status"] if old else "started"
            s.run("INSERT INTO course_progress VALUES (?,?,?,?,?,?) ON CONFLICT(file_id, kind, item_id) DO UPDATE SET status = excluded.status, place = excluded.place, at = CASE WHEN status = excluded.status THEN at ELSE excluded.at END",
                  f, kind, item, status, place if place is not None else (old or {}).get("place", 0), now())

    def path(self, f, targets) -> list:
        """What to learn first, in order, for some topics: everything they need that you have not studied, then the topics themselves."""
        topics = {t["id"]: t for t in self._topics(f)}
        out, seen = [], set()

        def visit(i, wanted):
            t = topics.get(i)
            if not t or i in seen:
                return
            seen.add(i)
            if t["state"] == "studied" and not wanted:
                return                                          # known, so what it needs is known too
            for n in t["needs"]:
                visit(n, False)
            out.append({k: t[k] for k in ("id", "title", "hours", "state", "lessons", "summary")} | {"target": wanted})
        for i in targets:
            if i not in topics:
                raise Refused("That topic is not in this course.")
        for i in targets:
            visit(i, True)
        return out

    def suggest_topics(self, text, most=5) -> list:
        """Course topics that share words with a text. Suggestions only."""
        found = []
        words = set(_stems(text))
        for r in self.s.all("SELECT file_id FROM courses"):
            for t in self._topics(r["file_id"]):
                score = 3 * len(words & set(_stems(t["title"]))) + len(words & set(_stems(t["summary"])))
                if words & set(_stems(t["title"])) or score >= 3:
                    found.append((score, {"file_id": r["file_id"], "id": t["id"], "title": t["title"], "state": t["state"]}))
        found.sort(key=lambda x: -x[0])
        return [t for _, t in found[:most]]


def _stems(text) -> list:
    return [re.sub(r"(?:ings?|ed|es|s)$", "", w) if len(w) > 4 else w for w in textbook.terms(text, 400)]
