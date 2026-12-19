"""Checks the arithmetic in an answer. A small model writes a correct method and then adds up wrongly, with full confidence.

Only sums made of plain numbers are checked, such as 32 + 2 × 2 − 5 = 37. Anything with a letter, a function or a matrix in it is left alone:
no finding does not mean that the mathematics is right.
"""
from __future__ import annotations

import ast
import math
import operator
import re

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow}
_FRACTION = re.compile(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")


def plain(text: str) -> str:
    """LaTeX and typographic signs as ordinary arithmetic."""
    for _ in range(4):
        text = _FRACTION.sub(r"((\1)/(\2))", text)
    for a, b in (("\\left", ""), ("\\right", ""), ("\\times", "*"), ("\\cdot", "*"), ("\\div", "/"), ("×", "*"), ("·", "*"), ("÷", "/"), ("−", "-"), ("–", "-"), ("²", "^2"), ("³", "^3"),
                 ("\\approx", "≈"), ("\\,", ""), ("\\;", ""), ("\\!", ""), ("\\lfloor", "⌊"), ("\\rfloor", "⌋"), ("\\boxed", "")):
        text = text.replace(a, b)
    text = re.sub(r"\^\{([\d.]+)\}", r"^\1", text)
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", text).replace("&", "")


def value(expression: str):
    """The value of plain arithmetic, or None. Never evaluates names, calls or anything else."""
    def walk(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -walk(n.operand) if isinstance(n.op, ast.USub) else walk(n.operand)
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            a, b = walk(n.left), walk(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 20 or abs(a) > 10**6):
                raise ValueError
            return _OPS[type(n.op)](a, b)
        raise ValueError
    try:
        v = walk(ast.parse(re.sub(r"(?<=[\d)])\s*\(", "*(", expression.strip()).replace("^", "**"), mode="eval").body)
        return v if not isinstance(v, complex) and math.isfinite(v) else None
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError, RecursionError, MemoryError, TypeError):
        return None


def _agree(a, b, written, loose) -> bool:
    if math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9):
        return True
    digits = len(written.partition(".")[2])                     # 9/14 = 0.643 is rounding, not a mistake
    return (digits > 0 and abs(a - b) <= 0.5000001 * 10**-digits) or (digits > 1 and abs(a - b) <= 1.0000001 * 10**-digits) or (loose and abs(a - b) <= 0.02 * max(abs(a), abs(b)))


def wrong_sums(text: str, most: int = 4) -> list:
    """Each wrong equation as {wrote, is}. Looks at every neighbouring pair in a chain such as 2 + 3 = 5 = 6."""
    found = []
    for line in re.split(r"\n|\$|;|\\\\|(?<=[a-z])\.\s", plain(text)):
        parts = re.split(r"(=|≈)", line)
        for i in range(1, len(parts) - 1, 2):
            left = re.search(r"(?:^|(?<=[\s,:]))([\d.\s+*/^()\-]*[\d)])\s*$", parts[i - 1])
            right = re.match(r"\s*([\d.\s+*/^()\-]*\d\)*)(?=\s*(?:$|[,:.)\]]|[^\W\d_]{2,}))", parts[i + 1])
            if i + 2 < len(parts) and not right:
                right = re.match(r"\s*([\d.\s+*/^()\-]*[\d)])\s*$", parts[i + 1])
            if not left or not right:
                continue
            before = parts[i - 1][:left.start(1)].rstrip()
            if before and (before[-1] in "+-*/^⌊|_{[]}≈<>≤≥%" or re.search(r"(?:^|\W)[^\W\d]$", before)):
                continue                                        # the rest of the expression has a letter or a bracket in it
            a, b = left.group(1).strip(), right.group(1).strip()
            while a.startswith("(") and a.endswith(")") and value(a[1:-1]) is not None:
                a = a[1:-1].strip()
            b = b if b.count("(") == b.count(")") else b.rstrip(") ")
            if not re.search(r"\d\s*\)?\s*[+*/^\-(]", a):
                continue                                        # a lone number: "x = 3 = 3"
            x, y = value(a), value(b)
            if x is None or y is None or _agree(x, y, b, parts[i] == "≈"):
                continue
            entry = {"wrote": f"{a} = {b}"[:120], "is": f"{x:.6g}"}
            if entry not in found:
                found.append(entry)
    return found[:most]
