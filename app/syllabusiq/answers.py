"""Checking numeric answers. Text is parsed by hand: nothing typed is ever evaluated."""
from __future__ import annotations

import re
from fractions import Fraction

TOLERANCE = Fraction(1, 100)
CLOSE = 5                    # within five tolerances counts as "check your rounding"
MAX_LENGTH = 400
CHECKS = ("vector_equal", "numbers_equal", "numbers_equal_any_order")

_NUMBER = r"[+-]?(?:\d{1,12}(?:\.\d{0,12})?|\.\d{1,12})"
_TOKEN = re.compile(rf"^({_NUMBER})(?:/({_NUMBER}))?$")


class Unreadable(ValueError):
    """The typed answer is not a list of numbers."""


def number(text: str) -> Fraction:
    m = _TOKEN.match(text)
    if not m:
        raise Unreadable("Use numbers, decimals or fractions, such as 3/2, 0.5, -1.")
    top, bottom = Fraction(_clean(m[1])), Fraction(_clean(m[2])) if m[2] else Fraction(1)
    if bottom == 0:
        raise Unreadable("A fraction cannot have 0 underneath.")
    return top / bottom


def _clean(text: str) -> str:
    sign = "-" if text.startswith("-") else ""
    text = text.lstrip("+-")
    return sign + (("0" + text) if text.startswith(".") else text.rstrip(".") if text.endswith(".") else text)


def numbers(text: str) -> list:
    if len(text) > MAX_LENGTH:
        raise Unreadable("That is too long for a numeric answer.")
    text = text.replace("\u2212", "-").replace("\u2013", "-")
    text = re.sub(r"\s*/\s*", "/", text)
    text = re.sub(r"(^|[\s,;(\[{])([+-])\s+(?=[\d.])", r"\1\2", text)      # "- 2" means -2
    text = re.sub(r"\b[A-Za-z]\w*\s*=", " ", text)                          # allow "p = (1, 2)"
    text = re.sub(r"\b(?:and|or)\b", " ", text)
    parts = [p for p in re.split(r"[\s,;()\[\]{}]+", text) if p]
    if not parts:
        raise Unreadable("Type your answer as numbers, separated by commas.")
    return [number(p) for p in parts]


def check(typed: str, expected, kind: str = "vector_equal", tolerance=TOLERANCE) -> str:
    """Return correct, close or incorrect. Raises Unreadable if the text is not numbers."""
    got, want = numbers(typed), [Fraction(str(x)) for x in expected]
    tolerance = Fraction(str(tolerance))
    if len(got) != len(want):
        return "incorrect"
    if kind == "numbers_equal_any_order":
        got, want = sorted(got), sorted(want)
    worst = max(abs(a - b) for a, b in zip(got, want))
    return "correct" if worst <= tolerance else "close" if worst <= CLOSE * tolerance else "incorrect"
