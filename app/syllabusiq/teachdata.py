"""Teaching data: turning good tutoring moments into a private, curated dataset, only with the owner's say-so.

Three layers, kept apart on purpose:
  raw conversations  -> the record in `messages`. Never used for training as it is.
  candidates         -> answers the owner nominated. Untrusted.
  examples           -> answers the owner read and approved. Only these can be exported.

No code path turns an AI answer into an example by itself. Approval needs the owner to say they read it and that it is
correct, and the automatic checks (sources, quotations, hints that give the answer away) must still pass. The dataset is
for teaching behaviour: how to explain, hint, ask and cite. Book knowledge stays in retrieval.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import tutor
from .library import Refused
from .store import Store, now

KINDS = ("explanation", "maths", "socratic", "hint", "code", "correction")
HELDOUT_PERCENT = 20
NOTICE = ("Private study material. These files contain passages from books you own and your own conversations. "
          "They stay on this computer. Do not upload, share or redistribute them.")


def prompt_version() -> str:
    """Changes whenever the tutor's instructions change, so examples can be told apart by the prompt they were made under."""
    return hashlib.sha256(tutor.RULES.encode()).hexdigest()[:10]


def _digest(text) -> str:
    return hashlib.sha256(re.sub(r"\s+", " ", text).strip().encode()).hexdigest()


class TeachingData:
    def __init__(self, store: Store):
        self.s = store

    # ------------------------------------------------------------ switch
    def capturing(self) -> bool:
        return self.s.setting("teaching_capture", "off") == "on"

    def set_capture(self, on: bool):
        self.s.set("teaching_capture", "on" if on else "off")

    # ------------------------------------------------------------ nominate
    def nominate(self, message_id: int, kind: str | None = None) -> int:
        """The owner offers one answer as a possible example. It becomes a candidate, nothing more."""
        if not self.capturing():
            raise Refused("Keeping teaching examples is switched off. Turn it on in Settings first.")
        with self.s.lock:
            m = self.s.one("SELECT * FROM messages WHERE id = ?", message_id)
            if not m or m["role"] != "ai":
                raise Refused("Only an AI answer can be kept as an example.")
            if self.s.one("SELECT 1 AS x FROM teaching_candidates WHERE message_id = ?", message_id):
                raise Refused("You have already offered this answer.")
            about = json.loads(m["about"])
            if about.get("picture") or "user" not in about or "system" not in about:
                raise Refused("This answer was made before examples could be kept, or it used a picture. Ask again and keep the new answer.")
            if about.get("stopped"):
                raise Refused("You stopped this answer part-way. Only complete answers can be kept.")
            asked = self.s.one("SELECT * FROM messages WHERE conversation_id = ? AND role = 'you' AND id < ? ORDER BY id DESC LIMIT 1", m["conversation_id"], message_id)
            past = [x | {"about": json.loads(x["about"])} for x in self.s.all("SELECT * FROM messages WHERE conversation_id = ? AND id < ? ORDER BY id", m["conversation_id"], message_id)]
            history = tutor.Tutor._history(past[:-1] if past and past[-1]["role"] == "you" else past, 2400)
            kind = kind or self._kind(m, asked, about)
            if kind not in KINDS:
                raise Refused("Choose what kind of example this is.")
            sources = []
            for x in about.get("sources") or []:
                h = _digest(x["text"])
                self.s.run("INSERT OR IGNORE INTO snippets (hash, file_id, page, text) VALUES (?,?,?,?)", h, x["file_id"], x["page"], x["text"])
                sources.append({k: x[k] for k in ("n", "file_id", "page", "book", "place")} | {"hash": h})
            rating = (self.s.one("SELECT rating FROM answer_ratings WHERE message_id = ?", message_id) or {}).get("rating")
            frame = {"system": about["system"], "user": about["user"], "history": history, "sources": sources, "ask": about.get("ask"), "language": (about.get("language"))}
            signals = {"rating": rating, "checks": about.get("checks") or {}}
            with self.s.write() as s:
                return s.run("INSERT INTO teaching_candidates (message_id, kind, frame, answer, model, signals, at) VALUES (?,?,?,?,?,?,?)",
                             message_id, kind, json.dumps(frame, ensure_ascii=False), m["text"], (about.get("run") or {}).get("model", ""), json.dumps(signals), now()).lastrowid

    @staticmethod
    def _kind(m, asked, about) -> str:
        if about.get("kind") == "code":
            return "hint" if about.get("ask") == "hint" else "code"
        if about.get("ask") == "check" or (asked and asked["mode"] == "guide"):
            return "socratic"
        return "maths" if asked and asked["mode"] == "maths" else "explanation"

    # ------------------------------------------------------------ look at candidates
    def candidates(self) -> list:
        out = []
        for r in self.s.all("SELECT * FROM teaching_candidates WHERE status = 'candidate' ORDER BY id DESC"):
            frame, signals = json.loads(r["frame"]), json.loads(r["signals"])
            out.append({"id": r["id"], "kind": r["kind"], "answer": r["answer"], "model": r["model"], "at": r["at"], "signals": signals,
                        "question": self._question(frame), "sources": self._sources(frame), "problems": self.problems(r["kind"], r["answer"], frame, signals, edited=False)})
        return out

    def _question(self, frame) -> str:
        tail = frame["user"].split("The student asks:")[-1].split("The student answers:")[-1].strip() if "The student" in frame["user"] else frame["user"]
        return tail[:600]

    def _sources(self, frame) -> list:
        out = []
        for x in frame["sources"]:
            sn = self.s.one("SELECT text FROM snippets WHERE hash = ?", x["hash"])
            out.append(x | {"text": sn["text"] if sn else None})
        return out

    # ------------------------------------------------------------ the rules for approval
    def problems(self, kind, answer, frame, signals, edited) -> list:
        """Why this answer must not become an example yet. Empty means the automatic checks pass: not that it is correct."""
        why = []
        text = answer.strip()
        if len(text) < 20 or len(text) > 3500:
            why.append("It is too short or too long to teach from.")
        if text == tutor.STOCK_HINT:
            why.append("This is the stock hint shown when the model failed. It is not a teaching example.")
        sources = []
        for x in frame["sources"]:
            sn = self.s.one("SELECT text FROM snippets WHERE hash = ?", x["hash"])
            if sn is None:
                why.append("A book page this answer used is no longer in your library, so the example would have no context.")
                break
            sources.append(x | {"text": sn["text"]})
        c = tutor.check(text, sources, " ".join(m["content"] for m in frame.get("history", [])) + " " + frame["user"]) if frame["sources"] or kind != "code" else {"unknown": [], "false_quotes": [], "unknown_pages": []}
        if c["unknown"]:
            why.append(f"It cites source {c['unknown']}, which does not exist.")
        if c["false_quotes"]:
            why.append("It puts words in quotation marks that are not on the pages it was given.")
        if c["unknown_pages"]:
            why.append("It names a page it was not shown.")
        if kind in ("socratic", "hint") and (tutor.gives_away(text, frame["user"]) or "?" not in text):
            why.append("A hint or guiding question must end in a question and must not state the result.")
        if kind in ("code", "hint") and re.search(r"\bI (ran|tested|executed)\b|\bwhen (I|we) run\b", text, re.I):
            why.append("It says the code was run. The tutor cannot run code.")
        if not edited and signals.get("rating") == "wrong":
            why.append("You marked this answer as wrong. Correct it yourself first.")
        return why

    # ------------------------------------------------------------ decide
    def decide(self, candidate_id: int, verdict: str, answer: str | None = None, note: str = "", read_and_correct: bool = False) -> int | None:
        with self.s.lock:
            r = self.s.one("SELECT * FROM teaching_candidates WHERE id = ? AND status = 'candidate'", candidate_id)
            if not r:
                raise Refused("That candidate no longer exists.")
            if verdict == "reject":
                with self.s.write() as s:
                    s.run("UPDATE teaching_candidates SET status = 'rejected', decided_at = ?, note = ? WHERE id = ?", now(), note[:500], candidate_id)
                return None
            if verdict != "approve":
                raise Refused("Choose approve or reject.")
            if not read_and_correct:
                raise Refused("Tick the box to say you have read the whole answer and it is correct.")
            frame, signals = json.loads(r["frame"]), json.loads(r["signals"])
            final = (answer if answer is not None else r["answer"]).strip()
            edited = final != r["answer"].strip()
            kind = "correction" if edited and signals.get("rating") == "wrong" else r["kind"]
            why = self.problems(r["kind"], final, frame, signals, edited)
            if why:
                raise Refused("Not approved: " + " ".join(why))
            first = frame["sources"][0] if frame["sources"] else None
            key = f"{first['file_id']}:{first['page']}" if first else _digest(frame["user"])
            split = "heldout" if int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) % 100 < HELDOUT_PERCENT else "train"
            chash = _digest(frame["system"] + "\n" + frame["user"] + "\n" + final)
            if self.s.one("SELECT 1 AS x FROM teaching_examples WHERE content_hash = ?", chash):
                raise Refused("An identical example is already approved.")
            with self.s.write() as s:
                n = s.run("INSERT INTO teaching_examples (candidate_id, kind, frame, answer, edited, split, prompt_version, content_hash, note, approved_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                          candidate_id, kind, r["frame"], final, int(edited), split, prompt_version(), chash, note[:500], now()).lastrowid
                s.run("DELETE FROM teaching_candidates WHERE id = ?", candidate_id)
            return n

    def withdraw(self, example_id: int):
        """Take an approved example back. Raw conversations are untouched."""
        with self.s.write() as s:
            s.run("DELETE FROM teaching_examples WHERE id = ?", example_id)
            s.run("DELETE FROM snippets WHERE hash NOT IN (SELECT json_extract(j.value, '$.hash') FROM (SELECT frame FROM teaching_examples UNION ALL SELECT frame FROM teaching_candidates) t, json_each(json_extract(t.frame, '$.sources')) j)")

    def forget_all(self):
        with self.s.write() as s:
            for t in ("teaching_examples", "teaching_candidates", "snippets"):
                s.run(f"DELETE FROM {t}")

    def examples(self) -> list:
        return [{"id": r["id"], "kind": r["kind"], "split": r["split"], "edited": bool(r["edited"]), "approved_at": r["approved_at"], "answer": r["answer"],
                 "question": self._question(json.loads(r["frame"]))} for r in self.s.all("SELECT * FROM teaching_examples ORDER BY id DESC")]

    # ------------------------------------------------------------ what the owner finds hard, and what helped
    def patterns(self) -> dict:
        """Recurring conceptual mistakes and how the tutor's answers were received. Used to choose what to practise and which examples to collect."""
        mistakes = self.s.all(
            "SELECT a.concept_id, c.title, m.mistake, COUNT(*) AS n FROM marks m JOIN attempts a ON a.id = m.attempt_id JOIN concepts c ON c.id = a.concept_id "
            "WHERE m.mistake IN ('gap','misread') AND m.id = (SELECT MAX(id) FROM marks WHERE attempt_id = a.id) GROUP BY a.concept_id, m.mistake HAVING n >= 2 ORDER BY n DESC LIMIT 20")
        received = self.s.all("SELECT COALESCE(NULLIF(m.mode, ''), 'other') AS mode, r.rating, COUNT(*) AS n FROM answer_ratings r JOIN messages m ON m.id = r.message_id GROUP BY 1, 2")
        return {"recurring_mistakes": mistakes, "answers_rated": received,
                "open_difficulties": self.s.one("SELECT COUNT(*) AS n FROM difficulties WHERE status = 'open'")["n"]}

    # ------------------------------------------------------------ status
    def status(self) -> dict:
        count = lambda sql: self.s.one(sql)["n"]
        return {"capture": self.capturing(), "candidates": count("SELECT COUNT(*) AS n FROM teaching_candidates WHERE status = 'candidate'"),
                "rejected": count("SELECT COUNT(*) AS n FROM teaching_candidates WHERE status = 'rejected'"),
                "examples": count("SELECT COUNT(*) AS n FROM teaching_examples"), "train": count("SELECT COUNT(*) AS n FROM teaching_examples WHERE split = 'train'"),
                "heldout": count("SELECT COUNT(*) AS n FROM teaching_examples WHERE split = 'heldout'"),
                "by_kind": {r["kind"]: r["n"] for r in self.s.all("SELECT kind, COUNT(*) AS n FROM teaching_examples GROUP BY kind")},
                "enough_to_tune": count("SELECT COUNT(*) AS n FROM teaching_examples WHERE split = 'train'") >= MIN_TO_TUNE, "needed_to_tune": MIN_TO_TUNE,
                "prompt_version": prompt_version(), "folder": str(self.s.folder / "training")}

    # ------------------------------------------------------------ export
    def export(self) -> dict:
        """Write approved examples as chat-format JSONL under the data folder. The passages are filled in from the stored snippets."""
        rows = self.s.all("SELECT * FROM teaching_examples ORDER BY id")
        if not rows:
            raise Refused("There are no approved examples to export yet.")
        stamp = now().replace(":", "").replace("-", "")[:15]
        folder = self.s.folder / "training" / stamp
        folder.mkdir(parents=True, exist_ok=True)
        (folder.parent / ".gitignore").write_text("*\n", "utf-8")
        counts, skipped = {"train": 0, "heldout": 0}, 0
        kinds: dict = {}
        with open(folder / "train.jsonl", "w", encoding="utf-8", newline="\n") as train, open(folder / "heldout.jsonl", "w", encoding="utf-8", newline="\n") as held:
            for r in rows:
                frame = json.loads(r["frame"])
                sources = []
                for x in frame["sources"]:
                    sn = self.s.one("SELECT text FROM snippets WHERE hash = ?", x["hash"])
                    if sn is None:
                        break
                    sources.append(x | {"text": sn["text"]})
                else:
                    user = frame["user"].replace("<<BOOK>>", tutor.book_block(sources), 1)
                    messages = [{"role": "system", "content": frame["system"]}, *frame.get("history", []), {"role": "user", "content": user}, {"role": "assistant", "content": r["answer"]}]
                    meta = {"id": r["id"], "kind": r["kind"], "split": r["split"], "edited_by_owner": bool(r["edited"]), "prompt_version": r["prompt_version"], "approved_at": r["approved_at"],
                            "sources": [{"book": x["book"], "page": x["page"], "file_id": x["file_id"]} for x in sources]}
                    (train if r["split"] == "train" else held).write(json.dumps({"messages": messages, "meta": meta}, ensure_ascii=False) + "\n")
                    counts[r["split"]] += 1
                    kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
                    continue
                skipped += 1
        manifest = {"made_at": now(), "prompt_version": prompt_version(), "counts": counts, "by_kind": kinds, "skipped_missing_book": skipped, "notice": NOTICE,
                    "purpose": "Teaching behaviour only (how to explain, hint, ask and cite). Book knowledge stays in retrieval.",
                    "sha256": {n: hashlib.sha256((folder / n).read_bytes()).hexdigest() for n in ("train.jsonl", "heldout.jsonl")}}
        (folder / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), "utf-8")
        (folder / "README.txt").write_text(NOTICE + "\n", "utf-8")
        return manifest | {"folder": str(folder)}


MIN_TO_TUNE = 300
