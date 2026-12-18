"""Checks the three R0 content packs. This is not part of any application.

Run from the project folder:  python -X utf8 r0/tools/check_packs.py
It uses packages that were already installed (PyYAML, SymPy, PyMuPDF) and prints no book text.
A pass means "checked by program". It never means "checked by a person".
"""
import random
import re
import sys
from pathlib import Path

import sympy as sp
import yaml

ROOT = Path(__file__).resolve().parents[2]
M, R = sp.Matrix, sp.Rational
random.seed(20261218)
fails = []


def ok(name, condition):
    print(("pass  " if condition else "FAIL  ") + name)
    if not condition:
        fails.append(name)


def vec(values):
    return M([sp.nsimplify(sp.sympify(str(v))) for v in values])


def near(a, b, tol=R(1, 100)):
    return a.shape == b.shape and all(abs(sp.N(x)) <= tol for x in (a - b))


def project(B, x):
    return B * (B.T * B).inv() * B.T * x


def rand(m, n, k=3):
    return M(m, n, lambda *_: random.randint(-k, k))


class UniqueLoader(yaml.SafeLoader):
    """The standard loader silently keeps the last of two identical keys."""


def no_duplicates(loader, node, deep=False):
    keys = [loader.construct_object(k, deep=deep) for k, _ in node.value]
    if len(keys) != len(set(keys)):
        raise ValueError(f"duplicate key near line {node.start_mark.line + 1}")
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, no_duplicates)


def load(name):
    text = (ROOT / "r0/packs" / f"{name}.yaml").read_text(encoding="utf-8")
    return yaml.load(text, UniqueLoader)


def structure(p):
    n, items = p["id"], p["items"]
    ok(f"{n}: draft, with no human check claimed", p["status"] == "draft" and not any(p["verification"]["human"].values()))
    ok(f"{n}: book link not confirmed", not any(b["confirmed_by_person"] for b in p["book_links"]))
    ids = [i["id"] for i in items]
    ok(f"{n}: 10 unique item IDs", len(ids) == len(set(ids)) == 10)
    for skill in ("explain", "reason"):
        ok(f"{n}: four {skill} questions (same, changed, changed, unfamiliar)",
           [i["familiarity"] for i in items if i["skill"] == skill] == ["same", "changed", "changed", "unfamiliar"])
    ok(f"{n}: two templates with four variants", [len(i["variants"]) for i in items if "variants" in i] == [4, 4])
    used = {e for i in items for e in i["essential"]}
    ok(f"{n}: every point is tested, and every reference exists", used == set(p["points"]))
    ok(f"{n}: every written item has a marking list and solution",
       all(i.get("must_establish") and i.get("model_solution") for i in items if "question" in i))
    ok(f"{n}: explanation has 80 words or fewer ({len(p['explanation']['text'].split())})", len(p["explanation"]["text"].split()) <= 80)


def items(p, suffix):
    return next(i for i in p["items"] if i["id"] == f"{p['id']}-compute-{suffix}")["variants"]


def check_projection(p):
    for kind in ("line", "plane"):
        for v in items(p, kind):
            x = M(v["x"])
            cols = [v["b"]] if kind == "line" else [v["b1"], v["b2"]]
            B, a = M(cols).T, vec(v["answer"])
            ok(f"projection {kind} {v['id']}: exact answer", project(B, x) == a)
            separate = sum((project(M(c), x) for c in cols), sp.zeros(len(x), 1))
            wrong = [B * B.T * x] + ([separate] if kind == "plane" else [])
            ok(f"projection {kind} {v['id']}: common mistakes do not pass", not any(near(w, a) for w in wrong))
    good = 0
    for _ in range(200):
        n = random.randint(2, 5)
        k = random.randint(1, n - 1)
        B = rand(n, k)
        if B.rank() < k:
            assert (B.T * B).det() == 0
            continue
        P, x, u = B * (B.T * B).inv() * B.T, rand(n, 1, 5), B * rand(k, 1)
        q = P * x
        assert (B.T * B).det() != 0 and P * P == P and P.T == P and (B.T * (x - q)).is_zero_matrix
        assert (x - u).dot(x - u) == (x - q).dot(x - q) + (q - u).dot(q - u)
        good += 1
    ok(f"projection: points hold on {good} random cases", good > 100)
    S = M([[1, 1], [0, 0]])
    ok("projection: slanted example", S * S == S and S.T != S and (M([0, 1]) - S * M([0, 1])).dot(S * M([0, 1])) == -1)
    B = M([[1, 0], [0, 1], [1, 1]])
    ok("projection: worked example and prediction", project(B, M([6, 0, 3])) == M([5, -1, 4]) and project(M([1, 1]), M([4, 0])) == M([2, 2]))
    X, y = M([[1, 1], [1, 2], [1, 4]]), M([2, 3, 7])
    a, b = sp.symbols("a b")
    r = y - X * M([a, b])
    s = sp.solve([sp.diff(r.dot(r), a), sp.diff(r.dot(r), b)], [a, b])
    ok("projection: least squares by calculus agrees", X * M([s[a], s[b]]) == project(X, y))


def check_eigen(p):
    for v in items(p, "values"):
        A, a = M(v["A"]), vec(v["answer"])
        ok(f"eigen values {v['id']}: exact answer", sorted(A.eigenvals(multiple=True)) == list(a))
        diagonal = M(sorted([A[0, 0], A[1, 1]]))
        flipped = M(sorted([-a[0], -a[1]]))
        ok(f"eigen values {v['id']}: common mistakes do not pass", not near(diagonal, a) and not near(flipped, a))
    for v in items(p, "vector"):
        A, a, lam = M(v["A"]), vec(v["answer"]), v["lam"]
        ok(f"eigen vector {v['id']}: correct, unique and scaled",
           A * a == lam * a and a[0] == 1 and len((A - lam * sp.eye(3)).nullspace()) == 1)
    A = M([[2, 3], [1, 4]])
    ok("eigen: worked example", A * M([1, 1]) == 5 * M([1, 1]) and A * M([3, -1]) == M([3, -1]))
    ok("eigen: quick checks", M([[2, 1], [0, 3]]) * M([1, 1]) == M([3, 3]) and M([[2, 1], [4, 2]]).det() == 0)
    turn = M([[0, -1], [1, 0]])
    ok("eigen: quarter and half turns", not any(e.is_real for e in turn.eigenvals()) and turn * turn == -sp.eye(2))
    n = pairs = 0
    for _ in range(300):
        A = rand(2, 2, 4)
        for S in (A, A + A.T):
            e = S.eigenvects()
            for lam, _, vs in e:
                w = vs[0]
                assert sp.simplify(S * S * w - lam**2 * w).is_zero_matrix
                assert sp.simplify((S + 5 * sp.eye(2)) * w - (lam + 5) * w).is_zero_matrix
                assert sp.simplify((S - lam * sp.eye(2)).det()) == 0
                n += 1
            assert (S.det() == 0) == any(sp.simplify(t[0]) == 0 for t in e)
            if len(e) == 2 and all(t[0].is_real for t in e):
                v, w = e[0][2][0], e[1][2][0]
                assert sp.simplify(M.hstack(v, w).det()) != 0
                if S == S.T:
                    assert sp.simplify(v.dot(w)) == 0
                    pairs += 1
    ok(f"eigen: points hold on {n} random eigenvectors and {pairs} symmetric pairs", pairs > 100)


def singular(A):
    return sorted((sp.sqrt(e) for e in (A.T * A).eigenvals(multiple=True)), reverse=True)


def check_svd(p):
    for v in items(p, "values"):
        A, a = M(v["A"]), vec(v["answer"])
        ok(f"svd values {v['id']}: exact answer", singular(A) == list(a))
        size = lambda w: sorted((sp.Abs(x) for x in w), reverse=True)
        wrong = {
            "eigenvalues of A": size(A.eigenvals(multiple=True)),
            "forgot the root": size(x**2 for x in a),
            "column lengths": size(A[:, j].norm() for j in range(2)),
            "row lengths": size(A[i, :].norm() for i in range(2)),
        }
        ok(f"svd values {v['id']}: common mistakes do not pass", not any(near(M(w), a) for w in wrong.values()))
    for v in items(p, "left"):
        A, x, a, s = M(v["A"]), vec(v["v"]), vec(v["answer"]), v["sigma"]
        ok(f"svd left {v['id']}: exact answer", A * x == s * a and A.T * a == s * x and x.norm() == 1 and a.norm() == 1)
        ok(f"svd left {v['id']}: forgetting to divide does not pass", not near(A * x, a))
    A, r5 = M([[4, 0], [6, 4]]), sp.sqrt(5)
    U, V = M([[1, 2], [2, -1]]) / r5, M([[2, 1], [1, -2]]) / r5
    ok("svd: worked example", sp.simplify(U * sp.diag(8, 2) * V.T - A).is_zero_matrix and sp.simplify(U.T * U) == sp.eye(2)
       and A.T * A == M([[52, 24], [24, 16]]))
    ok("svd: symmetric example", singular(sp.diag(3, -5)) == [5, 3])
    n = 0
    for _ in range(150):
        m, k = random.randint(1, 4), random.randint(1, 2)
        A, x = rand(m, k), rand(k, 1, 5)
        s = singular(A)
        assert all(sp.simplify(t) >= 0 for t in s) and sum(1 for t in s if sp.simplify(t) != 0) == A.rank()
        assert sp.N((A * x).norm() - s[0] * x.norm(), 30) < R(1, 10**12)
        S = rand(2, 2)
        S = S + S.T
        assert all(abs(sp.N(q - w, 30)) < R(1, 10**12) for q, w in
                   zip(singular(S), sorted((sp.Abs(e) for e in S.eigenvals(multiple=True)), key=lambda t: -sp.N(t))))
        n += 1
    ok(f"svd: points hold on {n} random cases", True)


def overlap(packs):
    book = ROOT / "mml-book.pdf"
    if not book.exists():
        print("skip  overlap check: book not found")
        return
    import fitz
    words = lambda t: re.findall(r"[a-z]+", t.lower())
    b = words(" ".join(page.get_text() for page in fitz.open(book)))
    grams = {tuple(b[i:i + 8]) for i in range(len(b) - 7)}

    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
    for p in packs:
        n = sum(tuple(w[i:i + 8]) in grams for t in strings(p) for w in [words(t)] for i in range(len(w) - 7))
        ok(f"{p['id']}: runs of 8 words shared with the book: {n}", n == 0)


if __name__ == "__main__":
    packs = [load(n) for n in ("projection", "eigenvectors", "svd")]
    for pack in packs:
        structure(pack)
    check_projection(packs[0])
    check_eigen(packs[1])
    check_svd(packs[2])
    overlap(packs)
    print(f"\n{len(fails)} failed")
    sys.exit(bool(fails))
