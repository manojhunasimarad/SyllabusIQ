"""The server over real HTTP: who may ask, what leaves, and what is logged."""
import contextlib
import http.client
import io
import json
import re
import socket
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from .helpers import AppCase, make_pdf
from syllabusiq.server import WEB, Server
from syllabusiq.public_github import SourceUnavailable


class Http(AppCase):
    def setUp(self):
        super().setUp()
        self.server = Server(self.app, 0)
        self.port = self.server.server_port
        t = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        t.start()
        self.addCleanup(lambda: (self.server.shutdown(), self.server.server_close(), t.join()))

    def ask(self, method, path, body=None, headers=None, host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        h = {"X-SyllabusIQ": "1"} | (headers or {})
        c.putrequest(method, path, skip_host=True)
        c.putheader("Host", host or f"127.0.0.1:{self.port}")
        raw = body if isinstance(body, bytes) else json.dumps(body).encode() if body is not None else b""
        for k, v in h.items():
            if v is not None:
                c.putheader(k, v)
        c.putheader("Content-Length", str(len(raw)))
        c.endheaders(raw)
        r = c.getresponse()
        data = r.read()
        c.close()
        return r, data

    def ok(self, method, path, body=None, **more):
        r, data = self.ask(method, path, body, **more)
        self.assertEqual(r.status, 200, data)
        return json.loads(data)

    def test_listens_on_this_laptop_only(self):
        self.assertEqual(self.server.socket.getsockname()[0], "127.0.0.1")
        try:
            mine = {i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
        except socket.gaierror:                            # some machines cannot look up their own name
            mine = set()
        for address in mine:
            if not address.startswith("127."):
                with self.assertRaises(OSError):
                    socket.create_connection((address, self.port), timeout=2)

    def test_other_websites_are_refused(self):
        for more in ({"host": "evil.example"}, {"host": f"localhost:{self.port}"}, {"headers": {"Origin": "http://evil.example"}},
                     {"headers": {"X-SyllabusIQ": None}}, {"headers": {"Sec-Fetch-Site": "cross-site"}}):
            for method, path in (("GET", "/api/today"), ("GET", "/api/export"), ("POST", "/api/subjects"), ("POST", "/api/import?subject=1")):
                r, _ = self.ask(method, path, {} if method == "POST" else None, **more)
                self.assertEqual(r.status, 403, (more, path))
                self.assertIsNone(r.getheader("Access-Control-Allow-Origin"))

    def test_a_session_over_http(self):
        s = self.ok("GET", "/api/study/projection")
        a = self.ok("POST", "/api/study/projection/answer", {"key": s["key"], "purpose": s["purpose"], "answer": "closest point", "confidence": "fairly", "hints": 0, "seconds": 30})["attempt"]
        m = self.ok("POST", f"/api/attempts/{a['id']}/mark", {"lines": ["yes", "yes"], "verdict": "sound", "difficulty": "right"})
        self.assertEqual(m["outcome"], "pass")
        for path in ("/api/today", "/api/concepts", "/api/concepts/projection", "/api/library", "/api/progress", "/api/settings", "/api/report", "/api/export", "/api/concepts/svd/prompt"):
            self.ok("GET", path)

    def test_bad_requests_are_refused_clearly(self):
        for method, path, body in (("POST", "/api/subjects", {"name": ""}), ("POST", "/api/subjects", {"name": 5}), ("POST", "/api/subjects", b"{"), ("POST", "/api/subjects", []),
                                   ("POST", "/api/concepts", {"title": "x", "subject_id": True, "skills": ["explain"]}), ("POST", "/api/concepts", {"title": "x", "subject_id": 1, "skills": ["magic"]}),
                                   ("GET", "/api/concepts/none", None), ("POST", "/api/delete-everything", {"confirm": "yes"}), ("POST", "/api/backups/restore", {"name": "../../x.db"})):
            r, data = self.ask(method, path, body)
            self.assertEqual(r.status, 400, (path, data))
            self.assertTrue(json.loads(data)["error"])

    def test_github_search_requires_explicit_words_and_records_only_a_lead_search(self):
        project = self.app.research.create("Research title", "Private project note")
        rows = [{"full_name": "org/example", "url": "https://github.com/org/example", "description": "public metadata",
                 "stars": 12, "license": "MIT", "updated_at": "", "pushed_at": ""}]
        with patch("syllabusiq.public_github.search_repositories", return_value=rows) as lookup:
            result = self.ok("POST", f"/api/research/{project}/github", {"query": "explicit words", "sort": "stars", "license": "open"})
        lookup.assert_called_once_with("explicit words", "stars", "open")
        self.assertEqual(result["repositories"][0]["full_name"], "org/example")
        self.assertEqual(self.app.research.page(project)["findings"], [])
        self.assertEqual(self.app.research.page(project)["searches"][0]["words"], "explicit words")
        with patch("syllabusiq.public_github.search_repositories") as lookup:
            r, data = self.ask("POST", f"/api/research/{project}/github", {"query": "x", "sort": "popular", "license": "open"})
        self.assertEqual(r.status, 400)
        self.assertIn("sort", json.loads(data)["error"].lower())
        lookup.assert_not_called()

    def test_github_network_failures_are_not_reported_as_empty_results(self):
        project = self.app.research.create("Research title")
        with patch("syllabusiq.public_github.search_repositories", side_effect=SourceUnavailable("GitHub is unavailable.")):
            r, data = self.ask("POST", f"/api/research/{project}/github", {"query": "explicit words", "sort": "stars", "license": "open"})
        self.assertEqual(r.status, 502)
        self.assertIn("unavailable", json.loads(data)["error"])

    def test_paths_outside_the_web_folder(self):
        for path in ("/../server.py", "/%2e%2e/server.py", "/..%5cserver.py", "/js/../../store.py", "/files/../syllabusiq.db", "/files/%2e%2e%2fsyllabusiq.db", "/syllabusiq.db"):
            self.assertEqual(self.ask("GET", path)[0].status, 404, path)

    def test_pdf_upload_and_ranges(self):
        raw = make_pdf(self.folder / "b.pdf").read_bytes()
        r = self.ok("POST", f"/api/import?subject={self.subject()}", raw, headers={"X-File-Name": "My%20Book.pdf"})
        book = self.ok("GET", f"/api/books/{r['book_id']}")
        path = f"/files/{book['files'][0]['id']}.pdf"
        r, data = self.ask("GET", path, headers={"X-SyllabusIQ": None})
        self.assertEqual((r.status, data), (200, raw))
        r, data = self.ask("GET", path, headers={"Range": "bytes=10-19"})
        self.assertEqual((r.status, data, r.getheader("Content-Range")), (206, raw[10:20], f"bytes 10-19/{len(raw)}"))
        r, data = self.ask("GET", path, headers={"Range": "bytes=-5"})
        self.assertEqual(data, raw[-5:])
        self.assertEqual(self.ask("GET", path, headers={"Range": f"bytes={len(raw)}-"})[0].status, 416)
        self.assertEqual(self.ask("POST", f"/api/import?subject={self.subject()}", b"plain text")[0].status, 400)

    def test_a_missing_file_comes_back_when_added_again(self):
        raw = make_pdf(self.folder / "b.pdf").read_bytes()
        add = lambda: self.ok("POST", f"/api/import?subject={self.subject()}", raw, headers={"X-File-Name": "b.pdf"})
        add()
        kept = next(self.store.library.iterdir())
        kept.unlink()
        self.assertTrue(add()["already"])
        self.assertTrue(kept.is_file())

    def test_private_text_never_reaches_the_log_or_an_error(self):
        out = io.StringIO()
        secret = "PLANTED-PHRASE"
        with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out):
            s = self.ok("GET", "/api/study/projection")
            _, a = self.ask("POST", "/api/study/projection/answer", {"key": s["key"], "purpose": "wrong", "answer": secret, "confidence": "fairly"})
            _, b = self.ask("POST", "/api/concepts/projection/questions", {"text": '{"questions": [{"question": "%s", "skill": "%s"}]}' % (secret, secret)})
            _, c = self.ask("POST", f"/api/import?subject={self.subject()}", secret.encode(), headers={"X-File-Name": secret})
            self.app.step = lambda *_: 1 / len([]) if secret else None
            r, d = self.ask("GET", "/api/study/projection")
            self.assertEqual(r.status, 500)
        self.assertNotIn(secret, out.getvalue() + (a + b + c + d).decode())
        self.assertIn("ZeroDivisionError", out.getvalue())

    def test_pages_allow_nothing_from_outside(self):
        r, _ = self.ask("GET", "/")
        self.assertIn("default-src 'none'", r.getheader("Content-Security-Policy"))
        for f in Path(WEB).rglob("*"):
            if f.is_file() and "vendor" not in f.parts:         # PDF.js and KaTeX are watched in the browser run instead
                found = set(re.findall(r"https?://[^\s\"'<>)]+", f.read_text("utf-8")))
                self.assertLessEqual(found, {"http://www.w3.org/2000/svg"}, f.name)

    def test_bundled_libraries_are_served(self):
        for path, kind in (("/vendor/pdfjs/pdf.min.mjs", "text/javascript"), ("/vendor/pdfjs/pdf.worker.min.mjs", "text/javascript"), ("/vendor/pdfjs/wasm/openjpeg.wasm", "application/wasm"),
                           ("/vendor/katex/katex.min.css", "text/css"), ("/vendor/katex/fonts/KaTeX_Main-Regular.woff2", "font/woff2")):
            r, data = self.ask("GET", path)
            self.assertEqual((r.status, r.getheader("Content-Type").split(";")[0]), (200, kind), path)
            self.assertGreater(len(data), 1000)

    def test_changes_are_safe_when_sent_together(self):
        def add(n):
            self.ask("POST", "/api/subjects", {"name": f"Subject {n}"})
        ts = [threading.Thread(target=add, args=(n,)) for n in range(12)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(self.app.subjects()), 13)


if __name__ == "__main__":
    unittest.main()
