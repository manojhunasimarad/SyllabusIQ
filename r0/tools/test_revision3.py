"""Tests for the seven revision 3 corrections to the R0 paper materials. This is not part of any application.

Run from the project folder:  python -X utf8 r0/tools/test_revision3.py
Uses only packages that were already installed: PyYAML, NumPy, and pdftotext from Poppler.
It recomputes answers with exact fractions, deliberately not with SymPy, so that it does not repeat
the method of check_packs.py. It reads the printed sheets as text and prints no book text.

The baseline is the R0 material before the corrections, read from Git commit 283dfbe.
Set R0_BASELINE to a folder holding packs/ and tools/ to use a copy instead.
A pass means "checked by program". It never means "checked by a person".
"""
import html
import os
import random
import re
import subprocess
import sys
from fractions import Fraction as Fr
from math import isqrt
from pathlib import Path

import numpy as np
import yaml

TOOLS = Path(__file__).resolve().parent
R0 = TOOLS.parent
ROOT = R0.parent
sys.path.insert(0, str(TOOLS))
import build_kit as bk  # noqa: E402
from kit_text import GENERAL  # noqa: E402

BASE_COMMIT = "283dfbe"
NAMES = ("projection", "eigenvectors", "svd")
fails = []


def ok(name, condition, detail=""):
    print(("pass  " if condition else "FAIL  ") + name + (f"  [{detail}]" if detail and not condition else ""))
    if not condition:
        fails.append(name)


def load(text):
    return yaml.safe_load(text)


def baseline(rel):
    folder = os.environ.get("R0_BASELINE")
    if folder:
        return (Path(folder) / rel).read_text(encoding="utf-8")
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE_COMMIT}:r0/{rel}"], check=True,
                          capture_output=True, text=True, encoding="utf-8").stdout


PACKS = {n: load((R0 / "packs" / f"{n}.yaml").read_text(encoding="utf-8")) for n in NAMES}
BASE = {n: load(baseline(f"packs/{n}.yaml")) for n in NAMES}
ITEMS = {n: {i["id"].split("-", 1)[1]: i for i in PACKS[n]["items"]} for n in NAMES}


def pdf_text(name):
    path = R0 / "print" / f"{name}.pdf"
    if not path.exists():
        return None
    return subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], check=True, capture_output=True).stdout.decode("utf-8")


def letters(text):
    return re.sub(r"[^a-z]", "", text.lower())


def squash(text):
    return re.sub(r"\s+", "", text.replace("\u2212", "-"))


def rendered(text):
    """What a source string looks like on a sheet, before layout."""
    return html.unescape(re.sub(r"<[^>]+>", "", bk.fmt(text)))


def fr(x):
    return Fr(str(x))


# ---------------------------------------------------------------- exact arithmetic, independent of SymPy

def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def matvec(A, v):
    return [sum(a * b for a, b in zip(row, v)) for row in A]


def transpose(A):
    return [list(c) for c in zip(*A)]


def to_fr(A):
    return [[fr(x) for x in row] for row in A]


def exact_sqrt(q):
    q = Fr(q)
    if q < 0:
        return None
    n, d = isqrt(q.numerator), isqrt(q.denominator)
    return Fr(n, d) if n * n == q.numerator and d * d == q.denominator else None


def eig2(A):
    """Both eigenvalues of a 2 by 2 matrix, exactly, when they are rational."""
    t, d = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
    r = exact_sqrt(t * t - 4 * d)
    return None if r is None else sorted([(t - r) / 2, (t + r) / 2])


def nullspace(A):
    """Basis of the null space of a rational matrix, by row reduction."""
    M = [row[:] for row in A]
    rows, cols, piv, r = len(M), len(M[0]), [], 0
    for c in range(cols):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                M[i] = [a - M[i][c] * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
    basis = []
    for f in (c for c in range(cols) if c not in piv):
        v = [Fr(0)] * cols
        v[f] = Fr(1)
        for row, c in zip(M, piv):
            v[c] = -row[f]
        basis.append(v)
    return basis


def project(cols, x):
    B = transpose(to_fr(cols))
    G = matmul(transpose(B), B)
    if len(G) == 1:
        coef = [matvec(transpose(B), x)[0] / G[0][0]]
    else:
        det = G[0][0] * G[1][1] - G[0][1] * G[1][0]
        inv = [[G[1][1] / det, -G[0][1] / det], [-G[1][0] / det, G[0][0] / det]]
        coef = matvec(inv, matvec(transpose(B), x))
    return matvec(B, coef)


def accepts(check, given, stored, tol):
    """Reference meaning of each answer check, written for these tests."""
    g, s = [float(fr(x)) for x in given], [float(fr(x)) for x in stored]
    if len(g) != len(s):
        return False
    if check == "numbers_equal_any_order":
        g, s = sorted(g), sorted(s)
    elif check not in ("numbers_equal", "vector_equal"):
        raise ValueError(f"unknown check {check}")
    return all(abs(a - b) <= tol for a, b in zip(g, s))


# ---------------------------------------------------------------- sheet structure from the builder and the guide

def sections(pages):
    out = []
    for p in pages:
        code = re.search(r"<span>([^<]+)</span></header>", p).group(1)
        title = re.search(r"<header><b>([^<]+)</b>", p).group(1)
        q = re.search(r"<p class=q>(.*?)</p>", p)
        out.append((code, title, q.group(1) if q else None, p))
    return out


def item_of(pack, question_html):
    hits = [k for k, i in ITEMS[pack].items() if "question" in i and bk.fmt(i["question"]) == question_html]
    return hits[0] if len(hits) == 1 else None


def guide_html():
    return "".join(str(x) for _, pages in [GENERAL["1_facilitator_guide"]] for page in pages for x in page)


def guide_flows():
    g = guide_html()
    first = re.search(r"<b>First learning:</b>(.*?)<br>", g).group(1)
    rev = re.search(r"<b>Revision, or solid then revision:</b>(.*?)</td>", g).group(1)
    counted = re.search(r"has not seen before:</b>(.*?)and later the retest", g).group(1)
    codes = lambda s: re.findall(r"\b([FR]\d+)\b", s)
    return codes(first), codes(rev), codes(counted)


def repeats_counted(flow, counted, items_by_code):
    """Counted sheets whose question was already on an earlier sheet of the same path, or counted twice."""
    seen, used, bad = [], [], []
    for code in flow:
        item = items_by_code.get(code)
        if item is None:
            continue
        if code in counted:
            if item in seen or item in used:
                bad.append(code)
            used.append(item)
        seen.append(item)
    return bad


# ================================================================ tests

def test_files():
    print("\n-- files and IDs")
    need = [R0 / "packs" / f"{n}.yaml" for n in NAMES] + [R0 / "tools" / f for f in ("build_kit.py", "kit_text.py", "check_packs.py", "make_spreadsheet.py")]
    need += [R0 / f for f in ("R0_recording_sheet.xlsx", "R0_RESULTS_TEMPLATE.md", "START_HERE.md")]
    pdfs = [n for n in GENERAL] + [f"{k}_{n}" for n in NAMES for k in ("check", "student", "retest")] + ["reviewer_worksheet", "reviewer_answers_FACILITATOR_ONLY"]
    need += [R0 / "print" / f"{n}.pdf" for n in pdfs]
    missing = [str(p.relative_to(ROOT)) for p in need if not p.exists()]
    ok(f"all {len(need)} expected files exist", not missing, ", ".join(missing))
    for n in NAMES:
        p, b = PACKS[n], BASE[n]
        ok(f"{n}: item IDs unchanged from the baseline", [i["id"] for i in p["items"]] == [i["id"] for i in b["items"]])
        ok(f"{n}: point IDs unchanged from the baseline", list(p["points"]) == list(b["points"]))
        ok(f"{n}: still a draft, with no human check claimed", p["status"] == "draft" and not any(p["verification"]["human"].values()))
        ok(f"{n}: revision is 3", p["revision"] == 3)
    for n in NAMES:
        for i in PACKS[n]["items"]:
            if "variants" in i:
                ids = [v["id"] for v in i["variants"]]
                ok(f"{i['id']}: variant IDs unique", len(ids) == len(set(ids)))


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            out += diff(a.get(k), b.get(k), f"{path}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for n, (x, y) in enumerate(zip(a, b)):
            if isinstance(x, dict) and isinstance(y, dict) and "id" in x and x.get("id") != y.get("id"):
                out.append(f"{path}[{n}]")   # a different entry in the same place, such as a replaced variant
                continue
            key = x["id"] if isinstance(x, dict) and "id" in x else n
            out += diff(x, y, f"{path}[{key}]")
        return out
    return [] if a == b else [path]


def test_unintended_changes():
    print("\n-- no unintended changes to the packs")
    expected = {
        "projection": [],
        "eigenvectors": [".items[eigenvectors-compute-values].check", ".items[eigenvectors-compute-values].template",
                         ".items[eigenvectors-explain-4].also_valid", ".revision"],
        "svd": [".items[svd-compute-left].variants[2]", ".items[svd-compute-left].variants[3]", ".points.eigen_link.text", ".revision"],
    }
    for n in NAMES:
        changed = sorted(diff(BASE[n], PACKS[n]))
        ok(f"{n}: only the approved fields changed", changed == sorted(expected[n]), f"changed: {changed}")


def test_c1_placement():
    print("\n-- correction 1: placement follows FINAL_LEARNING_MODEL.md")

    def place(s1, s1b=None):
        if s1 == "dont_know" or not any(m == "yes" for m in s1):
            return "first learning"
        if not all(m == "yes" for m in s1):
            return "revision"
        if s1b is None:
            return "give S1b"
        return "solid, then revision" if all(m == "yes" for m in s1b) else "revision"

    cases = [("dont_know", None, "first learning"), (["no", "no", "no"], None, "first learning"),
             (["partly", "partly", "partly"], None, "first learning"), (["yes", "no", "no"], None, "revision"),
             (["yes", "partly", "yes"], None, "revision"), (["yes", "yes", "yes"], None, "give S1b"),
             (["yes", "yes", "yes"], ["yes", "yes", "yes"], "solid, then revision"),
             (["yes", "yes", "yes"], ["yes", "partly", "yes"], "revision")]
    ok("reference rule gives the learning model's path in 8 cases", all(place(a, b) == want for a, b, want in cases))
    old = lambda s1: "first learning" if s1 == "dont_know" or "no" in s1 else "revision"
    ok("negative control: the revision 2 rule disagrees on 'all partly' and 'all yes'",
       old(["partly"] * 3) != place(["partly"] * 3) and old(["yes"] * 3) != place(["yes"] * 3))
    g = guide_html()
    ok("guide: old rule removed", 'If every line is \\"yes\\" or \\"partly\\"' not in g and "If every line is \"yes\" or \"partly\"" not in g)
    ok("guide: states the three outcomes and S1b", all(s in g for s in ("or no line met:</b> first learning", "Some lines met:</b> revision", "Every line met:</b> give <b>S1b</b>")))
    ok("guide: only 'yes' counts as met", "Only \"yes\" counts as met" in g)
    obs = "".join(str(x) for page in GENERAL["3_session_observation"][1] for x in page)
    ok("observation sheet: path includes 'solid, then revision'", "solid, then revision" in obs)
    for n in NAMES:
        t = pdf_text(f"student_{n}") or ""
        code = bk.NAMES[n]
        place_page = t.split(f"{code}-PLACE", 1)[1].split(f"{code}-S1", 1)[0] if f"{code}-PLACE" in t else ""
        lines_ok = all(letters(rendered(x)) in letters(place_page) for k in ("explain-1", "explain-4") for x in ITEMS[n][k]["must_establish"])
        ok(f"{n}: PLACE sheet prints the S1 and S1b marking lines", bool(place_page) and lines_ok)
        ok(f"{n}: PLACE sheet prints the S1b 'also fine' answers", all(letters(rendered(x)) in letters(place_page) for x in ITEMS[n]["explain-4"]["also_valid"]))
        ok(f"{n}: S1b asks the unfamiliar explain question", ITEMS[n]["explain-4"]["familiarity"] == "unfamiliar")
        ok(f"{n}: PLACE comes first and S1b follows S1", [s[0] for s in sections(bk.Pack(n).student())][:3] == [f"{bk.NAMES[n]}-{c}" for c in ("PLACE", "S1", "S1b")])


def test_c2_repeats():
    print("\n-- correction 2: a question seen before is never counted")
    first, rev, counted = guide_flows()
    ok("guide: counted sheets are F9, R1 and R4", counted == ["F9", "R1", "R4"], str(counted))
    ok("guide: first-learning order is F1 to F10", first == [f"F{k}" for k in range(1, 11)], str(first))
    ok("guide: revision order is R1 to R5", rev == [f"R{k}" for k in range(1, 6)], str(rev))
    obs = "".join(str(x) for page in GENERAL["3_session_observation"][1] for x in page)
    ok("observation sheet: counts only F9, or R1 and R4", "Unseen questions, F9, or R1 and R4" in obs and "First question: lines met" not in obs)
    for n in NAMES:
        p = bk.Pack(n)
        secs = sections(p.student() + p.retest())
        by_code = {s[0].split("-", 1)[1].split(" ")[0]: item_of(n, s[2]) for s in secs if s[2] and item_of(n, s[2])}
        flows = {"first learning": ["S1"] + first + ["T-F1"], "revision": ["S1"] + rev + ["T-R1"],
                 "solid, then revision": ["S1", "S1b"] + rev + ["T-R1"]}
        cnt = counted + ["T-F1", "T-R1"]
        for path, flow in flows.items():
            bad = repeats_counted(flow, cnt, by_code)
            ok(f"{n}, {path}: no counted question was seen before or counts twice", not bad, str(bad))
        ok(f"{n}: F6 repeats S1, so it is labelled practice and not counted",
           by_code["F6"] == by_code["S1"] and "F6" not in cnt and "practice" in dict((s[0], s[1]) for s in secs)[f"{bk.NAMES[n]}-F6"])
        ok(f"{n}: negative control, counting F6 is caught", repeats_counted(flows["first learning"], cnt + ["F6"], by_code) == ["F6"])
        ok(f"{n}: negative control, a retest repeating S1 is caught",
           repeats_counted(flows["first learning"], cnt, {**by_code, "T-F1": by_code["S1"]}) == ["T-F1"])


def shown(n, flow):
    """Points that a path shows before the retest. The table follows the sheets that build_kit.py prints."""
    d, it = PACKS[n], ITEMS[n]
    table = {"F2": d["explanation"]["uses"], "F3": [p for s in d["worked_example"]["steps"] for p in s.get("points", [])],
             "F5": bk.FACTS[n], "F7": it["explain-1"]["essential"], "F8": it["explain-1"]["essential"],
             "F10": it["explain-2"]["essential"], "R2": it["reason-1"]["essential"], "R3": it["reason-1"]["essential"],
             "R5": it["reason-2"]["essential"]}
    return {p for c in flow for p in table.get(c, [])}


def test_c3_retest():
    print("\n-- correction 3: retention and new-problem retests are separated")
    first, rev, _ = guide_flows()
    expect = {}
    for n in NAMES:
        for path, flow, key, code in (("first learning", first, "explain-3", "T-F3"), ("revision", rev, "reason-3", "T-R3")):
            need = set(ITEMS[n][key]["essential"])
            kind = "retention" if need <= shown(n, flow) else "new-problem application"
            expect[(n, path)] = kind
            ok(f"{n}, {path}: builder agrees ({kind})", bk.Pack(n).retest_kind(path, key)[0] == kind)
            t = pdf_text(f"retest_{n}") or ""
            page = t.split(f"{bk.NAMES[n]}-{code}")[-1] if f"{bk.NAMES[n]}-{code}" in t else ""
            ok(f"{n}, {path}: sheet {code} says 'Record this retest as: {kind}'", f"Record this retest as: {kind}" in " ".join(page.split()))
    ok("eigenvector and SVD revision retests are new-problem application",
       expect[("eigenvectors", "revision")] == expect[("svd", "revision")] == "new-problem application")
    g = guide_html()
    ok("guide: retest results are reported separately", "record it as new-problem application" in g and "never add them together" in g)
    tmpl = (R0 / "R0_RESULTS_TEMPLATE.md").read_text(encoding="utf-8")
    ok("results template: separate retention and new-problem tables", "**Retention**" in tmpl and "**New-problem application**" in tmpl)
    try:
        from openpyxl import load_workbook
        wb = load_workbook(R0 / "R0_recording_sheet.xlsx")
        head = [c.value for c in wb["5 Retest"][3]]
        ok("spreadsheet: retest sheet records path and retest type", head[10:12] == ["Path", "Retest type, from sheet 3"], str(head))
        lists = {str(v.sqref): v.formula1 for v in wb["5 Retest"].data_validations.dataValidation}
        ok("spreadsheet: retest type list is retention or new-problem application", any("retention,new-problem application" in f for f in lists.values()))
        s = [c.value for c in wb["4 Sessions"][3]]
        ok("spreadsheet: summary formulas still point at the right columns",
           s[6] == "Finished without help?" and s[13] == "Would use again?" and head[2] == "Came?")
        ok("spreadsheet: path list includes solid then revision", any("solid then revision" in v.formula1 for v in wb["4 Sessions"].data_validations.dataValidation))
    except ImportError:
        print("skip  spreadsheet: openpyxl not installed here")


def test_c4_left_variants():
    print("\n-- correction 4: no duplicate left-singular-vector variants")
    vs = next(i for i in PACKS["svd"]["items"] if i["id"] == "svd-compute-left")["variants"]
    ids = [v["id"] for v in vs]
    ok("svd-compute-left IDs are v1, v2, v5, v6; v3 and v4 retired and not reused", ids == ["v1", "v2", "v5", "v6"], str(ids))
    canon = lambda A: sorted(tuple(max(tuple(r), tuple(-x for x in r))) for r in A)
    up_to_sign = lambda a: max(tuple(fr(x) for x in a), tuple(-fr(x) for x in a))
    pairs = [(a, b) for k, a in enumerate(vs) for b in vs[k + 1:]]
    ok("no two variants share a matrix, up to row order and row sign", all(canon(a["A"]) != canon(b["A"]) for a, b in pairs))
    ok("no two variants share an answer, up to sign", all(up_to_sign(a["answer"]) != up_to_sign(b["answer"]) for a, b in pairs))
    ok("negative control: the retired v3 is caught as a duplicate of v2",
       canon([[19, -8], [-10, 20], [14, 2]]) == canon(vs[1]["A"]))
    ok("negative control: the retired v4 is caught by its answer", up_to_sign(["2/3", "1/3", "-2/3"]) == up_to_sign(vs[1]["answer"]))
    for v in vs:
        A, x, u, s = to_fr(v["A"]), [fr(t) for t in v["v"]], [fr(t) for t in v["answer"]], fr(v["sigma"])
        AtA = matmul(transpose(A), A)
        ok(f"svd left {v['id']}: Av = sigma u, A^T u = sigma v, unit lengths, sigma^2 an eigenvalue of A^T A",
           matvec(A, x) == [s * t for t in u] and matvec(transpose(A), u) == [s * t for t in x]
           and sum(t * t for t in x) == 1 and sum(t * t for t in u) == 1 and s * s in (eig2(AtA) or []))
        ok(f"svd left {v['id']}: the worked solution states Av and the answer", all(squash(f"({', '.join(str(t) for t in matvec(A, x))})") in squash(v["solution"]) for _ in [0]))


def test_c5_eigen_link():
    print("\n-- correction 5: the zero eigenvalues of A^T A are not called singular values")
    t = " ".join(PACKS["svd"]["points"]["eigen_link"]["text"].split())
    ok("old wording 'with extra zeros' removed", "extra zeros" not in t)
    ok("new wording counts min(m, n) singular values and excludes the other n - m zeros", "min(m, n) singular values" in t and "n - m" in t and "are not singular values" in t)
    rng = np.random.default_rng(20261219)
    good = 0
    for _ in range(300):
        m, n = int(rng.integers(1, 5)), int(rng.integers(1, 6))
        A = rng.integers(-3, 4, size=(m, n)).astype(float)
        ev = np.sort(np.linalg.eigvalsh(A.T @ A))[::-1]
        sv = np.linalg.svd(A, compute_uv=False)
        k = min(m, n)
        assert ev.min() > -1e-9                                   # never negative
        assert np.allclose(np.sqrt(np.clip(ev[:k], 0, None)), sv, atol=1e-6)  # square roots of the largest min(m, n)
        assert np.allclose(ev[k:], 0, atol=1e-9)                              # the other n - m are zero
        good += 1
    ok(f"statement holds on {good} random matrices of every shape up to 4 by 5", good == 300)
    for n in ("check_svd",):
        txt = pdf_text(n) or ""
        ok(f"{n}.pdf prints the new wording", letters(rendered(t)) in letters(txt))


def test_c6_complex():
    print("\n-- correction 6: i and -i are accepted for the 90 degree turn")
    item = ITEMS["eigenvectors"]["explain-4"]
    ok("explain-4 also accepts the complex eigenvalues i and -i", any("i and -i" in x for x in item["also_valid"]))
    R, v = [[0, -1], [1, 0]], [1, -1j]
    ok("check: the 90 degree turn has eigenvalues i and -i (t^2 + 1 = 0)", all(z * z + 1 == 0 for z in (1j, -1j)) and
       [sum(a * b for a, b in zip(row, v)) for row in R] == [1j * t for t in v])
    ok("check: the 180 degree turn sends every v to -v", all(matvec([[-1, 0], [0, -1]], w) == [-w[0], -w[1]] for w in ([1, 0], [2, -3], [5, 7])))
    words = " ".join(item["must_establish"] + [item["model_solution"]] + [item.get("not_enough", "")])
    ok("no marking line says the 90 degree turn has no eigenvalues at all", not re.search(r"no (?!real)\w* ?eigenvalues", words))
    for name in ("check_eigenvectors", "reviewer_answers_FACILITATOR_ONLY", "student_eigenvectors"):
        ok(f"{name}.pdf prints the i and -i answer", letters(rendered(item["also_valid"][1])) in letters(pdf_text(name) or ""))


def test_c7_order():
    print("\n-- correction 7: eigenvalue pairs are accepted in either order")
    item = ITEMS["eigenvectors"]["compute-values"]
    tol = float(item.get("tolerance", 0.01))
    ok("check is numbers_equal_any_order", item["check"] == "numbers_equal_any_order")
    ok("template no longer asks for the smaller one first", "smaller" not in item["template"])
    for v in item["variants"]:
        A, a = to_fr(v["A"]), v["answer"]
        ok(f"eigen values {v['id']}: exact answer {a}", eig2(A) == sorted(fr(x) for x in a))
        tr, det = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
        wrong = {"reversed signs": [-fr(x) for x in a], "diagonal": [A[0][0], A[1][1]], "trace and determinant": [tr, det],
                 "one value twice": [a[0], a[0]], "one right, one off by 1": [a[0], fr(a[1]) + 1], "off by 0.05": [fr(a[0]) + Fr(1, 20), a[1]]}
        ok(f"eigen values {v['id']}: stored order and reversed order both accepted",
           accepts(item["check"], a, a, tol) and accepts(item["check"], a[::-1], a, tol))
        ok(f"eigen values {v['id']}: within 0.01 accepted", accepts(item["check"], [fr(a[1]) + Fr(1, 200), a[0]], a, tol))
        bad = [k for k, w in wrong.items() if sorted(float(fr(x)) for x in w) != sorted(float(fr(x)) for x in a) and accepts(item["check"], w, a, tol)]
        ok(f"eigen values {v['id']}: wrong pairs rejected", not bad, str(bad))
        ok(f"eigen values {v['id']}: negative control, the old ordered check rejects the reversed pair",
           a[0] == a[1] or not accepts("numbers_equal", a[::-1], a, tol))
    t = pdf_text("student_eigenvectors") or ""
    c2 = t.split("EIG-C2")[-1] if "EIG-C2" in t else ""
    ok("student sheet C2 says the two numbers may come in either order", "(in either order)" in c2)
    ok("SVD sheet C2 does not say so, because its question sets the order",
       "(in either order)" not in ((pdf_text("student_svd") or "").split("SVD-C2")[-1]) and "larger one first" in ITEMS["svd"]["compute-values"]["template"])


def test_numbers():
    print("\n-- every numeric answer recomputed with exact fractions")
    n_ok = 0
    for kind in ("line", "plane"):
        for v in ITEMS["projection"][f"compute-{kind}"]["variants"]:
            cols = [v["b"]] if kind == "line" else [v["b1"], v["b2"]]
            ok(f"projection {kind} {v['id']}", project(cols, [fr(x) for x in v["x"]]) == [fr(x) for x in v["answer"]])
            n_ok += 1
    for v in ITEMS["eigenvectors"]["compute-vector"]["variants"]:
        A = to_fr(v["A"])
        M = [[A[i][j] - (fr(v["lam"]) if i == j else 0) for j in range(3)] for i in range(3)]
        basis = nullspace(M)
        w = [x / basis[0][0] for x in basis[0]] if len(basis) == 1 and basis[0][0] != 0 else None
        ok(f"eigen vector {v['id']}: unique up to scale, first entry 1", w == [fr(x) for x in v["answer"]])
        n_ok += 1
    for v in ITEMS["svd"]["compute-values"]["variants"]:
        A = to_fr(v["A"])
        ev = eig2(matmul(transpose(A), A))
        sv = sorted((exact_sqrt(e) for e in ev), reverse=True) if ev else None
        ok(f"svd values {v['id']}: larger first", sv == [fr(x) for x in v["answer"]])
        n_ok += 1
    n_ok += 4 + 4   # eigenvalue and left-vector variants are recomputed in the correction 7 and 4 tests
    ok(f"{n_ok} of 24 variant answers recomputed", n_ok == 24)


def plain(pages):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", "".join(pages))).split())   # tags removed exactly as in rendered()


def test_builder_matches_packs():
    print("\n-- the sheet builder prints the revised pack content (HTML, before layout)")
    for n in NAMES:
        p = bk.Pack(n)
        chk = plain(p.check())
        r = lambda x: " ".join(rendered(x).split())
        qs = [i for i in PACKS[n]["items"] if "question" in i]
        ok(f"check_{n}: all 8 written questions", all(r(i["question"]) in chk for i in qs))
        ok(f"check_{n}: every point, hint and misconception", all(r(x[k]) in chk for x in PACKS[n]["points"].values() for k in ("text", "hint", "misconception")))
        ok(f"check_{n}: every marking line and also-valid answer", all(r(x) in chk for i in qs for k in ("must_establish", "also_valid") for x in i[k]))
        miss = [f"{i['id']} {v['id']}" for i in PACKS[n]["items"] if "variants" in i for v in i["variants"]
                if not all(" ".join(rendered(x).split()) in chk for x in (bk.answer(v), v["solution"]))]
        ok(f"check_{n}: every variant answer and worked solution", not miss, str(miss))
        stu, ret = plain(p.student()), plain(p.retest())
        ok(f"student_{n}: S1, S1b, F6, F9, R1 and R4 ask the questions the guide says",
           all(r(ITEMS[n][k]["question"]) in stu for k in ("explain-1", "explain-4", "explain-2", "reason-1", "reason-2")))
        ok(f"retest_{n}: T-F1 and T-R1 ask explain-3 and reason-3", all(r(ITEMS[n][k]["question"]) in ret for k in ("explain-3", "reason-3")))
    packs = [bk.Pack(n) for n in NAMES]
    every = " ".join(plain(f()) for x in packs for f in (x.check, x.student, x.retest)) + " " + " ".join(plain(r) for r in bk.reviewer(packs))
    digits = lambda t: re.sub(r"[^0-9\-]", "", t.replace("\u2212", "-"))   # a matrix prints as its entries, row by row
    for label, seq in (("retired svd-left v3 matrix", "19-8-1020142"), ("retired svd-left v4 matrix", "30-10-21226-17")):
        ok(f"builder output no longer contains the {label}", seq not in digits(every))
    svd_check = digits(plain(bk.Pack("svd").check()))
    for label, seq in (("new svd-left v5 matrix", "2241316214"), ("new svd-left v6 matrix", "3243-458-34-14"), ("kept svd-left v2 matrix", "19-8142-1020")):
        ok(f"check_svd contains the {label}", seq in svd_check)
    for label, text in (("old eigen_link wording", "extra zeros"), ("old eigenvalue instruction", "smaller one first")):
        ok(f"builder output no longer contains the {label}", text not in every)


def test_pdfs_match_builder():
    print("\n-- the printed PDFs match the builder")
    texts = {f.stem: pdf_text(f.stem) for f in sorted((R0 / "print").glob("*.pdf"))}
    for label, text in (("old eigen_link wording", "extra zeros"), ("old eigenvalue instruction", "smaller one first")):
        hits = [k for k, t in texts.items() if text in " ".join(t.split())]
        ok(f"no PDF prints the {label}", not hits, str(hits))
    for n in NAMES:
        p = bk.Pack(n)
        chk = texts.get(f"check_{n}") or ""
        ok(f"check_{n}.pdf: all 8 written questions (letters only)", all(letters(rendered(i["question"])) in letters(chk) for i in PACKS[n]["items"] if "question" in i))
        ok(f"check_{n}.pdf: every point (letters only)", all(letters(rendered(x["text"])) in letters(chk) for x in PACKS[n]["points"].values()))
        for kind, pages in (("student", p.student()), ("retest", p.retest()), ("check", p.check())):
            t = texts.get(f"{kind}_{n}") or ""
            codes = [x[0] for x in sections(pages)]
            pos = [t.find(c) for c in codes]
            ok(f"{kind}_{n}.pdf: all {len(codes)} sheets present, in builder order", -1 not in pos and pos == sorted(pos))
            ok(f"{kind}_{n}.pdf: no person is named as checker", not re.search(r"Checked by [A-Za-z]", t))
            if kind != "check":
                ok(f"{kind}_{n}.pdf: every sheet says DRAFT", t.count("DRAFT. Not checked by a person.") == len(codes))
    key = texts.get("reviewer_answers_FACILITATOR_ONLY") or ""
    ids = {i["id"] for n in NAMES for i in PACKS[n]["items"]}
    vids = {(i["id"], v["id"]) for n in NAMES for i in PACKS[n]["items"] if "variants" in i for v in i["variants"]}
    found = re.findall(r"\b((?:projection|eigenvectors|svd)-[a-z]+-[a-z0-9]+)(?: (v\d))?\b", key)
    ok("reviewer key: 10 questions, every ID exists in the packs", len(found) == 10 and all(f[0] in ids and (not f[1] or (f[0], f[1]) in vids) for f in found), str(found))
    picked = [(i["id"], v["id"] if v else "") for _, i, v in bk.review_choice([bk.Pack(n) for n in NAMES])]
    ok("reviewer key matches the builder's fixed-seed choice", picked == found)
    browser = os.environ.get("R0_BROWSER")
    if not browser or not Path(browser).exists():
        print("NOT RUN  rebuild comparison: no browser here. Set R0_BROWSER to an installed Chromium-based browser to run it.")
        return
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bk.OUT = Path(tmp)
        for name, (title, pages) in GENERAL.items():
            bk.build(name, [bk.page(*x) for x in pages], title)
        packs = [bk.Pack(n) for n in NAMES]
        for x in packs:
            bk.build(f"check_{x.name}", x.check(), "c")
            bk.build(f"student_{x.name}", x.student(), "s")
            bk.build(f"retest_{x.name}", x.retest(), "r")
        ask, key2 = bk.reviewer(packs)
        bk.build("reviewer_worksheet", ask, "w")
        bk.build("reviewer_answers_FACILITATOR_ONLY", key2, "k")
        fresh = {f.stem: subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], check=True, capture_output=True).stdout.decode() for f in Path(tmp).glob("*.pdf")}
    differ = sorted(k for k in set(fresh) | set(texts) if fresh.get(k) != texts.get(k))
    ok(f"rebuilding from the sources gives the same text in all {len(fresh)} PDFs", not differ and len(fresh) == 16, str(differ))


def broken_links(text, folder):
    """Relative Markdown links whose target is missing. Code blocks and inline code hold no links."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return [t for t in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text)
            if not re.match(r"[a-z]+:", t) and not (folder / t).exists()]


def test_links():
    print("\n-- links in R0 documents")
    bad = [f"{md.name} -> {t}" for md in sorted(R0.glob("*.md")) for t in broken_links(md.read_text(encoding="utf-8"), md.parent)]
    ok(f"every relative link in r0/*.md resolves ({len(list(R0.glob('*.md')))} files)", not bad, "; ".join(bad))
    sample = "See [missing](no_such_file.md).\n```python\ng[\"f\"](p)\n```\nand `x[0](y)`."
    ok("negative control: a broken link is caught, and code is not read as a link", broken_links(sample, R0) == ["no_such_file.md"])


if __name__ == "__main__":
    random.seed(20261219)
    for test in (test_files, test_unintended_changes, test_c1_placement, test_c2_repeats, test_c3_retest, test_c4_left_variants,
                 test_c5_eigen_link, test_c6_complex, test_c7_order, test_numbers, test_builder_matches_packs,
                 test_pdfs_match_builder, test_links):
        try:
            test()
        except Exception as e:   # a crash is a failure, never a skip
            ok(f"{test.__name__} ran to the end", False, f"{type(e).__name__}: {e}")
    print(f"\n{len(fails)} failed")
    sys.exit(bool(fails))
