"""A course from a website, with an invented one. Nothing here touches the internet."""
import json
import shutil
import tempfile
from pathlib import Path

from .helpers import AppCase
from . import test_server
from syllabusiq import courses
from syllabusiq.library import Refused


def lesson(i, title, html, exercises=()):
    return {"id": i, "title": title, "minutes": 3, "html": html, "exercises": list(exercises), "reading": ["r1"]}


def site(lessons=None):
    """A folder laid out like the real website."""
    lessons = lessons or [
        lesson("a-01", "Dot products", "<p>The <strong>dot product</strong> of two vectors is the sum of products.</p><pre><code>def dot(a, b):\n    return sum(x * y for x, y in zip(a, b))</code></pre>", ["ex-dot", "ml-7"]),
        lesson("b-01", "Attention", "<h3>Scores</h3><p>Attention compares a query with every key by a dot product, then applies softmax.</p>")]
    folder = Path(tempfile.mkdtemp(prefix="siq-course-"))
    (folder / "content").mkdir()
    files = {"manifest": {"version": "1.0", "date": "2026-01-01"},
             "lessons": {"courses": [{"id": "s0", "title": "Stage 0", "when": "Week 1", "lessons": ["a-01"]}, {"id": "s1", "title": "Stage 1", "lessons": ["b-01", "c-01"]}], "lessons": lessons},
             "exercises": {"exercises": [{"id": "ex-dot", "title": "Dot product", "set": "python", "difficulty": "easy", "lesson": "a-01", "statement": "<p>Write <code>dot(a, b)</code>.</p>", "starter": "def dot(a, b):\n    pass\n", "solution": "SECRET-SOLUTION", "hints": ["SECRET-HINT"], "tests": ["SECRET-TEST"]}]},
             "learning-graph": {"nodes": [{"id": "vectors", "title": "Vectors", "needs": [], "lessons": ["a-01"], "hours": 2, "summary": "Lists of numbers."}, {"id": "softmax", "title": "Softmax", "needs": [], "lessons": [], "hours": 1, "summary": "Turns scores into shares."},
                                          {"id": "attention", "title": "Attention", "needs": ["vectors", "softmax"], "lessons": ["b-01"], "hours": 4, "summary": "Weighted reading.", "source": "https://arxiv.org/abs/1"}]},
             "lists": {"books": [{"i": "r1", "t": "A chapter", "p": [["R", "https://example.org/ch1"]]}], "papers": [{"subs": [{"t": "A paper", "who": "A. Author", "u": "https://arxiv.org/abs/1"}]}]}}
    for name, data in files.items():
        (folder / "content" / f"{name}.json").write_text(json.dumps(data), "utf-8")
    return folder


class CourseCase(AppCase):
    def add(self, lessons=None):
        folder = site(lessons)
        self.addCleanup(shutil.rmtree, folder, True)
        r = self.app.courses.save("llm-from-zero", courses.fetch("llm-from-zero", folder))
        while self.app.reading.work():
            pass
        return r


class Course(CourseCase):
    def setUp(self):
        super().setUp()
        self.f = self.add()["file_id"]
        self.c = self.app.courses

    def test_lessons_can_be_searched_cited_and_linked_like_a_book(self):
        hit = self.app.reading.search("softmax query", self.f)[0]
        self.assertEqual(hit["page"], 2)
        x = self.c.lesson(self.f, "b-01")
        self.assertEqual(x["url"], "https://manojhunasimarad.github.io/llm-from-zero/index.html#/lesson/b-01")
        self.assertEqual((x["first"][0]["title"], x["papers"][0]["title"], x["reading"][0]["url"]), ("Vectors", "A paper", "https://example.org/ch1"))
        self.assertEqual(self.c.lesson(self.f, "2")["id"], "b-01", "a citation knows only the page")
        made = self.app.from_sections([x["section_id"]], self.subject(), ["explain"])["made"]
        self.assertEqual(self.c.lesson(self.f, "b-01")["concepts"], [{"id": made[0], "title": "Attention"}])

    def test_solutions_hints_and_tests_stay_on_the_website(self):
        self.assertNotIn("SECRET", self.store.one("SELECT body FROM courses")["body"])
        x = self.c.lesson(self.f, "a-01")["exercises"]
        self.assertEqual([(e["id"], bool(e["title"])) for e in x], [("ex-dot", True), ("ml-7", False)])
        self.assertTrue(x[1]["url"].endswith("#/ex/ml-7"))

    def test_code_keeps_its_indentation(self):
        self.assertIn("\n    return sum", json.dumps(self.c.lesson(self.f, "a-01")["body"]).encode().decode("unicode_escape"))
        fake = self.model()
        self.ask(file_id=self.f, page=1, selection="def dot(a, b):\n    return 1", ask="steps")
        self.assertIn("def dot(a, b):\n    return 1", fake.asked[-1]["messages"][-1]["content"])

    def test_an_update_keeps_places_ticks_and_notes(self):
        self.c.mark(self.f, "lesson", "b-01", "done")
        self.app.reading.add_note("mine", "note", self.f, 2)
        r = self.add([lesson("c-01", "New one", "<p>Something new.</p>"), lesson("b-01", "Attention", "<p>Rewritten text about keys.</p>")])
        self.assertEqual((r["file_id"], r["new"], r["changed"], r["gone"]), (self.f, 1, 1, 1))
        self.assertEqual([(x["lesson_id"], x["page"], x["gone"]) for x in self.store.all("SELECT * FROM course_lessons ORDER BY page")], [("a-01", 1, 1), ("b-01", 2, 0), ("c-01", 3, 0)])
        x = self.c.lesson(self.f, "b-01")
        self.assertEqual((x["status"], x["notes"][0]["text"]), ("done", "mine"))
        self.assertFalse([h for h in self.app.reading.search("dot product sum", self.f) if h["page"] == 1], "a lesson that is gone is not searched")
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM books")["n"], 1)

    def test_place_and_ticks(self):
        self.c.mark(self.f, "lesson", "a-01", None, 0.4)
        self.assertEqual((self.c.lesson(self.f, "a-01")["status"], self.c.lesson(self.f, "a-01")["place"]), ("started", 0.4))
        self.c.mark(self.f, "lesson", "a-01", "done")
        self.c.mark(self.f, "lesson", "a-01", None, 0.1)
        self.assertEqual(self.c.lesson(self.f, "a-01")["status"], "done", "scrolling does not undo a tick")
        self.assertEqual(self.app.progress()["counts"].get("shown_once"), None, "a tick is never evidence")
        with self.assertRaises(Refused):
            self.c.mark(self.f, "lesson", "nope", "done")

    def test_what_to_learn_first(self):
        names = lambda: [t["id"] for t in self.c.path(self.f, ["attention"])]
        self.assertEqual(names(), ["vectors", "softmax", "attention"])
        self.c.mark(self.f, "lesson", "a-01", "done")
        self.assertEqual(names(), ["softmax", "attention"])

    def test_it_points_to_your_own_books(self):
        book = self.book(words=["Attention. Attention scores compare a query with keys. Attention uses softmax weights over keys and values."] * 2, toc=(("1 Attention", 1),))
        self.assertEqual([x["file_id"] for x in self.c.lesson(self.f, "b-01")["elsewhere"]], [book])

    def test_help_with_an_exercise_knows_the_task(self):
        fake = self.model()
        fake.reply = lambda b: "Watch line 2. What is `a` after it has run twice?"
        list(self.app.tutor.code(language="python", code="def dot(a, b):\n    return a", ask="hint", exercise=(self.f, "ex-dot")))
        self.assertIn("Write dot(a, b).", fake.asked[-1]["messages"][-1]["content"])
        with self.assertRaises(Refused):
            list(self.app.tutor.code(language="python", code="x", ask="hint", exercise=(self.f, "ml-7")))

    def test_backup_and_removal(self):
        name = self.store.backup("by-hand").name
        self.app.remove_book(self.store.one("SELECT id FROM books")["id"])
        self.assertEqual([self.store.one(f"SELECT count(*) AS n FROM {t}")["n"] for t in ("courses", "course_lessons", "pages")], [0, 0, 0])
        self.store.restore(name)
        self.c.kept.clear()
        self.app.reading.start()
        while self.app.reading.work():
            pass
        self.assertTrue(self.app.reading.search("softmax", self.f), "its text comes back without the internet")


class Hostile(CourseCase):
    def test_nothing_in_a_lesson_can_run(self):
        f = self.add([lesson("a-01", "<img src=x onerror=alert(1)>T", "<p onclick='x()'>Hi<script>alert(1)</script><iframe src='https://e.example'>in</iframe></p><a href='javascript:alert(1)'>bad</a><a href='https://ok.example/x' onclick='y()'>ok</a><img src=x onerror=z()>")])["file_id"]
        x = self.app.courses.lesson(f, "a-01")
        text = json.dumps(x["body"])
        for bad in ("script", "onclick", "onerror", "alert", "iframe", "javascript"):
            self.assertNotIn(bad, text)
        self.assertIn("https://ok.example/x", text)
        self.assertEqual(x["title"], "T")

    def test_a_changed_website_changes_nothing_here(self):
        folder = site()
        self.addCleanup(shutil.rmtree, folder, True)
        (folder / "content" / "lessons.json").write_text("<html>moved</html>", "utf-8")
        with self.assertRaises(Refused):
            courses.fetch("llm-from-zero", folder)
        with self.assertRaises(Refused):
            courses.fetch("somewhere-else")
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM books")["n"], 0)

    def test_outbound_requests_stay_in_explicit_restricted_boundaries(self):
        text = courses.WORKER.read_text("utf-8")
        self.assertIn("class Stay", text)
        used = [p.name for p in (courses.WORKER.parents[1] / "syllabusiq").glob("*.py") if "urllib.request" in p.read_text("utf-8")]
        self.assertEqual(used, ["public_github.py"], "application requests must use the restricted GitHub boundary")
        github = (courses.WORKER.parents[1] / "syllabusiq" / "public_github.py").read_text("utf-8")
        self.assertIn('API = "https://api.github.com"', github)
        self.assertIn("class _GitHubRedirect", github)


class OverHttp(test_server.Http):
    def test_routes(self):
        folder, real = site(), courses.fetch
        self.addCleanup(shutil.rmtree, folder, True)
        self.addCleanup(setattr, courses, "fetch", real)
        courses.fetch = lambda source: real(source, folder)
        f = self.ok("POST", "/api/courses/llm-from-zero", {})["file_id"]
        self.assertEqual(self.ok("GET", f"/api/course/{f}")["lessons"], 2)
        self.assertEqual(self.ok("GET", f"/api/course/{f}/lesson/b-01")["title"], "Attention")
        self.ok("POST", f"/api/course/{f}/mark", {"kind": "lesson", "item": "b-01", "status": "done"})
        self.assertEqual(len(self.ok("GET", f"/api/course/{f}/path/attention")["path"]), 3)
        self.assertTrue(self.ok("GET", f"/api/read/{f}")["course"])
        self.assertTrue(self.ok("GET", "/api/library")["books"][0]["course"])
        n = self.ok("POST", "/api/research", {"title": "T", "idea": "softmax attention"})["id"]
        self.assertTrue(self.ok("GET", f"/api/research/{n}")["suggested"])
        self.assertTrue(self.ok("POST", f"/api/research/{n}/searches", {"words": "a & b", "catalogue": "arXiv"})["url"].startswith("https://arxiv.org/search/?query=a+%26+b"))
        self.assertIn("# T", self.ok("GET", f"/api/research/{n}/export/md")["text"])


for name in [n for n in dir(test_server.Http) if n.startswith("test_")]:
    setattr(OverHttp, name, None)
