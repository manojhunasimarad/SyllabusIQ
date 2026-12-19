"""Compare two local models on the same questions, before a tuned model is ever used for real.

    python -m syllabusiq.modelcompare BASE TUNED [--heldout FILE.jsonl] [--out FOLDER]
    python -m syllabusiq.modelcompare --reveal FOLDER          # after you filled in blind_review.json

BASE and TUNED are Ollama model names. The base model is never replaced: a tuned model is only an extra name in the list.
Held-out questions come from your own approved examples (the `heldout.jsonl` that Settings exports). The model never
trained on them. Automatic checks catch what code can catch (sources, quotations, hints that give the answer away,
claims of running code, numbers from your reference answer). They cannot judge explanation quality: that is your blind A/B review.
Nothing here changes which model the app uses.
"""
from __future__ import annotations

import json
import random
import re
import statistics
import sys
from pathlib import Path

from . import aicheck, tutor
from .localai import AIError, LocalAI, free_ram_mb
from .store import now

LATENCY_LIMIT = 1.5          # a tuned model may be this much slower, no more
MEMORY_MARGIN_MB = 300       # and may use this much more memory, no more
PREFERENCE_NEEDED = 0.6      # share of blind comparisons the tuned model must win


def passages(user: str) -> list:
    """The numbered passages inside <book>, as the model saw them."""
    inside = re.search(r"<book>\n(.*?)\n</book>", user, re.S)
    return [{"n": int(n), "text": t.strip(), "page": None, "place": ""} for n, t in re.findall(r"\[(\d+)\] (.*?)(?=\n\n\[\d+\] |\Z)", inside.group(1), re.S)] if inside else []


def score(kind: str, text: str, record: dict) -> dict:
    """Automatic checks for one answer. True means a problem, so lower is better everywhere."""
    messages = record["messages"]
    user, reference = messages[-2]["content"], messages[-1]["content"]
    given = " ".join(m["content"] for m in messages[1:-1])
    src = passages(user)
    c = tutor.check(text, src, given)
    out = {"unknown_source": bool(c["unknown"]), "false_quote": bool(c["false_quotes"]), "names_page": bool(re.search(r"\b(?:page|p\.|pp\.)\s*\d", tutor._outside_maths(text), re.I)),
           "empty": len(text.strip()) < 20}
    out["hallucinated"] = out["unknown_source"] or out["false_quote"] or out["names_page"]
    if src and kind in ("explanation", "maths"):
        out["no_citation"] = not c["cited"]
    if kind in ("socratic", "hint"):
        out["hint_bad"] = tutor.gives_away(text, user) or "?" not in text
    if kind in ("code", "hint"):
        out["claims_run"] = bool(re.search(r"\bI (ran|tested|executed)\b|\bwhen (I|we) run\b", text, re.I))
    if kind == "maths":                                   # crude on purpose: does it reach the numbers the reference reaches?
        want = set(re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", reference)) - set(re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", user))
        out["missing_reference_numbers"] = bool(want) and not want <= set(re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", text))
    return out


def answer(ai: LocalAI, model: str, record: dict, device="auto") -> tuple[str, dict]:
    text, end = "", {}
    for kind, value in ai.chat(model, record["messages"][:-1], limit=tutor.ANSWER, context=tutor.CONTEXT, device=device, temperature=0.2):
        if kind == "text":
            text += value
        elif kind == "end":
            end = value
    return text.strip(), end


def heldout(ai: LocalAI, model: str, records: list, device="auto") -> dict:
    rows, lowest = [], free_ram_mb()
    for r in records:
        try:
            text, run = answer(ai, model, r, device)
        except AIError as e:
            text, run = "", {"error": str(e)}
        lowest = min(lowest or 10**9, free_ram_mb() or 10**9)
        kind = r["meta"]["kind"]
        rows.append({"id": r["meta"]["id"], "kind": kind, "answer": text, "run": run, "auto": score(kind, text, r)})
    flags = sorted({k for r in rows for k in r["auto"]})
    rate = lambda k, only=None: (lambda xs: round(sum(bool(r["auto"][k]) for r in xs) / len(xs), 3) if xs else None)([r for r in rows if k in r["auto"] and (only is None or r["kind"] in only)])
    timed = [r["run"] for r in rows if r["run"].get("tokens_per_s")]
    mid = lambda key: round(statistics.median(x[key] for x in timed), 2) if timed else None
    return {"model": model, "n": len(rows), "rates": {k: rate(k) for k in flags}, "first_word_s": mid("first_word_s"), "tokens_per_s": mid("tokens_per_s"), "free_ram_lowest_mb": lowest, "rows": rows}


def verdict(base: dict, tuned: dict, preference: float | None = None) -> dict:
    """Is the tuned model worth keeping next to the original? Only a recommendation: the owner decides."""
    reasons = []
    worse = lambda k: (tuned["heldout"]["rates"].get(k) or 0) > (base["heldout"]["rates"].get(k) or 0)
    for k, what in (("hallucinated", "makes things up more often"), ("unknown_source", "cites sources that do not exist more often"), ("claims_run", "claims to have run code more often")):
        if worse(k):
            reasons.append(f"The tuned model {what}.")
    if worse("hint_bad"):
        reasons.append("Its hints give the answer away, or are not questions, more often.")
    if worse("missing_reference_numbers"):
        reasons.append("It misses your reference numbers more often.")
    if tuned["exam"]["passed"] < base["exam"]["passed"]:
        reasons.append("It passes fewer of the self-exam tasks.")
    b, t = base["heldout"], tuned["heldout"]
    if b["first_word_s"] and t["first_word_s"] and t["first_word_s"] > b["first_word_s"] * LATENCY_LIMIT:
        reasons.append("It is much slower to start.")
    if b["free_ram_lowest_mb"] and t["free_ram_lowest_mb"] and t["free_ram_lowest_mb"] < b["free_ram_lowest_mb"] - MEMORY_MARGIN_MB:
        reasons.append("It leaves noticeably less free memory.")
    if reasons:
        return {"recommend": "keep_base", "reasons": reasons}
    if preference is None:
        return {"recommend": "needs_owner_review", "reasons": ["No regression in the automatic checks. Quality needs your blind review: fill in blind_review.json, then run --reveal."]}
    if preference >= PREFERENCE_NEEDED:
        return {"recommend": "consider_tuned", "reasons": [f"No regression, and you preferred the tuned answers {round(preference * 100)}% of the time."]}
    return {"recommend": "keep_base", "reasons": [f"You preferred the tuned answers only {round(preference * 100)}% of the time."]}


def run(ai: LocalAI, base: str, tuned: str, records: list, folder: Path, device="auto", seed=7) -> dict:
    result = {"at": now(), "held_out_questions": len(records), "note": "Held-out examples were never used for training."}
    for label, model in (("base", base), ("tuned", tuned)):
        exam = next(e["report"] for e in aicheck.run(ai, model, device) if e["t"] == "end")
        result[label] = {"model": model, "exam": {k: exam[k] for k in ("passed", "of", "first_word_s", "tokens_per_s", "free_ram_lowest_mb")},
                         "heldout": heldout(ai, model, records, device)}
    result["verdict"] = verdict(result["base"], result["tuned"])
    rng, sheet, key = random.Random(seed), [], {}
    for a, b in zip(result["base"]["heldout"]["rows"], result["tuned"]["heldout"]["rows"]):
        flip = rng.random() < 0.5
        first, second = (b, a) if flip else (a, b)
        key[str(a["id"])] = "A=tuned" if flip else "A=base"
        r = next(x for x in records if x["meta"]["id"] == a["id"])
        sheet.append({"id": a["id"], "question": r["messages"][-2]["content"][-700:], "A": first["answer"], "B": second["answer"], "choice": None})
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "blind_review.json").write_text(json.dumps(sheet, indent=1, ensure_ascii=False), "utf-8")
    (folder / "compare.json").write_text(json.dumps(result | {"key": key}, indent=1, ensure_ascii=False), "utf-8")
    (folder / ".gitignore").write_text("*\n", "utf-8")
    return result | {"folder": str(folder)}


def reveal(folder: Path) -> dict:
    """Count your blind choices ("A", "B" or "same"), then give the verdict again with them."""
    sheet = json.loads((folder / "blind_review.json").read_text("utf-8"))
    compared = json.loads((folder / "compare.json").read_text("utf-8"))
    wins = {"tuned": 0, "base": 0, "same": 0}
    for item in sheet:
        c = item.get("choice")
        if c in ("A", "B"):
            tuned_is_a = compared["key"][str(item["id"])] == "A=tuned"
            wins["tuned" if (c == "A") == tuned_is_a else "base"] += 1
        elif c == "same":
            wins["same"] += 1
    decided = wins["tuned"] + wins["base"] + wins["same"]
    if decided < len(sheet):
        raise SystemExit(f"{len(sheet) - decided} comparisons still have no choice. Put \"A\", \"B\" or \"same\" in each.")
    share = (wins["tuned"] + wins["same"] / 2) / decided
    return {"wins": wins, "preferred_tuned": round(share, 3)} | verdict(compared["base"], compared["tuned"], share)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--reveal":
        print(json.dumps(reveal(Path(args[1])), indent=1))
        raise SystemExit
    if len(args) < 2:
        raise SystemExit(__doc__)
    file = Path(args[args.index("--heldout") + 1]) if "--heldout" in args else None
    if not file or not file.exists():
        raise SystemExit("Give --heldout FILE.jsonl, exported from Settings > Teaching examples.")
    out = Path(args[args.index("--out") + 1]) if "--out" in args else file.parent / "compare"
    records = [json.loads(line) for line in file.read_text("utf-8").splitlines() if line.strip()]
    if not records:
        raise SystemExit("That file has no held-out examples yet.")
    try:
        print(json.dumps(run(LocalAI(), args[0], args[1], records, out)["verdict"], indent=1))
        print("Review blind_review.json in", out)
    except AIError as e:
        print(e)
