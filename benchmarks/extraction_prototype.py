"""Throwaway M0 prototype: turn PDF lines into paragraphs, equations and tables with regions.

This exists to measure whether a rule-based strategy is good enough. It is not product code.
"""
import re
import statistics as st
from collections import Counter

import pymupdf

MATH_FONT = re.compile(r"(CMMI|CMSY|CMEX|CMMIB|CMBSY|MSAM|MSBM|EUFM|rsfs|dsrom|Math|Symbol)", re.IGNORECASE)
EQ_NO = re.compile(r"\(\d+(\.\d+)*[a-z]?\)\s*$")
END = re.compile(r"[.!?:][\"”’)\]]*\s*$")


def rows_of(page):
    """Merge PyMuPDF line fragments that share a baseline into visual rows, per column."""
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            sp = [s for s in ln["spans"] if s["text"].strip(" \u00a0")]  # keep control characters: tall brackets use them
            if not sp or abs(ln["dir"][1]) > 0.1:
                continue
            chars = sum(len(s["text"].strip(" \u00a0")) for s in sp)
            lines.append({
                "bb": [min(s["bbox"][0] for s in sp), min(s["bbox"][1] for s in sp), max(s["bbox"][2] for s in sp), max(s["bbox"][3] for s in sp)],
                "base": max(sp, key=lambda s: s["size"] * len(s["text"]))["origin"][1],
                "text": "".join(s["text"] for s in ln["spans"]), "chars": chars,
                "math": sum(len(s["text"].strip(" \u00a0")) for s in sp if MATH_FONT.search(s["font"])),
                "size": max(sp, key=lambda s: len(s["text"]))["size"],
                "bold": any(re.search(r"(Bold|CMBX|CMSSBX|-Bd)", s["font"]) for s in sp), "page": page.number})
    return lines


def columns(lines, width):
    wide = [x for x in lines if x["chars"] > 25]
    if len(wide) < 6:
        return [(0, width)]
    mid = width / 2
    crossing = sum(x["bb"][0] < mid - 12 and x["bb"][2] > mid + 12 for x in wide)
    return [(0, mid), (mid, width)] if crossing < 0.15 * len(wide) else [(0, width)]


def merge_rows(lines):
    lines.sort(key=lambda x: (x["base"], x["bb"][0]))
    rows = []
    for x in lines:
        r = rows[-1] if rows else None
        if r and abs(x["base"] - r["base"]) < 2.5:
            parts = r["parts"] + [x]
        else:
            rows.append({**x, "parts": [x]})
            continue
        parts.sort(key=lambda p: p["bb"][0])
        big = max(parts, key=lambda p: p["chars"])
        rows[-1] = {"parts": parts, "base": big["base"], "size": big["size"], "bold": big["bold"], "page": x["page"],
                    "text": " ".join(p["text"].strip() for p in parts), "chars": sum(p["chars"] for p in parts),
                    "math": sum(p["math"] for p in parts),
                    "bb": [min(p["bb"][0] for p in parts), min(p["bb"][1] for p in parts),
                           max(p["bb"][2] for p in parts), max(p["bb"][3] for p in parts)]}
    return rows


def furniture_candidates(lines, height):
    """Outermost row at the top and bottom of a page, if it is set apart from the text."""
    rows = merge_rows(list(lines))
    out = []
    if len(rows) < 4:
        return out
    gaps = [b["base"] - a["base"] for a, b in zip(rows, rows[1:]) if b["base"] - a["base"] > 5]
    lead = st.median(gaps) if gaps else 12
    for r, n, top in ((rows[0], rows[1], True), (rows[-1], rows[-2], False)):
        zone = r["bb"][3] < 0.2 * height if top else r["bb"][1] > 0.8 * height
        if zone and abs(r["base"] - n["base"]) > 1.4 * lead:
            out.append((r["base"], top, bool(re.fullmatch(r"\s*[\divxl]+\s*", r["text"]))))
    return out


def aligned_tables(lines, lo, hi):
    """Three or more consecutive rows whose cells are split by wide gaps at matching positions."""
    rows = merge_rows([x for x in lines if lo <= (x["bb"][0] + x["bb"][2]) / 2 < hi])
    out, run = [], []
    for r in rows + [None]:
        ps = r["parts"] if r else []
        split = len(ps) >= 2 and all(b["bb"][0] - a["bb"][2] > 8 for a, b in zip(ps, ps[1:])) and r["math"] < 0.2 * r["chars"]
        if split and (not run or (len(ps) == len(run[-1]["parts"]) and r["base"] - run[-1]["base"] < 30)):
            run.append(r)
            continue
        if len(run) >= 3:
            out.append([min(q["bb"][0] for q in run), run[0]["bb"][1], max(q["bb"][2] for q in run), run[-1]["bb"][3]])
        run = [r] if split else []
    return out


def extract(doc, pages=None):
    pages = list(pages if pages is not None else range(doc.page_count))
    raw = {i: rows_of(doc[i]) for i in pages}
    body = Counter(round(x["size"], 1) for ls in raw.values() for x in ls for _ in range(x["chars"])).most_common(1)[0][0]
    outer = {i: furniture_candidates(raw[i], doc[i].rect.height) for i in pages}
    seen = Counter((round(base / 3), top) for c in outer.values() for base, top, _ in c)
    drop = {i: {base for base, top, digits in c if digits or seen[(round(base / 3), top)] >= 3} for i, c in outer.items()}
    out, prev = [], None
    for i in pages:
        page = doc[i]
        kept = [x for x in raw[i] if not any(abs(x["base"] - base) < 2.5 for base in drop[i])]
        tables = [t for c in columns(kept, page.rect.width) for t in aligned_tables(kept, *c)]
        for t in tables:
            out.append({"kind": "table", "regions": [(i, list(t))], "text": "", "rows": 0})
        lines = []
        for x in raw[i]:
            if any(abs(x["base"] - base) < 2.5 for base in drop[i]):
                continue
            cx, cy = (x["bb"][0] + x["bb"][2]) / 2, (x["bb"][1] + x["bb"][3]) / 2
            if any(t[0] <= cx <= t[2] and t[1] <= cy <= t[3] for t in tables):
                continue
            lines.append(x)
        for lo, hi in columns(lines, page.rect.width):
            rows = merge_rows([x for x in lines if lo <= (x["bb"][0] + x["bb"][2]) / 2 < hi])
            text_rows = [r for r in rows if r["chars"] > 25 and r["math"] < 0.3 * r["chars"]]
            if not text_rows:
                text_rows = rows
            if not rows:
                continue
            left = Counter(round(r["bb"][0]) for r in text_rows).most_common(1)[0][0]
            right = max(r["bb"][2] for r in text_rows)
            gaps = [b["base"] - a["base"] for a, b in zip(text_rows, text_rows[1:]) if 5 < b["base"] - a["base"] < 25]
            lead = st.median(gaps) if gaps else body * 1.2
            for r in rows:
                r["off"] = r["bb"][0] - left
                ragged = r["bb"][0] > left + 18
                words3 = len(re.findall(r"[A-Za-z]{3,}", r["text"]))
                r["display"] = (ragged and (r["math"] >= 0.25 * r["chars"] or EQ_NO.search(r["text"])) and words3 < 6) or (
                    r["math"] > 0.5 * r["chars"] and words3 < 2) or (words3 == 0 and ragged)
            for r in rows:
                new_col = prev is None or prev["col"] != (i, lo)
                gap = 0 if new_col else r["base"] - prev["base"]
                r["col"] = (i, lo)
                if r["size"] < body - 0.8 and not r["display"] and r["math"] < r["chars"] * 0.3:
                    kind = "note"
                elif r["size"] > body + 1 or (r["bold"] and r["chars"] < 90 and r["math"] == 0):
                    kind = "heading"
                elif r["display"]:
                    kind = "equation"
                else:
                    kind = "paragraph"
                last = next((b for b in reversed(out) if b["kind"] not in ("note", "table")), None)
                if kind == "equation":
                    if last and last["kind"] == "equation" and last["col"] == r["col"] and r["bb"][1] - last["regions"][-1][1][3] < 0.6 * lead:
                        grow(last, i, r)
                        last["rows"] += 1
                    else:
                        out.append({"kind": kind, "regions": [(i, list(r["bb"]))], "text": r["text"], "rows": 1, "col": r["col"]})
                elif kind == "paragraph":
                    indented = 5 < r["off"] <= 30
                    cont = False
                    if last and last["kind"] == "paragraph":
                        ended = bool(END.search(last["text"]))
                        if new_col or last["col"] != r["col"]:
                            cont = not indented and (not ended or last["full"])
                        else:
                            cont = not indented and gap < 1.3 * lead and not (ended and last["short"])
                    elif last and last["kind"] == "equation":
                        # text after a display equation continues the paragraph unless it is indented or starts a sentence
                        cont = not indented and bool(re.match(r"\s*[a-z(,]", r["text"]))
                        if cont:
                            p = next((b for b in reversed(out) if b["kind"] == "paragraph"), None)
                            if p:
                                last = p
                            else:
                                cont = False
                    if cont:
                        j = last["text"]
                        hy = re.search(r"[a-z]-\s*$", j) and re.match(r"\s*[a-z]", r["text"])
                        last["text"] = (re.sub(r"-\s*$", "", j) if hy else j + " ") + r["text"].strip()
                        if last["col"] == r["col"] and last["regions"][-1][0] == i and last["regions"][-1][1][3] > r["bb"][1] - lead:
                            grow(last, i, r)
                        else:
                            last["regions"].append((i, list(r["bb"])))
                    else:
                        last = {"kind": kind, "regions": [(i, list(r["bb"]))], "text": r["text"].strip(), "rows": 1}
                        out.append(last)
                    last["col"] = r["col"]
                    last["short"] = r["bb"][2] < right - 0.12 * (right - left)
                    last["full"] = r["bb"][2] > right - 3 and not END.search(r["text"])
                else:
                    if last and last["kind"] == kind == "heading" and last["col"] == r["col"] and gap < 2 * r["size"]:
                        last["text"] += " " + r["text"]
                        grow(last, i, r)
                    else:
                        out.append({"kind": kind, "regions": [(i, list(r["bb"]))], "text": r["text"], "rows": 1, "col": r["col"]})
                prev = r
    return out


def grow(b, page, r):
    q = b["regions"][-1][1]
    b["regions"][-1] = (page, [min(q[0], r["bb"][0]), min(q[1], r["bb"][1]), max(q[2], r["bb"][2]), max(q[3], r["bb"][3])])


if __name__ == "__main__":
    import sys
    print(Counter(b["kind"] for b in extract(pymupdf.open(sys.argv[1]))))
