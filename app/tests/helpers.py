import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from syllabusiq.service import Service  # noqa: E402
from syllabusiq.store import Store  # noqa: E402


def make_pdf(path, pages=12, toc=(("1 Vectors", 1), ("2 Matrices", 5), ("3 Vectors", 9)), text="Synthetic page"):
    """A small, valid PDF with a contents list. No real book is used in any test."""
    objects, kids = {}, " ".join(f"{10 + 2 * i} 0 R" for i in range(pages))
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R /Outlines 3 0 R >>"
    objects[2] = f"<< /Type /Pages /Count {pages} /Kids [{kids}] >>".encode()
    objects[4] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    for i in range(pages):
        stream = f"BT /F1 12 Tf 50 700 Td ({text} {i + 1} with enough words on it to count as a text layer) Tj ET".encode()
        objects[10 + 2 * i] = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents {11 + 2 * i} 0 R >>".encode()
        objects[11 + 2 * i] = b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream)
    base = 10 + 2 * pages
    objects[3] = f"<< /Type /Outlines /Count {len(toc)} /First {base} 0 R /Last {base + len(toc) - 1} 0 R >>".encode() if toc else b"<< /Type /Outlines /Count 0 >>"
    for n, (title, page) in enumerate(toc):
        links = (f" /Prev {base + n - 1} 0 R" if n else "") + (f" /Next {base + n + 1} 0 R" if n + 1 < len(toc) else "")
        objects[base + n] = f"<< /Title ({title}) /Parent 3 0 R /Dest [{10 + 2 * (page - 1)} 0 R /Fit]{links} >>".encode()
    out, offsets = bytearray(b"%PDF-1.4\n"), {}
    for n in sorted(objects):
        offsets[n] = len(out)
        out += b"%d 0 obj\n%s\nendobj\n" % (n, objects[n])
    at = len(out)
    top = max(objects) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % top
    for n in range(1, top):
        out += b"%010d 00000 n \n" % offsets[n] if n in offsets else b"0000000000 65535 f \n"
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (top, at)
    Path(path).write_bytes(bytes(out))
    return Path(path)


class AppCase(unittest.TestCase):
    """A fresh app in a temporary folder, with a calendar the test can move."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="siq-test-"))
        self.day = date(2027, 1, 4)
        self.store = Store(self.folder)
        self.app = Service(self.store, clock=lambda: self.day)
        self.addCleanup(self.clean)

    def clean(self):
        self.store.close()
        shutil.rmtree(self.folder, ignore_errors=True)

    def later(self, days):
        self.day += timedelta(days=days)

    def subject(self):
        return self.app.subjects()[0]["id"]

    def reply(self, concept, good=True, *, step=None, text=None, confidence="fairly", hints=0, verdict="sound", **mark):
        """Answer whatever is being asked, then mark it."""
        step = step or self.app.step(concept)
        self.assertEqual(step["do"], "question", step.get("do"))
        if step["numeric"]:
            c = next(c for c in self.app._candidates(self.app.concept(concept)) if c["key"] == step["key"])
            text = text or (", ".join(c["variant"]["answer"]) if good else "999")
        got = self.app.answer(concept, step["key"], text or "my answer", step["purpose"], confidence, hints, False, 60)["attempt"]
        lines = [] if got["numeric"] else ["yes" if good else "no"] * len(got["lines"])
        return self.app.mark(got["id"], mark.pop("lines", lines), ("valid" if good else "invalid") if got["numeric"] else None,
                             mark.pop("also_right", False), mark.pop("mistake", None), mark.pop("difficulty", None), verdict if got["needs_check"] else None)

    def lesson(self, concept):
        """Go through every lesson step."""
        while (s := self.app.step(concept))["do"] == "learn":
            if s["stage"] == "points":
                self.app.edit_concept(concept, points=["It has a definition", "It needs a condition"])
            self.app.learned(concept, s["stage"])
        return s
