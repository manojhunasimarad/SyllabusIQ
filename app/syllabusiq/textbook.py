"""Turning page text into something that can be searched and quoted. Plain functions only.

Text taken from a PDF is never assumed to be right. Each page gets a quality, and the screens say so.
"""
from __future__ import annotations

import re
import unicodedata

CHUNK = 900                  # characters in one searchable piece, about 250 tokens
OVERLAP = 1                  # sentences repeated between neighbouring pieces

STOP = frozenset("""a about above after all also am an and any are as at be because been before being below between both but by can could did do does
doing down during each explain few for from further get give had has have having he her here hers him his how i if in into is it its itself just
let like me mean means might more most my no nor not now of off on once only or other our out over own please really same she should show simple
simply so some such tell than that the their them then there these they thing this those through to too two under understand until up us use used
using very want was way we were what when where which while who whom why will with word words would you your""".split())


def clean(raw: str) -> str:
    """Join hyphenated lines, undo ligatures, and drop characters that mean nothing."""
    text = unicodedata.normalize("NFKC", raw.replace("\u00ad", "")).replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(c for c in text if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cs", "Cf"))
    text = re.sub(r"(?<=[A-Za-z]{2})-\n(?=[a-z]{2})", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def quality(text: str, pictures: int = 0) -> str:
    """good, garbled (letters were lost), image (a scan or a figure: there is no text to read), or empty."""
    letters = [c for c in text if not c.isspace()]
    if len(letters) < 25:
        return "image" if pictures else "empty"
    bad = sum(c == "\ufffd" or unicodedata.category(c) == "Co" for c in letters)
    words = re.findall(r"[^\W\d_]{2,}", text)
    if bad / len(letters) > 0.05 or (len(letters) > 200 and len("".join(words)) / len(letters) < 0.25):
        return "garbled"
    return "good"


def sentences(text: str) -> list:
    flat = re.sub(r"\s+", " ", text).strip()
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[0-9“\"])", flat) if s]


def pieces(text: str, size: int = CHUNK) -> list:
    """Split one page into overlapping pieces that end at a sentence. Never crosses a page, so a page number is always right."""
    found, now, fresh = [], [], False                         # fresh: now holds more than the repeated sentence
    for s in sentences(text):
        while len(s) > size:                                  # tables and broken extraction have no sentences
            cut = s.rfind(" ", 0, size)
            cut = cut if cut > size // 2 else size
            if now and fresh:
                found.append(" ".join(now))
            now, fresh = [], False
            found.append(s[:cut].strip())
            s = s[cut:].strip()
        if now and sum(map(len, now)) + len(now) + len(s) > size:
            if fresh:
                found.append(" ".join(now))
            now, fresh = now[-OVERLAP:] if len(now[-1]) < size // 3 else [], False
        if s:
            now.append(s)
            fresh = True
    if now and fresh:
        found.append(" ".join(now))
    return found


def weight(piece: str) -> float:
    """Pages of an index or a list of references repeat a book's words without explaining them."""
    if len(re.findall(r"[^\W\d_]{3,}, \d{1,4}\b", piece)) >= 8:
        return 0.3
    return 0.6 if len(re.findall(r"\b(?:1[89]|20)\d\d\b", piece)) >= 6 else 1.0


def terms(text: str, most: int = 24) -> list:
    """Words worth searching for, in order, without repeats."""
    words = re.findall(r"[^\W_]+(?:'[a-z]+)?", unicodedata.normalize("NFKC", text).lower())
    kept = [w for w in words if w not in STOP and (len(w) > 1 or not w.isascii())]
    return list(dict.fromkeys(kept))[:most]


def match(words) -> str:
    """An FTS5 query that finds any of the words. Quoted, so nothing in them is an operator."""
    return " OR ".join('"' + w.replace('"', "") + '"' for w in words)


def snippet(text: str, words, width: int = 180) -> str:
    low = text.lower()
    at = min((i for i in (low.find(w) for w in words) if i >= 0), default=0)
    start = max(0, at - width // 3)
    start = text.rfind(" ", 0, start) + 1 if start else 0
    part = text[start:start + width]
    return ("…" if start else "") + (part if start + width >= len(text) else part[:part.rfind(" ")] + "…")


def normal(text: str) -> str:
    """For comparing a quotation with a page: case, spacing and punctuation do not matter."""
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKC", text).lower()).strip()
