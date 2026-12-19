"""Turns the three R0 packs into printable PDF sheets. This is not part of any application.

Run from the project folder:  python -X utf8 r0/tools/build_kit.py
It uses packages and a browser that were already installed. Output goes to r0/print/, which Git ignores.
Sheets say "DRAFT" until a person's name is in the pack's human check.
By default it prints with Microsoft Edge on Windows. To use another installed Chromium-based browser,
set the environment variable R0_BROWSER to its path.
"""
import html
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from kit_text import CSS, FIGURES, GENERAL, REVIEW_FORM  # noqa: E402

R0 = Path(__file__).resolve().parents[1]
OUT = R0 / "print"
EDGE = os.environ.get("R0_BROWSER", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
NAMES = {"projection": "PRJ", "eigenvectors": "EIG", "svd": "SVD"}
FACTS = {"projection": ["matrix", "orthonormal"], "eigenvectors": ["zero"], "svd": ["exists", "eigen_link"]}
READ = {
    "projection": "Find out where the formula uses the fact that the columns of B are independent.",
    "eigenvectors": "Find out how the book gets from Av = lambda v to the equation with the determinant.",
    "svd": "Find out why the book works with A^T A when it constructs the SVD.",
}


def matrix(match):
    rows = [r.split(",") for r in re.findall(r"\[([^\[\]]+)\]", match.group(0))]
    cells = "".join(f"<span>{c.strip()}</span>" for r in rows for c in r)
    return f'<span class="m" style="grid-template-columns:repeat({len(rows[0])},auto)">{cells}</span>'


def fmt(text):
    t = html.escape(str(text).strip(), quote=False)
    t = re.sub(r"\[\[.*?\]\]", matrix, t)
    for word, sign in (("lambda", "λ"), ("Sigma", "Σ"), ("sigma", "σ"), ("mu", "μ")):
        t = re.sub(rf"\b{word}(?=_|\b)", sign, t)
    t = re.sub(r"sqrt\((\d+)\)", r"√\1", t)
    t = re.sub(r"(?<=[A-Za-zλμσΣ])_([0-9nik])", r"<sub>\1</sub>", t)
    t = re.sub(r"\b([cvxu])([12])\b", r"\1<sub>\2</sub>", t)
    t = re.sub(r"\^(-1|[0-9Tk])", r"<sup>\1</sup>", t)
    t = re.sub(r"(?<=[A-Za-z0-9)>])\.(?=[A-Za-z(])", "·", t)
    t = re.sub(r"(?<=\s)-(?=\s)", "−", t)
    return re.sub(r"(?<![\w)/−-])-(?=[\dλuvI|])", "−", t)


def show(v):
    if isinstance(v, list) and v and isinstance(v[0], list):
        return str(v)
    return "(" + ", ".join(str(x) for x in v) + ")" if isinstance(v, list) else str(v)


def filled(item, variant):
    return item["template"].format(**{k: show(v) for k, v in variant.items()})


def answer(variant):
    return ", ".join(variant["answer"]) if "A" in variant and "lam" not in variant and "sigma" not in variant else show(variant["answer"])


def order_note(item):
    """Correction 7: a pair checked in any order says so wherever its answer is shown."""
    return " (in either order)" if item.get("check") == "numbers_equal_any_order" else ""


def lines(n):
    return '<div class="line"></div>' * n


def ticks(*names):
    return '<span class="ticks">' + "".join(f"<i></i>{n}" for n in names) + "</span>"


def ol(steps):
    return "<ol>" + "".join(f"<li>{fmt(s)}</li>" for s in steps) + "</ol>" if isinstance(steps, list) else f"<p>{fmt(steps)}</p>"


def page(code, title, body, note=""):
    return f'<section><header><b>{title}</b><span>{code}</span></header>{body}<footer>{note}</footer></section>'


def build(name, pages, title):
    OUT.mkdir(exist_ok=True)
    src = OUT / f"{name}.html"
    src.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><style>{CSS}</style>'
                   f'<body>{"".join(pages)}</body></html>', encoding="utf-8", newline="\n")
    pdf = OUT / f"{name}.pdf"
    pdf.unlink(missing_ok=True)   # otherwise an old copy could pass for the new one
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--no-first-run",
                    f"--user-data-dir={tempfile.gettempdir()}/r0-print-profile", f"--print-to-pdf={pdf.as_posix()}",
                    src.as_uri()], check=True, capture_output=True, timeout=120)
    for _ in range(40):   # the browser may return before the file is complete
        if pdf.exists() and b"%%EOF" in pdf.read_bytes()[-64:]:
            break
        time.sleep(0.25)
    src.unlink()
    if not pdf.exists():
        sys.exit(f"{name}.pdf was not created")


class Pack:
    def __init__(self, name):
        self.d = yaml.safe_load((R0 / "packs" / f"{name}.yaml").read_text(encoding="utf-8"))
        self.name, self.code = name, NAMES[name]
        h = self.d["verification"]["human"]
        self.note = f"Checked by {h['checked_by']}, {h['checked_on']}" if h["checked_by"] else "DRAFT. Not checked by a person. Do not use with students yet."
        self.items = {i["id"].split("-", 1)[1]: i for i in self.d["items"]}

    def sheet(self, code, title, body):
        return page(f"{self.code}-{code}", title, body, self.note)

    def attempt(self, code, key, title="Your answer", intro=""):
        return self.sheet(code, title, f"{intro}<p class=q>{fmt(self.items[key]['question'])}</p>{lines(15)}"
                          f"<p class=s>How sure are you? {ticks('guessing', 'fairly sure', 'certain')}</p>")

    def compare(self, code, key):
        i = self.items[key]
        rows = "".join(f"<tr><td>{fmt(x)}</td><td>{ticks('yes', 'partly', 'no')}</td></tr>" for x in i["must_establish"])
        also = "".join(f"<li>{fmt(x)}</li>" for x in i.get("also_valid", []))
        return self.sheet(code, "Compare", "<p>Put your answer beside this sheet. Please don't change it now. Any wording, symbols or correct method is fine.</p>"
                          f"<table class=g><tr><th>Did your answer show this?</th><th></th></tr>{rows}</table>"
                          f"<h3>One way to do it</h3>{ol(i['model_solution'])}<h3>Also fine</h3><ul>{also}</ul>"
                          f"<p class=s>{ticks('I think my answer is also right, in a different way')}</p>")

    def repair(self, code, key):
        cards = "".join(f"<div class=card><p><b>Hint.</b> {fmt(p['hint'])}</p><p><b>Short reminder.</b> {fmt(p['text'])}</p></div>"
                        for p in (self.d["points"][e] for e in self.items[key]["essential"]))
        return self.sheet(code, "Fix one thing", "<p>Pick the one thing you missed. Read the hint first. Cover the reminder, and look at it only if you need it.</p>"
                          f"{cards}<p>In one line, what will you do differently next time?</p>{lines(2)}")

    def example(self):
        steps = self.d["worked_example"]["steps"]
        k = next(n for n, s in enumerate(steps) if s.get("leave_blank"))
        box = lambda n, s: f"<tr><td>{n}</td><td>{fmt(s['do'])}</td><td>{fmt(s['why'])}</td></tr>"
        head = "<tr><th></th><th>Step</th><th>Why?</th></tr>"
        ask = {"projection": "Solve the two equations for c1 and c2.", "eigenvectors": "Find an eigenvector for lambda = 1.",
               "svd": "Find u_2, using sigma_2 = 2."}[self.name]
        first = "".join(box(n + 1, s) for n, s in enumerate(steps[:k]))
        rest = "".join(box(n + 1, s) for n, s in enumerate(steps) if n >= k)
        return [self.sheet("F3", "An example, with one step for you", f"<p class=q>{fmt(self.d['worked_example']['question'])}</p>"
                           f"<table class=g>{head}{first}</table><h3>Your turn: step {k + 1}</h3><p class=q>{fmt(ask)}</p>{lines(6)}"),
                self.sheet("F4", "The rest of the example", f"<table class=g>{head}{rest}</table><p>Was your step the same? If not, where did it change?</p>{lines(2)}")]

    def placement(self):
        """Correction 1: the placement rule of FINAL_LEARNING_MODEL.md, section 1, for the facilitator only."""
        rows = lambda k: ("<table class=g>" + "".join(f"<tr><td>{fmt(x)}</td><td>{ticks('yes', 'partly', 'no')}</td></tr>" for x in self.items[k]["must_establish"])
                          + "</table><p><b>Also fine:</b> " + "; ".join(fmt(x) for x in self.items[k].get("also_valid", [])) + "</p>")
        rule = lambda *r: "<table class=g>" + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in r) + "</table>"
        return self.sheet("PLACE", "For the facilitator: placement. Do not hand out",
                          "<p>Mark S1 privately against these lines. <b>Only \"yes\" counts as met.</b> \"Partly\" is not met yet.</p>"
                          f"<h3>S1</h3>{rows('explain-1')}"
                          + rule(("\"Don't know\", or no line met", "<b>First learning</b>: F1 onwards"),
                                 ("Some lines met, but not all", "<b>Revision</b>: R1 onwards"),
                                 ("Every line met", "Give <b>S1b</b>, and mark it below"))
                          + f"<h3>S1b, only if every S1 line was met</h3>{rows('explain-4')}"
                          + rule(("Every line met", "Note <b>solid</b>. Then the revision sheets, R1 onwards, which test deriving instead of explaining"),
                                 ("Any line not met", "<b>Revision</b>: R1 onwards"))
                          + "<p>S1 and S1b only choose the path. Neither they nor F6, which repeats S1, count as evidence.</p>"
                          f"<p class=s>Path given: {ticks('first learning', 'revision', 'solid, then revision')}</p>")

    def session_points(self, path):
        """The points a path shows or practises before the retest. Used for correction 3."""
        if path == "first learning":
            pts = set(self.d["explanation"]["uses"]) | set(FACTS[self.name])
            pts |= set(self.items["explain-1"]["essential"]) | set(self.items["explain-2"]["essential"])   # F7, F8 and F10
            for step in self.d["worked_example"]["steps"]:
                pts |= set(step.get("points", []))
            return pts
        return set(self.items["reason-1"]["essential"]) | set(self.items["reason-2"]["essential"])   # R2, R3 and R5

    def retest_kind(self, path, key):
        """Correction 3: retention if the session showed every point the retest needs, otherwise a new problem."""
        missing = [e for e in self.items[key]["essential"] if e not in self.session_points(path)]
        return ("retention", missing) if not missing else ("new-problem application", missing)

    def student(self):
        d, link = self.d, self.d["book_links"][0]
        checks = d["prerequisite_checks"]
        compute = next(i for i in d["items"] if "variants" in i)
        v = compute["variants"][0]
        facts = "".join(f"<div class=card><p>{fmt(d['points'][f]['text'])}</p></div>" for f in FACTS[self.name])
        idea = "".join(f"<li>{fmt(x)}</li>" for x in d["intuition"])
        return [
            self.placement(),
            self.attempt("S1", "explain-1", "Finding your starting point", "<p>Not knowing is useful here. It saves you time later. If you don't know, write \"don't know\".</p>"),
            self.attempt("S1b", "explain-4", "One more question", "<p>This one is set in a less familiar situation.</p>"),
            self.sheet("F1", "Try a guess", f"<p>A guess is fine. This isn't marked.</p><p class=q>{fmt(d['prediction']['question'])}</p>{lines(8)}"),
            self.sheet("F2", "The idea", f"<h3>About your guess</h3><p>{fmt(d['prediction']['answer'])}</p><h3>The idea</h3>{FIGURES[self.name]}<p>{fmt(d['explanation']['text'])}</p><h3>Another way to see it</h3><ul>{idea}</ul>"),
            *self.example(),
            self.sheet("F5", "Worth knowing, then read", f"{facts}<h3>Read for about five minutes</h3><p class=q>{fmt(READ[self.name])}</p>"
                       f"<p>Section {link['section']}, from printed page {link['printed_page']}, on the laptop.</p><p>What did you find?</p>{lines(4)}"),
            # Correction 2: F6 repeats S1, so it is practice and is not counted. F9 is the first unseen question.
            self.attempt("F6", "explain-1", "Close the book (practice)", "<p>Put the other sheets away. Answer from memory. "
                         "You answered this question at the start, so this time it is practice. Afterwards, compare your two answers.</p>"),
            self.compare("F7", "explain-1"), self.repair("F8", "explain-1"),
            self.attempt("F9", "explain-2", "A new question"), self.compare("F10", "explain-2"),
            self.attempt("R1", "reason-1", "What do you remember?", "<p>You have studied this before. Work it out from memory.</p>"),
            self.compare("R2", "reason-1"), self.repair("R3", "reason-1"),
            self.attempt("R4", "reason-2", "A new question"), self.compare("R5", "reason-2"),
            self.sheet("P1", "One step back", "<p>This topic builds on two earlier ideas. These quick questions show whether one of them is in the way.</p>"
                       + "".join(f"<p class=q>{n}. {fmt(c['question'])}</p>{lines(4)}" for n, c in enumerate(checks, 1))),
            self.sheet("P2", "One step back: answers", "".join(f"<p class=q>{n}. {fmt(c['answer'])}</p><p class=s>{ticks('I had this', 'I missed this')}</p>" for n, c in enumerate(checks, 1))
                       + f"<h3>Where would you like to go next?</h3><p class=s>{ticks('revise the earlier idea first', 'try the topic anyway')}</p>"),
            self.sheet("C1", "If there is time: a number question", f"<p class=q>{fmt(filled(compute, v))}</p><p>Use fractions, or two decimal places.</p>{lines(14)}"),
            self.sheet("C2", "Check your number", f"<p>The answer is <b>{fmt(answer(v))}</b>{order_note(compute)}. Within 0.01 is fine. If you were within 0.05, check your rounding and try once more.</p>"
                       f"<h3>One way</h3><p>{fmt(compute['method'])}</p><p>{fmt(v['solution'])}</p><p class=s>Did you use a valid method? {ticks('yes', 'no, or I guessed', 'not sure')}</p>"),
        ]

    def retest(self):
        intro = "<p>No notes and no book. If you don't remember, write what you can.</p>"
        def kind(path, k):
            label, missing = self.retest_kind(path, k)
            rows = "".join(f"<tr><td>{fmt(self.d['points'][e]['text'])}</td><td>{'not shown in the session' if e in missing else 'shown in the session'}</td></tr>"
                           for e in self.items[k]["essential"])
            return (f"<h3>Ideas this question needs</h3><table class=g>{rows}</table>"
                    f"<p><b>Record this retest as: {label}.</b> Report retention and new-problem results separately, never added together.</p>")
        mark = lambda c, k, path: self.sheet(c, "For the facilitator: your own marks", "<p>Mark this <b>before</b> you look at the student's marks.</p><table class=g>"
                                             + "".join(f"<tr><td>{fmt(x)}</td><td>{ticks('yes', 'partly', 'no')}</td></tr>" for x in self.items[k]["must_establish"])
                                             + f"</table><p class=s>Student's code: ______ &nbsp; Lines where we agreed: ____ of ____ {ticks('needs review')}</p>"
                                             + kind(path, k))
        out = []
        for path, key in (("T-F", "explain-3"), ("T-R", "reason-3")):
            who = "first learning" if path == "T-F" else "revision"
            label = "first learning" if path == "T-F" else "revision, or solid then revision"
            out += [self.attempt(f"{path}1", key, "One question, a few days later", intro), self.compare(f"{path}2", key), mark(f"{path}3 ({label})", key, who)]
        return out

    def check(self):
        d = self.d
        qs = [f"<div class=card><p class=q>{n}. {fmt(i['question'])}</p></div>" for n, i in enumerate((i for i in d["items"] if "question" in i), 1)]
        comp = [i for i in d["items"] if "variants" in i]
        qs += [f"<div class=card><p class=q>{n}. {fmt(filled(i, i['variants'][1]))}</p></div>" for n, i in enumerate(comp, 9)]
        box = ticks("right", "unclear", "wrong")
        pts = "".join(f"<tr><td><b>{k}</b><br>{fmt(p['text'])}<br><i>Hint:</i> {fmt(p['hint'])}<br><i>Misconception:</i> {fmt(p['misconception'])}</td><td>{box}</td></tr>" for k, p in d["points"].items())
        ans = ""
        for n, i in enumerate((i for i in d["items"] if "question" in i), 1):
            extra = (f"<p><b>Example given.</b> {fmt(i['illustration'])}</p>" if "illustration" in i else "") + (f"<p><b>Not enough:</b> {fmt(i['not_enough'])}</p>" if "not_enough" in i else "")
            ans += (f"<div class=card><p class=q>{n}. {fmt(i['question'])}</p><p><b>Must show:</b> {'; '.join(fmt(x) for x in i['must_establish'])}</p>{ol(i['model_solution'])}{extra}"
                    f"<p><b>Also valid:</b> {'; '.join(fmt(x) for x in i['also_valid'])}</p><p class=s>{box}{ticks('list rejects a valid answer')}</p></div>")
        for n, i in enumerate(comp, 9):
            ans += (f"<div class=card><p class=q>{n}. Template. {fmt(i['method'])}</p><table class=g>" + "".join(
                f"<tr><td>{'<b>yours</b>' if k == 1 else ''}</td><td>{fmt(filled(i, v))}</td><td><b>{fmt(answer(v))}</b>{order_note(i)}</td><td>{fmt(v['solution'])}</td></tr>" for k, v in enumerate(i["variants"])) + f"</table><p class=s>{box}</p></div>")
        ex = "".join(f"<li>{fmt(s['do'])} <i>{fmt(s['why'])}</i></li>" for s in d["worked_example"]["steps"])
        book = "".join(f"<tr><td>{fmt(x)}</td><td>{ticks('agrees', 'differs', 'not in the book')}</td></tr>" for x in d["verification"]["textbook"]["to_confirm"])
        pre = "".join(f"<p>{fmt(c['question'])} <b>{fmt(c['answer'])}</b></p>" for c in d["prerequisite_checks"])
        note = "r0/packs/" + self.name + ".yaml"
        return [
            page(f"{self.code} check 1", f"{d['title']}: solve these first",
                 f"<p>Start time: ________ &nbsp; Date: ________</p><p>Work on separate paper. <b>Do not turn to the answers yet.</b></p>{''.join(qs)}", note),
            page(f"{self.code} check 2", f"{d['title']}: facts, hints and misconceptions", f"<p>Is each fact true, with its conditions stated? Does the hint help without giving the answer away?</p><table class=g>{pts}</table>", note),
            page(f"{self.code} check 3", f"{d['title']}: lesson content",
                 f"<h3>Guess</h3><p>{fmt(d['prediction']['question'])} <b>{fmt(d['prediction']['answer'])}</b></p><h3>Explanation</h3><p>{fmt(d['explanation']['text'])}</p><ul>{''.join(f'<li>{fmt(x)}</li>' for x in d['intuition'])}</ul>"
                 f"<h3>Worked example: {fmt(d['worked_example']['question'])}</h3><ol>{ex}</ol><h3>Questions about earlier ideas</h3>{pre}<p class=s>{box}</p>", note),
            page(f"{self.code} check 4", f"{d['title']}: answers", f"<p>Compare with yours. Does every line of each proof follow from the one before?</p>{ans}", note),
            page(f"{self.code} check 5", f"{d['title']}: the book, and your result",
                 f"<p>Book: {d['book_links'][0]['book']}, section {d['book_links'][0]['section']}, printed page {d['book_links'][0]['printed_page']}.</p><table class=g>{book}</table>"
                 f"<h3>Errors found</h3><table class=g><tr><th>Where</th><th>What is wrong</th><th>Serious or minor?</th></tr>{'<tr><td>&nbsp;</td><td></td><td></td></tr>' * 6}</table>"
                 "<p><b>Serious</b> means a wrong answer, a false statement, a question with no clear answer, or a marking list that rejects a valid answer.</p>"
                 "<p>Finish time: ________ &nbsp; Minutes, without breaks: ________ &nbsp; Checked by: ________________</p>", note),
        ]


def review_choice(packs):
    """Both unfamiliar questions and one numeric question from each pack, plus one drawn by lot."""
    rng = random.Random(20261218)
    chosen, rest = [], []
    for p in packs:
        comp = [i for i in p.d["items"] if "variants" in i]
        pick = rng.choice(comp)
        chosen += [(p, i, None) for i in p.d["items"] if i["familiarity"] == "unfamiliar"] + [(p, pick, rng.choice(pick["variants"]))]
        rest += [(p, i, rng.choice(i["variants"]) if "variants" in i else None) for i in p.d["items"] if i["familiarity"] != "unfamiliar" and i is not pick]
    chosen.append(rng.choice(rest))
    rng.shuffle(chosen)
    return chosen


def reviewer(packs):
    ask, key = [REVIEW_FORM["intro"]], [REVIEW_FORM["key"]]
    for n, (p, i, v) in enumerate(review_choice(packs), 1):
        text = filled(i, v) if v else i["question"]
        ask.append(page(f"REV-{n}", f"Question {n} of 10", f"<p class=q>{fmt(text)}</p>{lines(17)}<p class=s>Was the question clear? {ticks('yes', 'no')} &nbsp; Minutes: ____</p><p>If it was unclear, why?</p>{lines(2)}"))
        sol = (f"<p><b>{fmt(answer(v))}</b>{order_note(i)}</p><p>{fmt(v['solution'])}</p>" if v else
               f"<p><b>Must show:</b> {'; '.join(fmt(x) for x in i['must_establish'])}</p>{ol(i['model_solution'])}<p><b>Also valid:</b> {'; '.join(fmt(x) for x in i['also_valid'])}</p>")
        key.append(page(f"KEY-{n}", f"Question {n}", f"<p class=q>{fmt(text)}</p>{sol}<table class=g><tr><td>Do the two answers agree?</td><td>{ticks('yes', 'no')}</td></tr>"
                        f"<tr><td>If not, who is right?</td><td>{ticks('reviewer', 'pack', 'both')}</td></tr><tr><td>Would the list reject a valid answer?</td><td>{ticks('yes', 'no')}</td></tr>"
                        f"<tr><td>Error</td><td>{ticks('none', 'minor', 'serious')}</td></tr></table>{lines(2)}", i["id"] + (f" {v['id']}" if v else "")))
    return ask, key


if __name__ == "__main__":
    packs = [Pack(n) for n in NAMES]
    for name, (title, pages) in GENERAL.items():
        build(name, [page(*x) for x in pages], title)
    for p in packs:
        build(f"check_{p.name}", p.check(), f"Content check: {p.name}")
        build(f"student_{p.name}", p.student(), f"Student sheets: {p.name}")
        build(f"retest_{p.name}", p.retest(), f"Retest sheets: {p.name}")
    ask, key = reviewer(packs)
    build("reviewer_worksheet", ask, "Independent reviewer worksheet")
    build("reviewer_answers_FACILITATOR_ONLY", key, "Answers for the reviewer comparison")
    print(sorted(f.name for f in OUT.glob("*.pdf")))
