"""The local web server. Listens on 127.0.0.1 only, and answers only this app's own pages."""
from __future__ import annotations

import contextlib
import json
import re
import socketserver
import sys
import traceback
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from . import __version__, aicheck, courses, library, research, teachdata
from .content import BadContent
from .engine import SKILLS
from .library import Refused
from .localai import AIError
from .public_github import SourceUnavailable
from .tutor import ASKS, CODE_ASKS, LANGUAGES, MODES
from .service import FEEDBACK, Service
from .store import StoreError

WEB = Path(__file__).parent / "web"
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml",
         ".mjs": "text/javascript; charset=utf-8", ".wasm": "application/wasm", ".woff2": "font/woff2", ".pfb": "application/octet-stream", ".ttf": "font/ttf", ".gif": "image/gif"}
CSP = ("default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data: blob:; connect-src 'self'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
MAX_BODY = 2_000_000
MAX_PICTURE = 6_000_000
HEADER = "X-SyllabusIQ"


# ---------------------------------------------------------------- reading what a screen sent

class Sent:
    """Checked access to a JSON body. Messages name the field, never its content."""

    def __init__(self, data):
        if not isinstance(data, dict):
            raise Refused("The request was not understood.")
        self.data = data

    def text(self, key, longest=500, needed=True):
        v = self.data.get(key)
        if v is None and not needed:
            return ""
        if not isinstance(v, str) or len(v) > longest or (needed and not v.strip()):
            raise Refused(f"Please fill in: {key.replace('_', ' ')}." if needed and not v else f"The {key.replace('_', ' ')} is too long or not text.")
        return v

    def number(self, key, low=0, high=10**9, default=None):
        v = self.data.get(key)
        if v is None and default is not None:
            return default
        if isinstance(v, bool) or not isinstance(v, int) or not low <= v <= high:
            raise Refused(f"The {key.replace('_', ' ')} must be a whole number from {low} to {high}.")
        return v

    def maybe_number(self, key, low=0, high=10**9):
        return None if self.data.get(key) is None else self.number(key, low, high)

    def flag(self, key):
        return self.data.get(key) is True

    def choice(self, key, options, needed=True):
        v = self.data.get(key)
        if v is None and not needed:
            return None
        if v not in options:
            raise Refused(f"Choose one option for: {key.replace('_', ' ')}.")
        return v

    def many(self, key, longest=500, most=200, needed=True):
        v = self.data.get(key)
        if v is None and not needed:
            return None
        if not isinstance(v, list) or len(v) > most:
            raise Refused(f"The list of {key.replace('_', ' ')} is missing or too long.")
        for x in v:
            if not (isinstance(x, str) and len(x) <= longest):
                raise Refused(f"One of the {key.replace('_', ' ')} is too long.")
        return v

    def ids(self, key, most=300):
        v = self.data.get(key)
        if not isinstance(v, list) or not 1 <= len(v) <= most or any(isinstance(x, bool) or not isinstance(x, int) for x in v):
            raise Refused(f"Choose between 1 and {most} {key.replace('_', ' ')}.")
        return v

    def day(self, key):
        v = self.data.get(key)
        if not v:
            return None
        try:
            return date.fromisoformat(v).isoformat()
        except (TypeError, ValueError):
            raise Refused("That date is not valid.") from None

    def skills(self, needed=True):
        v = self.many("skills", 20, 5, needed)
        if v is None:
            return None
        if not v or len(set(v)) != len(v) or not set(v) <= set(SKILLS):
            raise Refused("Choose at least one skill.")
        return [k for k in SKILLS if k in v] if "explain" not in v else ["explain"] + [k for k in SKILLS if k in v and k != "explain"]


# ---------------------------------------------------------------- what each address does

ROUTES = []


def route(method, pattern):
    def add(f):
        ROUTES.append((method, re.compile("^" + pattern.replace("{id}", r"([^/]{1,120})").replace("{n}", r"(\d{1,12})") + "$"), f))
        return f
    return add


@route("GET", "/api/today")
def _(a, q):
    m = q.get("minutes", [None])[0]
    return a.today(max(5, min(int(m), 600)) if m and m.isdigit() else None)


@route("GET", "/api/study/{id}")
def _(a, q, concept):
    return a.step(concept, q.get("more") == ["1"])


@route("POST", "/api/study/{id}/start")
def _(a, d, concept):
    a.started(concept, d.choice("source", ("plan", "list")))


@route("POST", "/api/study/{id}/path")
def _(a, d, concept):
    a.choose_path(concept, d.choice("choice", ("basics", "know")))


@route("POST", "/api/study/{id}/learned")
def _(a, d, concept):
    a.learned(concept, d.text("stage", 20))


@route("POST", "/api/study/{id}/answer")
def _(a, d, concept):
    gave_up = d.flag("gave_up")
    return a.answer(concept, d.text("key", 300), d.text("answer", 20000, False),
                    d.choice("purpose", ("placement", "confirm", "first", "retest", "repair", "extra")),
                    d.choice("confidence", ("guessing", "fairly", "certain"), needed=not gave_up),
                    d.number("hints", 0, 50, 0), d.flag("book_opened"), d.number("seconds", 0, 10**6, 0), d.flag("correction"), gave_up)


@route("POST", "/api/draft")
def _(a, d):
    a.save_draft(d.text("key", 300), d.text("text", 20000, False))


@route("GET", "/api/attempts/{n}")
def _(a, q, n):
    return a.attempt_view(int(n))


@route("POST", "/api/attempts/{n}/mark")
def _(a, d, n):
    return a.mark(int(n), d.many("lines", 10, 50, False) or [], d.choice("method", ("valid", "invalid", "unsure"), False), d.flag("also_right"),
                  d.choice("mistake", ("gap", "forgot", "slip", "misread"), False), d.choice("difficulty", ("easy", "right", "hard"), False),
                  d.choice("verdict", ("sound", "faulty", "unsure"), False))


@route("POST", "/api/attempts/{n}/note")
def _(a, d, n):
    verdict = d.choice("verdict", ("sound", "faulty", "unsure"), False)
    return a.note(int(n), None if verdict else d.choice("decision", ("pass", "miss", "ignore", "clear")), d.text("reason", 2000, False), verdict)


@route("POST", "/api/attempts/{n}/repaired")
def _(a, d, n):
    a.repaired(int(n))


@route("GET", "/api/concepts")
def _(a, q):
    return a.concept_list()


@route("POST", "/api/concepts")
def _(a, d):
    return {"id": a.create_concept(d.text("title", 200).strip(), d.number("subject_id", 1), d.skills())}


@route("POST", "/api/concepts/from-sections")
def _(a, d):
    return a.from_sections(d.ids("sections"), d.number("subject_id", 1), d.skills())


@route("GET", "/api/concepts/{id}")
def _(a, q, concept):
    return a.concept_page(concept)


@route("POST", "/api/concepts/{id}")
def _(a, d, concept):
    points, names = d.many("points", 600, 12, False), d.many("names", 200, 20, False)
    a.edit_concept(concept, title=d.text("title", 200, False).strip() or None, subject_id=d.maybe_number("subject_id", 1), skills=d.skills(False),
                   status=d.choice("status", ("active", "parked"), False), first=d.flag("first"), needs=d.many("needs", 120, 30, False),
                   points=None if points is None else [p.strip() for p in points if p.strip()],
                   names=None if names is None else [n.strip() for n in names if n.strip()])


@route("DELETE", "/api/concepts/{id}")
def _(a, d, concept):
    a.remove_concept(concept)


@route("POST", "/api/concepts/{id}/links")
def _(a, d, concept):
    section = d.maybe_number("section_id", 1)
    if section:
        a.add_link(concept, None, 0, 0, section_id=section)
    else:
        a.add_link(concept, d.text("file_id", 64), d.number("first_page", 1), d.number("last_page", 1), d.text("label", 300, False))


@route("DELETE", "/api/links/{n}")
def _(a, d, n):
    a.s.run("DELETE FROM source_links WHERE id = ?", int(n))


@route("GET", "/api/concepts/{id}/prompt")
def _(a, q, concept):
    return {"text": a.drafting_prompt(concept)}


@route("POST", "/api/concepts/{id}/questions")
def _(a, d, concept):
    if d.data.get("one") is not None:
        return {"added": a.add_question(concept, d.data["one"])}
    return {"added": a.add_questions(concept, d.text("text", 1_000_000))}


@route("POST", "/api/subjects")
def _(a, d):
    return {"id": a.add_subject(d.text("name", 100).strip(), d.day("goal_date"))}


@route("POST", "/api/subjects/{n}")
def _(a, d, n):
    a.edit_subject(int(n), d.text("name", 100).strip(), d.day("goal_date"))


@route("DELETE", "/api/subjects/{n}")
def _(a, d, n):
    a.remove_subject(int(n))


@route("GET", "/api/library")
def _(a, q):
    return a.library_list()


@route("GET", "/api/books/{n}")
def _(a, q, n):
    return a.book_page(int(n))


@route("POST", "/api/books/{n}")
def _(a, d, n):
    shelves = d.data.get("shelves")
    if (not isinstance(shelves, list) or not all(isinstance(x, dict) and isinstance(x.get("subject_id"), int) and x.get("role") in ("primary", "supplementary") for x in shelves)):
        raise Refused("Choose where this book belongs.")
    a.edit_book(int(n), d.text("title", 300).strip(), d.text("edition", 100, False).strip(), d.choice("kind", ("book", "notes", "paper", "other")),
                shelves, d.maybe_number("label_offset", 1, 100000))


@route("DELETE", "/api/books/{n}")
def _(a, d, n):
    a.remove_book(int(n))


@route("POST", "/api/files/{id}/sections")
def _(a, d, file_id):
    a.add_section(file_id, d.text("title", 300).strip(), d.number("first_page", 1), d.number("last_page", 1))


# ---- the reader

@route("GET", "/api/read/{id}")
def _(a, q, file_id):
    return a.reading.open(file_id)


@route("GET", "/api/read/{id}/status")
def _(a, q, file_id):
    return a.reading.status(file_id)


@route("POST", "/api/read/{id}/moved")
def _(a, d, file_id):
    a.reading.moved(file_id, d.number("page", 1, 100000), d.text("zoom", 20, False) or "page-width", d.number("seconds", 0, 10**6, 0), a.clock().isoformat())


@route("POST", "/api/read/{id}/bookmark")
def _(a, d, file_id):
    return {"added": a.reading.bookmark(file_id, d.number("page", 1, 100000), d.text("label", 200, False))}


@route("GET", "/api/find")
def _(a, q):
    text = q.get("q", [""])[0][:300]
    return a.reading.find(text, q.get("file", [None])[0])


@route("GET", "/api/notes")
def _(a, q):
    return {"notes": a.reading.notes(q.get("file", [None])[0], q.get("q", [""])[0][:300])}


@route("POST", "/api/notes")
def _(a, d):
    return {"id": a.reading.add_note(d.text("text", 20000), d.choice("kind", ("note", "explanation")), d.text("file_id", 64, False) or None, d.maybe_number("page", 1, 100000),
                                     d.text("quote", 4000, False), d.maybe_number("message_id", 1))}


@route("POST", "/api/notes/{n}")
def _(a, d, n):
    a.s.run("UPDATE notes SET text = ? WHERE id = ?", d.text("text", 20000), int(n))


@route("DELETE", "/api/notes/{n}")
def _(a, d, n):
    a.s.run("DELETE FROM notes WHERE id = ?", int(n))


@route("POST", "/api/hard")
def _(a, d):
    return {"id": a.reading.hard(d.text("text", 300).strip(), d.text("file_id", 64, False) or None, d.maybe_number("page", 1, 100000), d.text("concept_id", 120, False) or None)}


@route("POST", "/api/hard/{n}/clear")
def _(a, d, n):
    a.s.run("UPDATE difficulties SET status = 'cleared', cleared_at = datetime('now') WHERE id = ?", int(n))


# ---- the local AI

def unlocked(f):
    """For slow external work: other requests can continue while it waits."""
    f.unlocked = True
    return f


@route("GET", "/api/ai")
@unlocked
def _(a, q):
    return a.tutor.status()


@route("POST", "/api/ai")
def _(a, d):
    a.s.set("ai_device", d.choice("device", ("auto", "cpu")))
    model = d.text("model", 200, False)
    if model:
        a.s.set("ai_model", model)
    else:
        a.s.run("DELETE FROM settings WHERE key = 'ai_model'")


@route("POST", "/api/ai/start")
@unlocked
def _(a, d):
    a.ai.start()
    return a.tutor.status()


@route("POST", "/api/ai/unload")
@unlocked
def _(a, d):
    st = a.tutor.status()
    if st["model"]:
        a.ai.unload(st["model"])


@route("GET", "/api/conversations")
def _(a, q):
    return {"conversations": a.tutor.conversations("code" if q.get("kind") == ["code"] else "book", q.get("file", [None])[0])}


@route("GET", "/api/conversations/{n}")
def _(a, q, n):
    return a.tutor.conversation(int(n))


@route("DELETE", "/api/conversations/{n}")
def _(a, d, n):
    a.s.run("DELETE FROM conversations WHERE id = ?", int(n))


@route("POST", "/api/messages/{n}/rate")
def _(a, d, n):
    a.tutor.rate(int(n), d.choice("rating", ("clear", "unclear", "wrong")))


@route("POST", "/api/messages/{n}/keep")
def _(a, d, n):
    kind = d.choice("kind", teachdata.KINDS, needed=False)
    return {"candidate": a.teaching.nominate(int(n), kind)}


@route("GET", "/api/teaching")
def _(a, q):
    return a.teaching.status() | {"patterns": a.teaching.patterns()}


@route("POST", "/api/teaching/capture")
def _(a, d):
    a.teaching.set_capture(d.flag("on"))


@route("GET", "/api/teaching/candidates")
def _(a, q):
    return {"candidates": a.teaching.candidates(), "examples": a.teaching.examples()}


@route("POST", "/api/teaching/candidates/{n}")
def _(a, d, n):
    verdict = d.choice("verdict", ("approve", "reject"))
    answer = d.text("answer", 3600, needed=False) if "answer" in d.data else None
    return {"example": a.teaching.decide(int(n), verdict, answer, d.text("note", 500, needed=False), d.flag("read_and_correct"))}


@route("DELETE", "/api/teaching/examples/{n}")
def _(a, d, n):
    a.teaching.withdraw(int(n))


@route("POST", "/api/teaching/export")
def _(a, d):
    return a.teaching.export()


@route("POST", "/api/teaching/forget")
def _(a, d):
    if d.text("word", 20) != "FORGET":
        raise Refused("Type FORGET to confirm.")
    a.teaching.forget_all()


STREAMS = {}


def stream(path):
    def add(f):
        STREAMS[path] = f
        return f
    return add


@stream("/api/ask")
def _(a, d):
    picture = d.data.get("picture")
    if picture is not None and not (isinstance(picture, str) and len(picture) <= MAX_PICTURE and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", picture)):
        raise Refused("That picture could not be used. Select a smaller part of the page.")
    return a.tutor.ask(question=d.text("question", 4000, False), ask=d.choice("ask", tuple(ASKS), False), mode=d.choice("mode", tuple(MODES)), file_id=d.text("file_id", 64, False) or None,
                       page=d.maybe_number("page", 1, 100000), selection=d.text("selection", 12000, False), picture=picture, conversation_id=d.maybe_number("conversation", 1))


@stream("/api/code")
def _(a, d):
    course = d.text("course", 64, False)
    return a.tutor.code(exercise=(course, d.text("exercise", 60)) if course else None, language=d.choice("language", tuple(LANGUAGES)), code=d.text("code", 20000, False), question=d.text("question", 4000, False), ask=d.choice("ask", tuple(CODE_ASKS), False),
                        conversation_id=d.maybe_number("conversation", 1))


@stream("/api/draft-questions")
def _(a, d):
    with a.s.lock:
        concept = a.concept(d.text("concept", 120))
    for event in a.tutor.draft_questions(concept):
        if event["t"] == "drafts":
            with a.s.lock:
                added = a.keep_drafts(concept["id"], event["items"])
            event = {"t": "end", "added": added, "refused": event["refused"], "run": event["run"]}
        yield event


@stream("/api/ai/check")
def _(a, d):
    with a.s.lock:
        wanted, device = a.s.setting("ai_model"), a.s.setting("ai_device", "auto")
    for event in aicheck.run(a.ai, wanted, device):
        if event["t"] == "end":
            with a.s.lock:
                a.s.set("ai_check", json.dumps(event["report"]))
        yield event


# ---- courses from a website

@route("POST", "/api/courses/{id}")
@unlocked
def _(a, d, source):
    """The one action that uses the internet. It reads the course's own website, and sends nothing."""
    got = courses.fetch(source)
    return a.courses.save(source, got)


@route("GET", "/api/course/{id}")
def _(a, q, file_id):
    return a.courses.outline(file_id)


@route("GET", "/api/course/{id}/lesson/{id}")
def _(a, q, file_id, lesson):
    return a.courses.lesson(file_id, lesson)


@route("GET", "/api/course/{id}/path/{id}")
def _(a, q, file_id, topic):
    return {"path": a.courses.path(file_id, [topic])}


@route("POST", "/api/course/{id}/mark")
def _(a, d, file_id):
    place = d.maybe_number("place", 0, 1000)
    a.courses.mark(file_id, d.choice("kind", ("lesson", "exercise")), d.text("item", 60), d.choice("status", ("started", "done", "open"), False), None if place is None else place / 1000)


# ---- research projects

@route("GET", "/api/research")
def _(a, q):
    return {"projects": a.research.projects()}


@route("POST", "/api/research")
def _(a, d):
    return {"id": a.research.create(d.text("title", 200).strip(), d.text("idea", 8000, False))}


@route("GET", "/api/research/{n}")
def _(a, q, n):
    return a.research.page(int(n))


@route("POST", "/api/research/{n}")
def _(a, d, n):
    a.research.edit(int(n), d.text("title", 200, False).strip() or None, d.choice("stage", tuple(research.STAGE), False), d.choice("status", ("active", "parked"), False))


@route("DELETE", "/api/research/{n}")
def _(a, d, n):
    a.research.remove(int(n))


@route("POST", "/api/research/{n}/answer")
def _(a, d, n):
    a.research.answer(int(n), d.choice("question", tuple(research.QUESTIONS)), d.text("text", 12000, False))


def sent_finding(a, d):
    details = d.data.get("details") or {}
    if not isinstance(details, dict) or not all(isinstance(v, str) and len(v) <= 1500 for v in details.values()):
        raise Refused("One of the details is too long.")
    return {"tag": d.choice("tag", tuple(research.TAGS)), "text": d.text("text", 4000).strip(), "details": {k: v.strip() for k, v in details.items()}, "read_on": a.clock().isoformat() if d.flag("read") else d.day("read_on"),
            "about_id": d.maybe_number("about_id", 1), "stands": d.choice("stands", ("for", "against"), False), **{k: d.text(k, 500, False).strip() for k in ("title", "authors", "year", "venue", "url", "place")}}


@route("POST", "/api/research/{n}/findings")
def _(a, d, n):
    return {"id": a.research.finding(int(n), sent_finding(a, d))}


@route("POST", "/api/research/{n}/findings/{n}")
def _(a, d, n, finding):
    if "settled" in d.data:
        a.research.settle(int(n), int(finding), d.flag("settled"))
    else:
        a.research.finding(int(n), sent_finding(a, d), int(finding))


@route("DELETE", "/api/research/{n}/findings/{n}")
def _(a, d, n, finding):
    a.research.drop(int(n), int(finding))


@route("POST", "/api/research/{n}/searches")
def _(a, d, n):
    return {"url": a.research.searched(int(n), d.text("words", 300), d.text("catalogue", 60))}


@route("POST", "/api/research/{n}/github")
@unlocked
def _(a, d, n):
    return a.research.github_search(int(n), d.text("query", 120).strip(), d.choice("sort", ("stars", "updated", "trending")),
                                    d.choice("license", ("open", *research.public_github.LICENSE_QUALIFIERS)))


@route("POST", "/api/research/{n}/github/starter-list")
@unlocked
def _(a, d, n):
    return a.research.github_starters(int(n), d.choice("sort", ("stars", "updated", "trending")))


@route("POST", "/api/research/{n}/searches/{n}")
def _(a, d, n, search):
    a.research.outcome(int(n), int(search), d.text("outcome", 1000, False).strip())


@route("POST", "/api/research/{n}/links")
def _(a, d, n):
    a.research.tie(int(n), d.choice("kind", ("topic", "place", "concept")), d.text("ref", 120), d.text("label", 300), d.text("file_id", 64, False) or None)


@route("DELETE", "/api/research/{n}/links/{n}")
def _(a, d, n, link):
    a.research.untie(int(n), int(link))


@route("GET", "/api/research/{n}/export/{id}")
def _(a, q, n, kind):
    if kind not in ("md", "csv", "bib"):
        raise Refused("Choose Markdown, CSV or BibTeX.")
    name, text = a.research.export(int(n), kind)
    return {"name": name, "text": text}


@stream("/api/research/challenge")
def _(a, d):
    return a.research.challenge(d.number("project", 1), d.choice("stage", tuple(research.STAGE)), a.ai, a.tutor._model(False), a.s.setting("ai_device", "auto"))


@route("GET", "/api/progress")
def _(a, q):
    return a.progress()


@route("GET", "/api/report")
def _(a, q):
    return {"text": a.report()}


@route("GET", "/api/export")
def _(a, q):
    return a.export()


@route("POST", "/api/feedback")
def _(a, d):
    a.add_feedback(d.choice("kind", FEEDBACK), d.text("text", 4000, False), d.text("screen", 100, False), d.text("concept_id", 120, False) or None,
                   d.text("key", 300, False) or None)


@route("POST", "/api/feedback/{n}")
def _(a, d, n):
    a.s.run("UPDATE feedback SET status = ? WHERE id = ?", d.choice("status", ("open", "done")), int(n))


@route("POST", "/api/time")
def _(a, d):
    a.spent(d.text("concept_id", 120, False) or None, d.choice("kind", ("lesson", "repair", "reading")), d.number("seconds", 0, 10**6))


@route("GET", "/api/settings")
def _(a, q):
    return {"daily_minutes": int(a.s.setting("daily_minutes", 45)), "backups": a.s.list_backups(), "version": __version__, "folder": str(a.s.folder), "ai_check": json.loads(a.s.setting("ai_check", "null")),
            "attempts": a.s.one("SELECT count(*) AS n FROM attempts")["n"], "books": a.s.one("SELECT count(*) AS n FROM files")["n"]}


@route("POST", "/api/settings")
def _(a, d):
    a.s.set("daily_minutes", d.number("daily_minutes", 5, 600))


@route("POST", "/api/backups")
def _(a, d):
    return {"name": a.s.backup("by-hand").name}


@route("POST", "/api/backups/restore")
def _(a, d):
    a.s.restore(d.text("name", 120))
    a.courses.kept.clear()
    a.load_packs()
    a.reading.start()


@route("POST", "/api/delete-everything")
def _(a, d):
    if d.data.get("confirm") != "DELETE":
        raise Refused("Type DELETE to confirm.")
    a.reading.let_go()
    a.courses.kept.clear()
    try:
        a.s.delete_everything()
    except OSError:
        a.s._open()
        raise StoreError("Some files are in use, so not everything was deleted. Close any open book tabs and try again.") from None
    finally:
        a.load_packs()


# ---------------------------------------------------------------- HTTP

class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = sys.platform != "win32"          # on Windows this would let two copies share a port

    def __init__(self, app: Service, port: int):
        self.app = app
        super().__init__(("127.0.0.1", port), Handler)

    def server_bind(self):                                  # without the slow name lookup in http.server
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = "127.0.0.1", self.server_address[1]

    def handle_error(self, request, client_address):        # a closed tab is not an error worth printing
        kind = sys.exc_info()[0]
        if kind and not issubclass(kind, (ConnectionError, TimeoutError)):
            log(kind, sys.exc_info()[2])


def log(kind, trace):
    """The kind of error and where it happened. Never its message, which could hold an answer or a file name."""
    where = " < ".join(f"{Path(f.filename).name}:{f.lineno}" for f in reversed(traceback.extract_tb(trace)[-4:]))
    print(f"error {kind.__name__} at {where}", file=sys.stderr)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "SyllabusIQ"
    sys_version = ""
    timeout = 120

    def log_message(self, *_):
        pass

    def do_GET(self):
        self.answer("GET")

    def do_HEAD(self):
        self.answer("HEAD")

    def do_POST(self):
        self.answer("POST")

    def do_DELETE(self):
        self.answer("DELETE")

    # -- who may ask
    def allowed(self, method) -> bool:
        me = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get_all("Host") != [me]:
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin != f"http://{me}":
            return False
        path = urlsplit(self.path).path
        site = self.headers.get("Sec-Fetch-Site")
        if site not in (None, "same-origin") and not (site == "none" or path == "/" and method == "GET"):
            return False
        # Reads of private data, and every change, need a header that other websites cannot add.
        return not path.startswith("/api/") or self.headers.get(HEADER) == "1"

    def answer(self, method):
        try:
            if not self.allowed(method):
                self.close_connection = True
                return self.send(403, {"error": "Refused."})
            url = urlsplit(self.path)
            path = unquote(url.path)
            if path.startswith("/files/") and method in ("GET", "HEAD"):
                return self.send_pdf(path[len("/files/"):], method)
            if path == "/api/import" and method == "POST":
                return self.receive_pdf(parse_qs(url.query))
            if path.startswith("/api/"):
                return self.api(method, url.path, url.query)
            if method in ("GET", "HEAD"):
                return self.send_web(path, method)
            self.close_connection = True
            self.send(404, {"error": "Not found."})
        except (Refused, BadContent, StoreError, AIError) as e:
            self.send(400, {"error": str(e)})
        except SourceUnavailable as e:
            self.send(502, {"error": str(e)})
        except (ConnectionError, TimeoutError):
            self.close_connection = True
        except Exception as e:
            log(type(e), e.__traceback__)
            self.close_connection = True
            self.send(500, {"error": "Something went wrong in the app. Your last saved answers are safe."})

    def length(self) -> int:
        n = self.headers.get("Content-Length", "0")
        if not n.isdigit() or self.headers.get("Transfer-Encoding"):
            self.close_connection = True
            raise Refused("The request was not understood.")
        return int(n)

    def api(self, method, path, query):
        data = None
        if method in ("POST", "DELETE"):
            n = self.length()
            if n > (MAX_BODY + MAX_PICTURE if path == "/api/ask" else MAX_BODY):
                self.close_connection = True
                raise Refused("That is too long.")
            raw = self.rfile.read(n)
            try:
                data = Sent(json.loads(raw or b"{}"))
            except (ValueError, RecursionError):
                raise Refused("The request was not understood.") from None
        else:
            data = parse_qs(query)
        if method == "POST" and path in STREAMS:
            return self.send_events(STREAMS[path](self.server.app, data))
        for m, pattern, f in ROUTES:
            hit = pattern.match(path)
            if hit and m == method:
                with contextlib.nullcontext() if getattr(f, "unlocked", False) else self.server.app.s.lock:
                    result = f(self.server.app, data, *map(unquote, hit.groups()))
                return self.send(200, {"ok": True} if result is None else result)
        self.send(404, {"error": "Not found."})

    def receive_pdf(self, query):
        subject = query.get("subject", [""])[0]
        n = self.length()
        if not subject.isdigit():
            self.close_connection = True
            raise Refused("Choose a subject first.")
        name = unquote(self.headers.get("X-File-Name", ""))[:300]
        self.close_connection = True                        # simplest way to drop the rest of a refused upload
        store = self.server.app.s
        part, sha = library.receive(store, self.rfile, n)
        result = library.add_pdf(store, part, sha, name, int(subject))
        if not result["already"]:
            with store.lock:
                self.server.app.reading.add(sha)
        self.send(200, result)

    # -- sending
    def headers_for(self, kind, size, extra=()):
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(size))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        for k, v in extra:
            self.send_header(k, v)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()

    def send(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.headers_for("application/json; charset=utf-8", len(raw))
        if self.command != "HEAD":
            self.wfile.write(raw)

    def send_events(self, events):
        """One line of JSON for each event. If the page goes away, the model is stopped."""
        self.close_connection = True
        try:
            first = next(events)                              # a refusal before any output is an ordinary error
            self.send_response(200)
            for k, v in (("Content-Type", "application/x-ndjson; charset=utf-8"), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Connection", "close")):
                self.send_header(k, v)
            self.end_headers()
        except StopIteration:
            return self.send(500, {"error": "Nothing came back."})
        try:
            self.line(first)
            for event in events:
                self.line(event)
        except (Refused, AIError) as e:
            self.line({"t": "error", "v": str(e)})
        except (ConnectionError, TimeoutError):
            pass
        except Exception as e:
            log(type(e), e.__traceback__)
            self.line({"t": "error", "v": "Something went wrong in the app. Your conversation is saved up to here."})
        finally:
            events.close()

    def line(self, event):
        self.wfile.write(json.dumps(event, ensure_ascii=False).encode("utf-8") + b"\n")
        self.wfile.flush()

    def send_web(self, path, method):
        target = (WEB / (path.lstrip("/") or "index.html")).resolve()
        if WEB.resolve() not in target.parents or target.suffix not in TYPES or not target.is_file():
            return self.send(404, {"error": "Not found."})
        raw = target.read_bytes()
        self.send_response(200)
        self.headers_for(TYPES[target.suffix], len(raw), [("Content-Security-Policy", CSP), ("X-Frame-Options", "DENY")])
        if method == "GET":
            self.wfile.write(raw)

    def send_pdf(self, name, method):
        m = re.fullmatch(r"([0-9a-f]{64})\.pdf", name)
        path = self.server.app.s.library / name if m else None
        if not path or not path.is_file():
            return self.send(404, {"error": "I can't find this file. Add the PDF again, and its links and sections come back."})
        size, first, status, extra = path.stat().st_size, 0, 200, [("Accept-Ranges", "bytes"), ("Content-Disposition", "inline")]
        last = size - 1
        asked = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if asked and (asked[1] or asked[2]):
            if asked[1]:
                first, last = int(asked[1]), min(int(asked[2] or last), last)
            else:
                first = max(0, size - int(asked[2]))
            if first > last or first >= size:
                self.send_response(416)
                return self.headers_for("application/pdf", 0, [("Content-Range", f"bytes */{size}")])
            status = 206
            extra.append(("Content-Range", f"bytes {first}-{last}/{size}"))
        self.send_response(status)
        self.headers_for("application/pdf", last - first + 1, extra)
        if method == "HEAD":
            return
        with open(path, "rb") as f:
            f.seek(first)
            left = last - first + 1
            while left > 0:
                chunk = f.read(min(1 << 18, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)
