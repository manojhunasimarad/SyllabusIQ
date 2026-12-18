"""Build a LOCAL review page for hand-checking extraction on a real book. Output is git-ignored.

Usage: python make_review_sheet.py <book.pdf> <output folder> [paragraphs] [equations]
Open review.html, mark each item, then press "Show totals". Nothing is sent anywhere.
"""
import html
import random
import sys
from collections import Counter
from pathlib import Path

import pymupdf

from extraction_prototype import EQ_NO, extract


def main(pdf, out, n_par=70, n_eq=50):
    out = Path(out)
    (out / "img").mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf)
    blocks = extract(doc)
    kinds = Counter(b["kind"] for b in blocks)
    paras = [b for b in blocks if b["kind"] == "paragraph" and len(b["text"]) > 60]
    eqs = [b for b in blocks if b["kind"] == "equation"]
    print("blocks", dict(kinds))
    print("paragraphs over 60 chars", len(paras), "joined across regions", sum(len(b["regions"]) > 1 for b in paras),
          "across pages", sum(len({p for p, _ in b["regions"]}) > 1 for b in paras))
    print("paragraphs ending without . ! ? or :", sum(b["text"].rstrip()[-1] not in ".!?:)" for b in paras))
    print("equations", len(eqs), "with a printed number", sum(bool(EQ_NO.search(b["text"])) for b in eqs))
    r = random.Random(3)
    picks = [("p", b) for b in r.sample(paras, min(n_par, len(paras)))] + [("e", b) for b in r.sample(eqs, min(n_eq, len(eqs)))]
    rows = []
    for k, (kind, b) in enumerate(picks):
        imgs = ""
        for j, (pg, rect) in enumerate(b["regions"]):
            page = doc[pg]
            clip = (pymupdf.Rect(rect) + (-60, -30, 60, 30)) & page.rect
            shape = page.new_shape()
            shape.draw_rect(pymupdf.Rect(rect) + (-3, -3, 3, 3))
            shape.finish(color=(0.85, 0.1, 0.1), width=0.8)
            shape.commit()
            name = f"img/{k}_{j}.png"
            page.get_pixmap(clip=clip, dpi=110).save(out / name)
            imgs += f"<img src='{name}'>"
        text = html.escape(b["text"]) if kind == "p" else ""
        opts = "".join(f"<label><input type=radio name=i{k} value='{v}'>{v}</label> " for v in
                       (["correct", "boundary wrong", "text wrong"] if kind == "p" else ["complete", "cut off", "includes text", "not an equation"]))
        rows.append(f"<section><h3>{'Paragraph' if kind == 'p' else 'Equation'} {k + 1}, PDF page {b['regions'][0][0] + 1}</h3>{imgs}<p>{text}</p>{opts}</section>")
    (out / "review.html").write_text(
        "<!doctype html><meta charset=utf-8><title>Extraction review (local)</title><style>body{font:15px sans-serif;max-width:900px;margin:2em auto}"
        "img{max-width:100%;border:1px solid #ccc;display:block;margin:6px 0}section{border-bottom:1px solid #ccc;padding:1em 0}</style>"
        "<h1>Extraction review</h1><p>The red box is what was detected. Mark each item, then use the button at the end.</p>" + "".join(rows) +
        "<button onclick=\"let c={};document.querySelectorAll('input:checked').forEach(i=>c[i.value]=(c[i.value]||0)+1);document.getElementById('o').textContent=JSON.stringify(c,null,1)\">Show totals</button><pre id=o></pre>",
        encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(a) for a in sys.argv[3:5]))
