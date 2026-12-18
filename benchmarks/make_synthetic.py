"""Generate three synthetic maths documents with exact ground truth (needs pdflatex).

Every paragraph and equation writes its page and position while typesetting, so the
truth does not depend on any PDF parser. Content is invented; no textbook is used.
"""
import json
import random
import re
import subprocess
from pathlib import Path

OUT = Path(__file__).parent / "synthetic"
NOUNS = ["estimator", "operator", "controller", "sampler", "sensor", "kernel", "solver", "network", "mapping", "signal", "filter", "bound"]
ADJS = ["stable", "sparse", "linear", "bounded", "recursive", "smooth", "robust", "diagonal", "discrete", "noisy"]
VERBS = ["reduces", "preserves", "dominates", "approximates", "amplifies", "separates", "controls", "predicts"]
TAILS = ["when the step size is small", "under mild assumptions", "before the update is applied",
         "because the residual shrinks", "unless the input is degenerate", "for every admissible starting point"]
INLINE = [r"$\lambda_i$", r"$x^{\top}Ax$", r"$\sigma^2 > 0$", r"$f(x) \le L$", r"$\alpha_{k+1}$", r"$\mathbb{R}^n$"]
EQS = [
    r"\hat{\theta} = \frac{1}{n}\sum_{i=1}^{n} x_i + \frac{\sigma^2}{n+1}",
    r"A = \begin{pmatrix} 2 & 1 & 0 \\ 1 & 2 & 1 \\ 0 & 1 & 2 \end{pmatrix}",
    r"f(x) = \begin{cases} x^2 & x \ge 0 \\ -x & x < 0 \end{cases}",
    r"\int_{0}^{\infty} e^{-\alpha t}\, dt = \frac{1}{\alpha}",
    r"\begin{aligned} y_{k+1} &= A y_k + B u_k \\ z_k &= C y_k + v_k \end{aligned}",
    r"\left\| \prod_{j=1}^{m} Q_j x \right\|_2 = \sqrt{x^{\top} x}",
    r"p(\theta \mid x) = \frac{p(x \mid \theta)\, p(\theta)}{\int p(x \mid t)\, p(t)\, dt}",
]
LAYOUTS = {
    "book_indent": (r"\documentclass[11pt,twoside]{book}", r"\pagestyle{headings}"),
    "two_column": (r"\documentclass[10pt,twocolumn]{article}", ""),
    "block_paragraphs": (r"\documentclass[11pt]{article}", r"\setlength{\parindent}{0pt}\setlength{\parskip}{8pt}"),
}
PRE = r"""
\usepackage{amsmath,amssymb}
\newwrite\posf \immediate\openout\posf=\jobname.pos
\newcommand{\mk}[1]{\leavevmode\pdfsavepos\write\posf{#1 \the\value{abspage} \the\pdflastxpos\space \the\pdflastypos}}
\newcounter{abspage}\setcounter{abspage}{1}
\AddToHook{shipout/after}{\stepcounter{abspage}}
"""


def sentence(r):
    s = f"The {r.choice(ADJS)} {r.choice(NOUNS)} {r.choice(VERBS)} the {r.choice(ADJS)} {r.choice(NOUNS)}"
    if r.random() < 0.45:
        s += " with " + r.choice(INLINE)
    return s + " " + r.choice(TAILS) + "."


def words(tex):
    return re.findall(r"[a-z]{3,}", re.sub(r"\$.*?\$", " ", tex).lower())


def build(layout, seed, prefix=""):
    name = prefix + layout
    r = random.Random(seed)
    cls, extra = LAYOUTS[layout]
    body, truth = [], []
    para = 0
    for sec in range(1, 8):
        title = f"{r.choice(ADJS).title()} {r.choice(NOUNS)} number {sec}"
        body.append((r"\chapter" if layout == "book_indent" and sec in (1, 5) else r"\section") + "{" + title + "}")
        for _ in range(9):
            para += 1
            text = " ".join(sentence(r) for _ in range(r.randint(2, 7)))
            pid = f"p{para}"
            eq = None
            cont = ""
            if r.random() < 0.45:
                eq = r.randrange(len(EQS))
                text = text[:-1] + ", which gives"
                cont = "where " + " ".join(sentence(r) for _ in range(r.randint(1, 3)))[0:].replace("The", "the", 1)
            if r.random() < 0.12 and layout != "block_paragraphs":
                text += r"\footnote{Invented remark about the " + r.choice(NOUNS) + ".}"
            clean = re.sub(r"\\footnote\{.*?\}", "", text)
            t = rf"\mk{{{pid}s}}{text}"
            if eq is None:
                t += rf"\mk{{{pid}e}}"
            else:
                t += "\n" + rf"\begin{{equation}}\mk{{q{para}s}}{EQS[eq]}\mk{{q{para}e}}\end{{equation}}" + "\n"
                t += cont + rf"\mk{{{pid}e}}"
            body.append(t)
            truth.append({"id": pid, "words": words(clean) + words(cont), "equation": eq is not None, "eq_index": eq})
        if sec in (2, 4, 6):
            rows = " \\\\\n".join(f"{n} & {r.randint(1, 99)} & {r.random():.2f}" for n in r.sample(NOUNS, 4))
            rule = r"\hline" if sec != 4 else ""
            body.append(rf"\begin{{center}}\mk{{t{sec}s}}\begin{{tabular}}{{lrr}}{rule} Method & Steps & Error \\ {rule}"
                        + "\n" + rows + rf"\\ {rule}\end{{tabular}}\mk{{t{sec}e}}\end{{center}}")
    tex = cls + PRE + extra + "\n\\begin{document}\n" + "\n\n".join(body) + "\n\\end{document}\n"
    (OUT / f"{name}.tex").write_text(tex, encoding="utf-8")
    for _ in range(2):
        p = subprocess.run(["pdflatex", "--disable-installer", "-interaction=nonstopmode", f"{name}.tex"],
                           cwd=OUT, capture_output=True, text=True)
    if not (OUT / f"{name}.pdf").exists():
        raise SystemExit(p.stdout[-1500:])
    pos = {}
    for line in (OUT / f"{name}.pos").read_text().splitlines():
        k, pg, x, y = line.split()
        pos[k] = [int(pg), int(x) / 65781.76, int(y) / 65781.76]  # scaled points to PDF points, origin bottom left
    (OUT / f"{name}.truth.json").write_text(json.dumps({"paragraphs": truth, "pos": pos}))
    print(name, "paragraphs", len(truth), "equations", sum(t["equation"] for t in truth), "pages", max(v[0] for v in pos.values()))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for i, n in enumerate(LAYOUTS):
        build(n, 100 + i, "dev_")        # used while writing the prototype
        build(n, 900 + i, "heldout_")    # scored only after the prototype was frozen
