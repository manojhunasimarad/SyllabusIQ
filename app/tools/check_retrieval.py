"""How often does search find the right part of a real book? Prints counts only, never the book's text.

    python app/tools/check_retrieval.py mml-book.pdf

Uses the 50 questions of M0, and 50 more that were written before search was last changed. A hit is a page inside the expected section.
"""
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "app"))
from syllabusiq import library  # noqa: E402
from syllabusiq.reading import Reading  # noqa: E402
from syllabusiq.service import Service  # noqa: E402
from syllabusiq.store import Store  # noqa: E402


def main(pdf):
    folder = Path(tempfile.mkdtemp())
    store = Store(folder)
    try:
        Service(store)
        with open(pdf, "rb") as f:
            part, sha = library.receive(store, f, Path(pdf).stat().st_size)
        library.add_pdf(store, part, sha, "book.pdf", 1)
        reading = Reading(store, background=False)
        reading.start()
        t = time.time()
        reading.work()
        print("text read in", round(time.time() - t, 1), "s:", reading.status(sha)["status"], {r["quality"]: r["n"] for r in store.all("SELECT quality, count(*) AS n FROM pages GROUP BY quality")},
              "pieces", store.one("SELECT count(*) AS n FROM pieces")["n"])
        spans = {m[0]: (r["first_page"], r["last_page"]) for r in store.all("SELECT * FROM sections ORDER BY position") if (m := re.match(r"\d+\.\d+(?=\s)", r["title"]))}
        for name in ("questions_mml.json", "questions_mml_heldout.json"):
            ranks, slow = [], 0
            for question, gold in json.loads((ROOT / "benchmarks" / name).read_text("utf-8")):
                ok = [spans[g] for g in ([gold] if isinstance(gold, str) else gold)]
                t = time.perf_counter()
                got = reading.search(question, sha, 10)
                slow = max(slow, time.perf_counter() - t)
                ranks.append(next((n for n, r in enumerate(got, 1) if any(a <= r["page"] <= b for a, b in ok)), 99))
            print(f"{name}: {len(ranks)} questions | right section first: {sum(r <= 1 for r in ranks)} | in the top 3: {sum(r <= 3 for r in ranks)} | top 5: {sum(r <= 5 for r in ranks)}"
                  f" | top 10: {sum(r <= 10 for r in ranks)} | slowest search {slow * 1000:.1f} ms")
    finally:
        store.close()
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    main(sys.argv[1])
