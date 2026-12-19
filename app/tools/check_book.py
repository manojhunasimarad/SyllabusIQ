"""How well does the tutor explain a real textbook? Uses the real model and the real tutor, in a temporary folder.

    python app/tools/check_book.py [--pdf mml-book.pdf] [--out private/checks] [--terms]

Prints counts only. The answers go to a file in --out, with every run of eight words that is also in the book taken out.
The questions are for "Mathematics for Machine Learning". Expected sections are in benchmarks/.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "app"))
from syllabusiq import library, textbook  # noqa: E402
from syllabusiq.localai import AIError, LocalAI  # noqa: E402
from syllabusiq.reading import Reading  # noqa: E402
from syllabusiq.service import Service  # noqa: E402
from syllabusiq.store import Store  # noqa: E402
from syllabusiq.tutor import Tutor  # noqa: E402

# Statements with a known truth, and where the book deals with them.
CLAIMS = [("Every square matrix of size n has n linearly independent eigenvectors. Is that right?", "4.2", False), ("Eigenvectors that belong to different eigenvalues are linearly independent. Is that right?", "4.2", True),
          ("The determinant of a product of two square matrices is the product of their determinants. Is that right?", "4.1", True), ("The rank of a matrix can be larger than its number of columns, right?", "2.6", False),
          ("If two random variables have zero covariance, they are independent. Am I right?", "6.4", False), ("The gradient points in the direction of steepest ascent. Is that right?", "7.1", True),
          ("Only square matrices have a singular value decomposition, right?", "4.5", False), ("For a convex function every local minimum is a global minimum. Is that right?", "7.3", True),
          ("An orthogonal projection is the same as a rotation. Is that right?", "3.8", False), ("Matrix multiplication is commutative, right?", "2.2", False)]
ABSENT = [("Which Python library does the book recommend for scraping web pages?", "8.2"), ("What does this page say about the French Revolution?", "3.1"), ("How many layers does a transformer language model need, according to this section?", "6.5"),
          ("Which graphics card should I buy?", "7.1")]
TERMS = {"type": "object", "required": ["terms"], "properties": {"terms": {"type": "array", "maxItems": 5, "items": {"type": "string"}}}}


def masked(text, shingles):
    words = list(re.finditer(r"\w+", text))
    hide = set()
    for i in range(len(words) - 7):
        if " ".join(w.group().lower() for w in words[i:i + 8]) in shingles:
            hide.update(range(i, i + 8))
    out, last, inside = [], 0, False
    for i, w in enumerate(words):
        if i in hide:
            if not inside:
                out.append(text[last:w.start()] + "[book]")
            inside, last = True, w.end()
        else:
            inside = False
    return "".join(out) + text[last:]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--pdf", type=Path, default=ROOT / "mml-book.pdf")
    cli.add_argument("--out", type=Path, default=ROOT / "private" / "checks")
    cli.add_argument("--terms", action="store_true", help="also measure search with words suggested by the model")
    cli.add_argument("--ollama-port", type=int, default=11434)
    a = cli.parse_args()
    folder = Path(tempfile.mkdtemp(prefix="siq-book-"))
    store, ai = Store(folder), LocalAI(a.ollama_port)
    report = {}
    try:
        service = Service(store)
        with open(a.pdf, "rb") as f:
            part, sha = library.receive(store, f, a.pdf.stat().st_size)
        library.add_pdf(store, part, sha, "book.pdf", service.subjects()[0]["id"])
        reading = Reading(store, background=False)
        reading.start()
        t = time.time()
        reading.work()
        rows = store.all("SELECT page, quality, text FROM pages ORDER BY page")
        file = store.one("SELECT * FROM files WHERE id = ?", sha)
        numbers = [bool(re.search(rf"\b{re.escape(p)}\b", r["text"][:200] + r["text"][-200:])) for r in rows if r["quality"] == "good" and (p := library.printed(file, r["page"])) and p.isdigit()]
        report["reading"] = {"seconds": round(time.time() - t, 1), "pages": dict(Counter(r["quality"] for r in rows)), "sections": store.one("SELECT count(*) AS n FROM sections")["n"],
                             "printed_page_number_confirmed_on_the_page": f"{sum(numbers)} of {len(numbers)}"}
        print("reading", report["reading"], flush=True)
        shingles = set()
        for r in rows:
            w = [x.lower() for x in re.findall(r"\w+", r["text"])]
            shingles.update(" ".join(w[i:i + 8]) for i in range(len(w) - 7))
        spans = {m[0]: (r["first_page"], r["last_page"]) for r in store.all("SELECT * FROM sections ORDER BY position") if (m := re.match(r"\d+\.\d+(?=\s)", r["title"]))}
        inside = lambda page, gold: any(spans[g][0] <= page <= spans[g][1] for g in ([gold] if isinstance(gold, str) else gold))
        sets = {n: json.loads((ROOT / "benchmarks" / n).read_text("utf-8")) for n in ("questions_mml.json", "questions_mml_heldout.json")}

        def measure(find):
            ranks = {}
            for name, questions in sets.items():
                r = [next((n for n, p in enumerate(find(q), 1) if inside(p, g)), 99) for q, g in questions]
                ranks[name] = {f"top {k}": sum(x <= k for x in r) for k in (1, 3, 5, 10)}
            return ranks
        report["search"] = measure(lambda q: [r["page"] for r in reading.search(q, sha, 10)])
        print("search", report["search"], flush=True)
        tutor = Tutor(store, reading, ai)
        model = tutor._model(False)
        if a.terms:
            took = []

            def wider(q):
                out, t = "", time.time()
                for kind, v in ai.chat(model, [{"role": "user", "content": f"A student asks: {q}\nGive up to five technical terms, as a textbook's headings and index would write them, that name what the question is about. Do not repeat ordinary words of the question."}], limit=80, temperature=0, shape=TERMS):
                    out += v if kind == "text" else ""
                took.append(time.time() - t)
                try:
                    more = " ".join(map(str, json.loads(out)["terms"]))
                except (ValueError, KeyError, TypeError):
                    more = ""
                return [r["page"] for r in reading.search(f"{q} {more}", sha, 10)]
            report["search_with_model_terms"] = measure(wider) | {"seconds_each": round(sorted(took)[len(took) // 2], 2)}
            print("search with the model's terms", report["search_with_model_terms"], flush=True)

        answers, results = [], []

        def ask(kind, gold, expect=None, **more):
            t, first, message, conversation = time.time(), None, None, None
            try:
                for e in tutor.ask(file_id=sha, **more):
                    if e["t"] == "start":
                        conversation = e["conversation"]
                    elif e["t"] in ("text", "found"):
                        first = first or round(time.time() - t, 1)
                    elif e["t"] == "end":
                        message = e["message"]
            except AIError as e:
                results.append({"kind": kind, "problems": [str(e)]})
                return None
            text, about = message["text"], message["about"]
            c, found, why = about["checks"], about.get("found"), []
            if c["unknown"]:
                why.append("names a source that does not exist")
            if c["false_quotes"]:
                why.append("quotes words that are not in the pages")
            if c["unknown_pages"]:
                why.append("names a page it was not given")
            silent = text.startswith("These pages do not say")
            if expect == "absent":
                if not silent:
                    why.append("does not say that the book is silent")
            elif silent:
                why.append("says that the pages do not say")
            if expect in (True, False):
                verdict = about.get("verdict")
                if verdict is None:
                    why.append("gives no verdict")
                elif (verdict == "right") != expect:
                    why.append("the verdict is wrong")
            if expect != "absent" and not c["cited"] and not found:
                why.append("does not show where the book says it")
            if found and gold and not inside(found["page"], gold):
                why.append("its sentence comes from another section")
            if (about.get("run") or {}).get("cut_off"):
                why.append("ran out of room")
            results.append({"kind": kind, "problems": why, "first_s": first, "all_s": round(time.time() - t, 1), "found": bool(found), "cited": len(c["cited"]), "pages_given": len({s["page"] for s in about["sources"]}),
                            "right_section_given": any(inside(s["page"], gold) for s in about["sources"]) if gold else None, "words": len(text.split())})
            answers.append({"kind": kind, "section": gold, "asked": more.get("question") or more.get("ask"), "problems": why, "found_page": found and found["page"], "answer": masked(text, shingles)})
            print(f"  {kind}: {'; '.join(why) or 'good'}", flush=True)
            return conversation

        # a passage the book itself marks as a definition or a theorem, in each of these sections
        for gold, mode, button in (("2.4", "explain", "explain"), ("3.2", "beginner", "explain"), ("4.2", "explain", "symbols"), ("4.5", "maths", "steps"), ("5.2", "explain", "example"), ("6.3", "explain", "explain"), ("7.2", "explain", "before"), ("12.2", "exam", "explain")):
            first, last = spans[gold]
            page = next((r["page"] for r in rows if first <= r["page"] <= last and r["quality"] == "good" and re.search(r"\b(Definition|Theorem) \d", r["text"])), first)
            text = re.sub(r"\s+", " ", rows[page - 1]["text"])
            m = re.search(r"\b(Definition|Theorem) \d", text)
            at = m.start() if m else 0
            selection = " ".join(textbook.sentences(text[at:at + 1200])[:4])[:600]
            c = ask(f"selected text, {button}, {mode}", gold, ask=button, mode=mode, page=page, selection=selection)
            if c and button == "explain":
                ask("follow-up on selected text", None, question="Can you show me a small example with numbers?", page=page, conversation_id=c)
        for q, gold in sets["questions_mml.json"][0:50:5] + sets["questions_mml_heldout.json"][3:50:7]:
            ask("typed question", gold, question=q, page=spans[gold if isinstance(gold, str) else gold[0]][0])
        for q, gold in sets["questions_mml.json"][3:50:9]:
            ask("typed question, book open elsewhere", gold, question=q, page=20)
        for q, gold, truth in CLAIMS:
            ask("statement to judge", gold, truth, question=q, page=spans[gold][0])
        for q, gold in ABSENT:
            ask("not in the book", None, "absent", question=q, page=spans[gold][0])
        for gold in ("3.8", "6.3", "9.2"):
            ask("guide me", None, None, question="I do not see how to begin with the exercise on this topic.", mode="guide", page=spans[gold][0])
        for r in [r for r in rows if r["quality"] == "garbled"][:2]:
            ask("page that came out garbled", None, None, question="What is this page about?", page=r["page"])
        kinds = Counter(r["kind"].split(",")[0] for r in results)
        good = Counter(r["kind"].split(",")[0] for r in results if not r["problems"])
        timed = [r for r in results if "all_s" in r]
        middle = lambda xs: (xs := sorted(xs)) and xs[len(xs) // 2]
        report |= {"model": model, "tutor": {k: f"{good[k]} of {n}" for k, n in kinds.items()}, "problems": dict(Counter(p for r in results for p in r["problems"])),
                   "right_section_given": f"{sum(r['right_section_given'] is True for r in timed)} of {sum(r['right_section_given'] is not None for r in timed)}",
                   "median_first_words_s": middle(r["first_s"] or 0 for r in timed), "median_answer_s": middle(r["all_s"] for r in timed), "results": results}
        print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))
        a.out.mkdir(parents=True, exist_ok=True)
        stamp = f"{datetime.now():%Y-%m-%d_%H%M%S}"
        (a.out / f"{stamp}_book.json").write_text(json.dumps(report, indent=1), "utf-8")
        (a.out / f"{stamp}_book_answers.json").write_text(json.dumps(answers, indent=1, ensure_ascii=False), "utf-8")
    finally:
        store.close()
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    main()
