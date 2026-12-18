"""Compare local embedding models on 50 fixed questions over a book that stays on this machine.

A hit means a retrieved paragraph lies in the expected book section. Section answers were chosen
from the book's structure, not from paragraph text, so this measures section-level retrieval.
Only counts are printed. Usage: python bench_embeddings.py <book.pdf> <model> [<model> ...]
"""
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np
import pymupdf

from bench_llm import Sampler, call, free_ram, get, unload, vram_now
from extraction_prototype import extract

HERE = Path(__file__).parent
FORMAT = {
    "embeddinggemma": ("title: {t} | text: {x}", "task: search result | query: {q}"),
    "nomic": ("search_document: {t}. {x}", "search_query: {q}"),
    "qwen3": ("{t}. {x}", "Instruct: Given a student's question, retrieve textbook passages that answer it\nQuery: {q}"),
}
STOP = set(["a", "an", "the", "of", "to", "is", "in", "on", "for", "and", "or", "do", "does", "did", "i", "how", "what", "which", "when", "why", "can", "are", "be", "by", "with", "that", "so", "it", "its", "as", "from", "my", "me", "two", "between", "not", "only", "get", "find", "using", "use", "used", "than", "they"])


def corpus(pdf):
    doc = pymupdf.open(pdf)
    marks = []
    for lvl, title, page, d in doc.get_toc(simple=False):
        marks.append((page - 1, d["to"].y if d.get("to") else 0, title))
    marks.sort(key=lambda m: m[:2])
    out = []
    for b in extract(doc):
        if b["kind"] != "paragraph" or len(b["text"]) < 60:
            continue
        pg, r = b["regions"][0]
        title = next((t for p, y, t in reversed(marks) if (p, y) <= (pg, r[1] + 12)), "")
        out.append((title, b["text"]))
    return out


def embed(model, texts, device):
    opt = {"num_gpu": 0} if device == "cpu" else {}
    return json.load(call("/api/embed", {"model": model, "input": texts, "options": opt, "truncate": True, "keep_alive": "5m"}))["embeddings"]


def metrics(ranks):
    r = np.array([x if x else 10**6 for x in ranks])
    return {"hit@1": int((r <= 1).sum()), "hit@5": int((r <= 5).sum()), "hit@10": int((r <= 10).sum()), "mrr@10": round(float(np.where(r <= 10, 1 / r, 0).mean()), 3)}


def rank(order, secs, gold):
    return next((k + 1 for k, i in enumerate(order[:10]) if secs[i] in gold), None)


if __name__ == "__main__":
    chunks = corpus(sys.argv[1])
    secs = [m.group(0) if (m := re.match(r"\d+\.\d+", t)) else "" for t, _ in chunks]
    qs = [(q, {g} if isinstance(g, str) else set(g)) for q, g in json.loads((HERE / "questions_mml.json").read_text())]
    missing = [g for _, gs in qs for g in gs if g not in secs]
    print("paragraphs", len(chunks), "in numbered sections", sum(map(bool, secs)), "questions", len(qs), "gold sections missing", missing)
    db = sqlite3.connect(":memory:")
    db.execute("create virtual table f using fts5(t, x, tokenize='porter unicode61')")
    db.executemany("insert into f(rowid,t,x) values(?,?,?)", [(i, t, x) for i, (t, x) in enumerate(chunks)])
    kw = []
    for q, _ in qs:
        terms = [w for w in re.findall(r"[a-z]+", q.lower()) if w not in STOP]
        kw.append([r[0] for r in db.execute("select rowid from f where f match ? order by bm25(f, 2.0, 1.0) limit 50", (" OR ".join(terms),))])
    res = {"paragraphs": len(chunks), "keyword only (FTS5)": metrics([rank(o, secs, g) for o, (_, g) in zip(kw, qs)])}
    print("keyword", res["keyword only (FTS5)"])
    for model in sys.argv[2:]:
        dfmt, qfmt = next(v for k, v in FORMAT.items() if model.startswith(k))
        docs = [dfmt.format(t=t or "none", x=x) for t, x in chunks]
        info = {}
        for device, part in (("gpu", docs), ("cpu", docs[:200])):
            unload()
            v0, r0 = vram_now(), free_ram()
            embed(model, ["warm up"], device)
            with Sampler() as s:
                t, vecs = time.perf_counter(), []
                for i in range(0, len(part), 32):
                    vecs += embed(model, part[i:i + 32], device)
                sec = time.perf_counter() - t
                time.sleep(1)
                info[device] = {"paragraphs_per_s": round(len(part) / sec, 1), "vram_before_mb": v0, "free_ram_before_mb": round(r0), **s.peak()}
            ps = get("/api/ps")["models"][0]
            info[device]["gpu_share"] = round(ps["size_vram"] / ps["size"], 2)
            info[device]["loaded_mb"] = round(ps["size"] / 1e6)
            if device == "gpu":
                D = np.array(vecs, dtype="f4")
                D /= np.linalg.norm(D, axis=1, keepdims=True)
        lat, Q = [], []
        for q, _ in qs:
            t = time.perf_counter()
            Q.append(embed(model, [qfmt.format(q=q)], "cpu")[0])
            lat.append((time.perf_counter() - t) * 1000)
        Q = np.array(Q, dtype="f4")
        Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        dense = [list(np.argsort(-(D @ v))[:50]) for v in Q]
        hyb = []
        for a, b in zip(dense, kw):
            sc = {}
            for lst in (a, b):
                for k, i in enumerate(lst):
                    sc[int(i)] = sc.get(int(i), 0) + 1 / (60 + k + 1)
            hyb.append(sorted(sc, key=sc.get, reverse=True))
        dr = [rank(o, secs, g) for o, (_, g) in zip(dense, qs)]
        hr = [rank(o, secs, g) for o, (_, g) in zip(hyb, qs)]
        info.update(dims=int(D.shape[1]), query_ms_cpu_median=round(float(np.median(lat)), 1), dense=metrics(dr), hybrid=metrics(hr),
                    dense_misses_at_5=[i for i, r in enumerate(dr) if not r or r > 5], hybrid_misses_at_5=[i for i, r in enumerate(hr) if not r or r > 5])
        res[model] = info
        print(model, json.dumps(info))
    (HERE / "results" / "embeddings.json").write_text(json.dumps(res, indent=1))
