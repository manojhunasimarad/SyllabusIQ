"""Score raw PyMuPDF blocks and the prototype against the synthetic ground truth."""
import difflib
import json
import re
import time
from pathlib import Path

import pymupdf

from extraction_prototype import extract

HERE = Path(__file__).parent


def words(t):
    for a, b in (("\ufb01", "fi"), ("\ufb02", "fl"), ("\ufb00", "ff"), ("\ufb03", "ffi"), ("\ufb04", "ffl")):
        t = t.replace(a, b)
    return re.findall(r"[a-z]{3,}", re.sub(r"(?<=[a-z])-\s+(?=[a-z])", "", t).lower())


def raw_blocks(doc):
    out = []
    for p in doc:
        for b in p.get_text("blocks"):
            if b[6] == 0:
                out.append({"kind": "paragraph", "text": b[4].replace("\n", " "), "regions": [(p.number, list(b[:4]))]})
    return out


def inside(reg, x, y, page, pad=4):
    return any(pg == page and r[0] - pad <= x <= r[2] + pad and r[1] - pad <= y <= r[3] + pad for pg, r in reg)


def score(doc, truth, blocks):
    pos, H = truth["pos"], doc[0].rect.height
    paras = [b for b in blocks if b["kind"] == "paragraph"]
    bw = [words(b["text"]) for b in paras]
    used, order, n = set(), [], dict(exact=0, start=0, end=0, cross=0, cross_ok=0, eq=0, eq_ok=0, eq_clean=0)
    for t in truth["paragraphs"]:
        best, bi = 0, None
        for k, w in enumerate(bw):
            if k in used or not w or not set(w) & set(t["words"]):
                continue
            s = difflib.SequenceMatcher(None, w, t["words"], autojunk=False).ratio()
            if s > best:
                best, bi = s, k
        s, e = pos[t["id"] + "s"], pos[t["id"] + "e"]
        crosses = s[0] != e[0] or e[2] > s[2] + 5
        n["cross"] += crosses
        if best >= 0.97:
            used.add(bi)
            n["exact"] += 1
            n["cross_ok"] += crosses
            order.append(bi)
            reg = paras[bi]["regions"]
            n["start"] += inside(reg, s[1], H - s[2], s[0] - 1)
            n["end"] += inside(reg, e[1], H - e[2], e[0] - 1)
        if t["equation"]:
            n["eq"] += 1
            a, z = pos["q" + t["id"][1:] + "s"], pos["q" + t["id"][1:] + "e"]
            hit = [b for b in blocks if b["kind"] == "equation" and inside(b["regions"], a[1], H - a[2], a[0] - 1)]
            whole = [b for b in hit if inside(b["regions"], z[1], H - z[2], z[0] - 1)]
            n["eq_ok"] += bool(whole)
            n["eq_clean"] += bool(whole) and len(words(whole[0]["text"])) <= 2
    tabs = sorted(k[:-1] for k in pos if k[0] == "t" and k[-1] == "s")
    n["tables"], n["tables_ok"] = len(tabs), 0
    for k in tabs:
        a = pos[k + "s"]
        n["tables_ok"] += any(b["kind"] == "table" and b["regions"][0][0] == a[0] - 1
                              and b["regions"][0][1][1] - 45 < H - a[2] < b["regions"][0][1][3] + 45 for b in blocks)
    n["paragraphs"] = len(truth["paragraphs"])
    n["extra"] = len(paras) - len(used)
    n["order_ok"], n["order_pairs"] = sum(b > a for a, b in zip(order, order[1:])), max(0, len(order) - 1)
    return n


if __name__ == "__main__":
    res = {}
    for f in sorted((HERE / "synthetic").glob("*_*_*.truth.json")):
        name = f.name.split(".")[0]
        truth, doc = json.loads(f.read_text()), pymupdf.open(f.with_name(name + ".pdf"))
        for label, fn in (("raw", raw_blocks), ("prototype", extract)):
            t = time.perf_counter()
            b = fn(doc)
            res[f"{name}/{label}"] = {**score(doc, truth, b), "ms_per_page": round((time.perf_counter() - t) * 1000 / doc.page_count, 1)}
            print(name, label, res[f"{name}/{label}"])
    (HERE / "results" / "extraction_synthetic.json").write_text(json.dumps(res, indent=1))
