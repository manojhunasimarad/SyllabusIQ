"""Reading memory and search inside books: page text, the search index, position, bookmarks, notes and difficulties."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading

from . import library, textbook
from .library import Refused
from .store import Store, now

BATCH = 25
PAGE_SECONDS = 60            # a worker that says nothing for this long is stopped
CANDIDATES = 200              # pieces looked at before the best are chosen
WEIGHTS = "2.0, 1.0"         # a word in the section's heading counts twice


class Reading:
    def __init__(self, store: Store, background=True):
        self.s = store
        self.background = background
        self.course_pages = lambda file_id: None               # set by the app: the text of a course, which is no PDF
        self.wake = threading.Event()
        self.stopping = False
        self.child = None
        self.current = None
        self.thread = None

    # ------------------------------------------------------------ taking text out of PDFs
    def start(self):
        """Queue every file that has no text yet, then work through them one at a time."""
        with self.s.lock:
            self.s.run("INSERT OR IGNORE INTO file_text (file_id, status, at) SELECT id, 'waiting', ? FROM files", now())
            self.s.run("UPDATE file_text SET status = 'waiting' WHERE status = 'working'")
        if self.background and not self.thread:
            self.thread = threading.Thread(target=self._loop, daemon=True, name="book text")
            self.thread.start()
        self.wake.set()

    def add(self, file_id):
        self.s.run("INSERT INTO file_text (file_id, status, at) VALUES (?, 'waiting', ?) ON CONFLICT(file_id) DO UPDATE SET status = 'waiting', at = excluded.at", file_id, now())
        self.wake.set()

    def let_go(self, file_ids=None):
        """Stop reading a file, because it is about to be removed. Windows will not delete an open file."""
        child = self.child
        if child and (file_ids is None or self.current in file_ids):
            child.kill()
            child.wait(10)

    def stop(self):
        self.stopping = True
        self.wake.set()
        child = self.child
        if child:
            child.kill()
        if self.thread:
            self.thread.join(10)

    def _loop(self):
        while not self.stopping:
            if not self.work():
                self.wake.wait()
                self.wake.clear()

    def work(self) -> bool:
        """Read one waiting file. Returns False if there was none."""
        with self.s.lock:
            job = self.s.one("SELECT file_id FROM file_text WHERE status = 'waiting' ORDER BY at LIMIT 1")
            if not job:
                return False
            self.s.run("UPDATE file_text SET status = 'working', pages_done = 0, pages_bad = 0 WHERE file_id = ?", job["file_id"])
        try:
            status = self._read(job["file_id"])
        except Exception:                                     # whatever went wrong, the book still opens
            status = "failed"
        with self.s.lock:
            if not self.stopping:
                self.s.run("UPDATE file_text SET status = ?, at = ? WHERE file_id = ?", status, now(), job["file_id"])
        return True

    def _read(self, file_id) -> str:
        path = self.s.library / f"{file_id}.pdf"
        with self.s.lock, self.s.write():
            self.s.run("DELETE FROM pieces WHERE file_id = ?", file_id)
            self.s.run("DELETE FROM pages WHERE file_id = ?", file_id)
            headings = self.s.all("SELECT title, first_page, last_page FROM sections WHERE file_id = ? ORDER BY first_page, position", file_id)
            course = self.course_pages(file_id)
        if course is not None:
            for at in range(0, len(course), BATCH):
                self._save(file_id, [(page, textbook.clean(text), 0) for page, text in course[at:at + BATCH]], headings, course=True)
            return "ready"
        flags = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS} if os.name == "nt" else {}
        self.current = file_id
        self.child = subprocess.Popen([sys.executable, str(library.WORKER), str(path), "text"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **flags)
        watch, batch, done = None, [], False
        try:
            def again():
                nonlocal watch
                if watch:
                    watch.cancel()
                watch = threading.Timer(PAGE_SECONDS, self.child.kill)
                watch.daemon = True
                watch.start()
            again()
            for line in self.child.stdout:
                again()
                d = json.loads(line)
                if d.get("error") == "no_reader":
                    return "no_reader"
                if d.get("done"):
                    done = True
                    break
                batch.append((d["page"], textbook.clean(d["text"]), d["pictures"]))
                if len(batch) >= BATCH:
                    self._save(file_id, batch, headings)
                    batch = []
            self._save(file_id, batch, headings)
        finally:
            watch.cancel()
            self.child.kill()
            self.child.stdout.close()
            self.child.wait()
            self.child = None
        return "ready" if done else "failed"

    def _save(self, file_id, batch, headings, course=False):
        if not batch:
            return
        with self.s.lock, self.s.write():
            if not self.s.one("SELECT 1 AS x FROM files WHERE id = ?", file_id):
                raise LookupError                               # the book was removed meanwhile
            bad = 0
            for page, text, pictures in batch:
                q = "good" if course else textbook.quality(text, pictures)
                bad += q in ("garbled", "image")
                self.s.run("INSERT OR REPLACE INTO pages VALUES (?,?,?,?)", file_id, page, q, text)
                if q != "good":
                    continue                                    # never search or quote text that came out wrong
                heading = " / ".join(h["title"] for h in headings if h["first_page"] <= page <= h["last_page"])[-400:]
                for piece in textbook.pieces(text):
                    n = self.s.run("INSERT INTO pieces (file_id, page, text) VALUES (?,?,?)", file_id, page, piece).lastrowid
                    self.s.run("INSERT INTO pieces_fts (rowid, heading, text) VALUES (?,?,?)", n, heading, piece)
            self.s.run("UPDATE file_text SET pages_done = pages_done + ?, pages_bad = pages_bad + ? WHERE file_id = ?", len(batch), bad, file_id)

    # ------------------------------------------------------------ search
    def search(self, text, file_id=None, limit=20, near=None) -> list:
        """Best pieces for some words. near: a page, so that closer pages win when pieces are equally good.

        A piece also counts for more when the section around it is about the same words. Measured on a 417-page book, this puts the
        right section first for 80 of 100 questions, against 70 without it: see tools/check_retrieval.py."""
        words = textbook.terms(text)
        if not words:
            return []
        where, args = ("AND p.file_id = ?", [file_id]) if file_id else ("", [])
        rows = self.s.all(f"""SELECT p.id, p.file_id, p.page, p.text, bm25(pieces_fts, {WEIGHTS}) AS score FROM pieces_fts
                              JOIN pieces p ON p.id = pieces_fts.rowid WHERE pieces_fts MATCH ? {where} ORDER BY score LIMIT ?""",
                          textbook.match(words), *args, max(limit * 3, CANDIDATES))
        around, found = {}, {}
        for r in rows:                                         # bm25 is negative: lower is better
            r["score"] *= textbook.weight(r["text"])
            place = (r["file_id"], r["page"])
            if place not in around:
                around[place] = self._surroundings(*place)
            found.setdefault(around[place], []).append(r["score"])
        theme = {k: sum(sorted(v)[:3]) / 3 for k, v in found.items()}
        for r in rows:
            r["score"] += theme[around[r["file_id"], r["page"]]]
            if near and 0 <= near - r["page"] <= 12:
                r["score"] *= 1.15
        rows.sort(key=lambda r: r["score"])
        return rows[:limit]

    def _surroundings(self, file_id, page):
        """The smallest section of a few pages around a page. Without a contents list, the few pages next to it."""
        r = self.s.one("SELECT id FROM sections WHERE file_id = ? AND first_page <= ? AND last_page >= ? AND last_page - first_page >= 3 ORDER BY level DESC, first_page DESC LIMIT 1", file_id, page, page)
        return (file_id, "section", r["id"]) if r else (file_id, "pages", page // 4)

    def find(self, text, file_id=None) -> dict:
        """Search results for a person: one line per page, with the exact words first."""
        words = textbook.terms(text)
        exact = textbook.normal(text)
        seen, found = set(), []
        for r in self.search(text, file_id, 60):
            if (r["file_id"], r["page"]) in seen:
                continue
            seen.add((r["file_id"], r["page"]))
            found.append({"file_id": r["file_id"], "page": r["page"], "text": textbook.snippet(r["text"], words), "exact": exact in textbook.normal(r["text"])})
        found.sort(key=lambda r: not r["exact"])
        files = {r["id"]: r for r in self.s.all("SELECT f.*, b.title FROM files f JOIN books b ON b.id = f.book_id")}
        for r in found:
            r["book"], r["place"] = files[r["file_id"]]["title"], library.printed(files[r["file_id"]], r["page"])
        status = self.status(file_id) if file_id else None
        return {"results": found[:30], "status": status}

    # ------------------------------------------------------------ the open book
    def status(self, file_id) -> dict:
        r = self.s.one("SELECT t.*, f.pages FROM file_text t JOIN files f ON f.id = t.file_id WHERE t.file_id = ?", file_id)
        if not r:
            return {"status": "waiting", "done": 0, "pages": None, "bad": 0, "message": "This book has not been read yet."}
        n, bad = r["pages"] or r["pages_done"], r["pages_bad"]
        word = "page is a picture or came" if bad == 1 else "pages are pictures or came"
        message = {"waiting": "Waiting to read this book's text.", "working": f"Reading the text, {r['pages_done']} of {n or '?'} pages.",
                   "failed": "The text of this book could not be read. The pages still open, and you can ask about a picture of any part.",
                   "no_reader": "This Python cannot read text from PDFs, so search and page sources are off. To turn them on, run: python -m pip install pymupdf",
                   "ready": f"{bad} {word} out garbled, so they cannot be searched. Use “Ask about a picture” there." if bad else ""}[r["status"]]
        if r["status"] == "ready" and n and bad > n * 0.6:
            message = "This book is a scan: its pages are pictures, without text. It needs text recognition (OCR) before it can be searched. You can still read it, and ask about a picture of any part."
        return {"status": r["status"], "done": r["pages_done"], "pages": n, "bad": bad, "message": message}

    def open(self, file_id) -> dict:
        f = self.s.one("SELECT f.*, b.title, b.id AS book FROM files f JOIN books b ON b.id = f.book_id WHERE f.id = ?", file_id)
        if not f:
            raise Refused("That book is not in your library.")
        at = self.s.one("SELECT page, zoom FROM reading WHERE file_id = ?", file_id)
        return {"file_id": file_id, "book_id": f["book"], "title": f["title"], "course": bool(self.s.one("SELECT 1 AS x FROM courses WHERE file_id = ?", file_id)), "pages": f["pages"], "page": at["page"] if at else 1, "zoom": at["zoom"] if at else "page-width",
                "labels": [library.printed(f, p) for p in range(1, (f["pages"] or 0) + 1)] if f["labels"] or f["label_offset"] else None,
                "sections": self.s.all("SELECT id, level, title, first_page, last_page FROM sections WHERE file_id = ? ORDER BY position", file_id),
                "text": self.status(file_id), "bookmarks": self.s.all("SELECT id, page, label FROM bookmarks WHERE file_id = ? ORDER BY page", file_id),
                "notes": self.notes(file_id), "hard": self.s.all("SELECT id, page, text FROM difficulties WHERE file_id = ? AND status = 'open' ORDER BY page", file_id),
                "bad_pages": [r["page"] for r in self.s.all("SELECT page FROM pages WHERE file_id = ? AND quality IN ('garbled','image')", file_id)]}

    def moved(self, file_id, page, zoom, seconds, day):
        with self.s.write() as s:
            if not s.one("SELECT 1 AS x FROM files WHERE id = ?", file_id):
                return
            s.run("INSERT INTO reading VALUES (?,?,?,?) ON CONFLICT(file_id) DO UPDATE SET page=excluded.page, zoom=excluded.zoom, at=excluded.at", file_id, page, zoom, now())
            if seconds:
                s.run("INSERT INTO page_reads VALUES (?,?,?,?) ON CONFLICT(file_id, page) DO UPDATE SET seconds = seconds + excluded.seconds, last_day = excluded.last_day",
                      file_id, page, min(seconds, 1800), day)

    def recent(self, limit=3) -> list:
        rows = self.s.all("""SELECT r.file_id, r.page, r.at, b.title, f.pages, f.labels, f.label_offset, EXISTS(SELECT 1 FROM courses c WHERE c.file_id = f.id) AS course FROM reading r JOIN files f ON f.id = r.file_id
                             JOIN books b ON b.id = f.book_id ORDER BY r.at DESC LIMIT ?""", limit)
        return [{"file_id": r["file_id"], "page": r["page"], "pages": r["pages"], "title": r["title"], "place": library.printed(r, r["page"]),
                 "section": (self.section(r["file_id"], r["page"]) or {}).get("title"), "course": r["course"]} for r in rows]

    def section(self, file_id, page) -> dict | None:
        """The deepest section that contains a page."""
        return self.s.one("""SELECT id, title, level, first_page, last_page FROM sections WHERE file_id = ? AND first_page <= ? AND last_page >= ?
                             ORDER BY first_page DESC, level DESC LIMIT 1""", file_id, page, page)

    def sections(self, file_id, page) -> list:
        """The last few section titles on a page, in reading order."""
        return [r["title"] for r in self.s.all("SELECT title FROM sections WHERE file_id = ? AND first_page <= ? AND last_page >= ? ORDER BY position", file_id, page, page)][-3:]

    def page_text(self, file_id, page) -> dict | None:
        return self.s.one("SELECT quality, text FROM pages WHERE file_id = ? AND page = ?", file_id, page)

    def bookmark(self, file_id, page, label=""):
        old = self.s.one("SELECT id FROM bookmarks WHERE file_id = ? AND page = ?", file_id, page)
        if old:
            self.s.run("DELETE FROM bookmarks WHERE id = ?", old["id"])
        else:
            self.s.run("INSERT INTO bookmarks (file_id, page, label, at) VALUES (?,?,?,?)", file_id, page, label or (self.section(file_id, page) or {}).get("title", ""), now())
        return not old

    def title(self, file_id) -> str:
        r = self.s.one("SELECT b.title FROM files f JOIN books b ON b.id = f.book_id WHERE f.id = ?", file_id) if file_id else None
        return r["title"] if r else ""

    def notes(self, file_id=None, text="") -> list:
        where, args = ("WHERE n.file_id = ?", [file_id]) if file_id else ("", [])
        rows = self.s.all(f"SELECT n.* FROM notes n {where} ORDER BY n.page IS NULL, n.page, n.id", *args)
        words = textbook.terms(text)
        return [r for r in rows if not words or all(w in (r["text"] + " " + r["quote"] + " " + r["book_title"]).lower() for w in words)]

    def add_note(self, text, kind, file_id=None, page=None, quote="", message_id=None) -> int:
        return self.s.run("INSERT INTO notes (file_id, book_title, page, quote, text, kind, message_id, at) VALUES (?,?,?,?,?,?,?,?)",
                          file_id, self.title(file_id), page, quote, text, kind, message_id, now()).lastrowid

    def hard(self, text, file_id=None, page=None, concept_id=None) -> int:
        old = self.s.one("SELECT id FROM difficulties WHERE file_id IS ? AND page IS ? AND text = ? AND status = 'open'", file_id, page, text)
        return old["id"] if old else self.s.run("INSERT INTO difficulties (file_id, page, concept_id, text, at) VALUES (?,?,?,?,?)", file_id, page, concept_id, text, now()).lastrowid
