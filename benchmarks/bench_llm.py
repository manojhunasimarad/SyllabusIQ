"""Measure local models through Ollama: speed, memory, offload, stability, and sample teaching answers.

Usage: python bench_llm.py speed|stability|teach|teach_reason|latex <model> [gpu|cpu]
Prompts are invented, so every output can be shared safely.
"""
import base64
import ctypes
import json
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
URL = "http://127.0.0.1:11434"
CTX = 4096

PASSAGES = {
    "B1": "A non-zero vector v is an eigenvector of a square matrix A if A v = λ v for some scalar λ. The scalar λ is the corresponding eigenvalue. Multiplying v by A therefore leaves it on the same line through the origin.",
    "B2": "The eigenvalues of A are the roots of det(A − λI) = 0. For a symmetric real matrix every eigenvalue is real, and eigenvectors belonging to different eigenvalues are orthogonal.",
    "B3": "Gradient descent updates w ← w − η ∇L(w). If L is convex with a Lipschitz gradient of constant M, the iterates converge for 0 < η < 2/M. A larger step size can increase the loss at every step.",
    "B4": "Bayes' rule states p(θ | x) = p(x | θ) p(θ) / p(x). With a Beta(a, b) prior on a coin's heads probability and h heads and t tails observed, the posterior is Beta(a + h, b + t).",
    "B5": "L2 regularisation adds λ‖w‖² to the training loss. It shrinks weights towards zero but rarely makes them exactly zero, whereas an L1 penalty often produces exact zeros.",
}
RULES = ("You are a careful university teacher. Use only the numbered passages. Cite each claim with its passage ID in square brackets, "
         "such as [B1]. If the passages do not contain the answer, reply exactly: The passages do not answer this. Be concise.")
RULES_REASON = ("You are a careful university teacher. Take facts from the numbered passages and cite them by ID, such as [B1]. "
                "You may calculate, prove and give worked examples from those facts; label steps of your own as 'Working'. "
                "Only if the passages are about a different topic than the question, reply exactly: The passages do not answer this. "
                "When judging a student's answer, first quote the student's claim and the passage's statement, compare them, then give the verdict.")
TASKS = [
    ("explain_eigen", ["B1", "B2"], "Explain what an eigenvector means geometrically, then find the eigenvalues of [[2,1],[1,2]] step by step."),
    ("explain_step", ["B3"], "Explain why too large a step size makes gradient descent diverge. Use L(w) = w² (so M = 2) with η = 1.5 and w = 1 as a worked example."),
    ("explain_beta", ["B4"], "A Beta(2, 2) prior is followed by 7 heads and 3 tails. Give the posterior and its mean, and explain what the prior contributes."),
    ("explain_l1l2", ["B5"], "Explain the practical difference between L1 and L2 penalties to a student choosing features."),
    ("why_orthogonal", ["B1", "B2"], "Prove that eigenvectors of a symmetric matrix for different eigenvalues are orthogonal."),
    ("hint_only", ["B1", "B2"], "The student is asked for the eigenvalues of [[4,0],[0,9]] and is stuck. Give ONE hint. Do not reveal the eigenvalues."),
    ("unanswerable_1", ["B3", "B5"], "What learning rate schedule does the passage recommend for transformers?"),
    ("unanswerable_2", ["B4"], "What does the text say about the Gaussian conjugate prior?"),
    ("grade_wrong", ["B3"], "Question: for which step sizes does gradient descent converge on a convex loss with gradient constant M? Student answer: 'Any step size below 2M works.' State whether it is correct and explain the mistake."),
    ("grade_right", ["B5"], "Question: does L2 regularisation give sparse weights? Student answer: 'Usually no. It shrinks weights but seldom makes them exactly zero.' State whether it is correct and why."),
]


def call(path, body, timeout=900):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=timeout)


def get(path):
    return json.load(urllib.request.urlopen(URL + path, timeout=30))


class MemStatus(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                ("total", "avail", "page_total", "page_avail", "virt", "virt_avail", "ext")]


def free_ram():
    m = MemStatus()
    m.len = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.avail / 1e6


PS = ("while($true){$p=Get-Process ollama*,llama* -ErrorAction SilentlyContinue;"
      "'{0} {1}' -f [int](($p|Measure-Object WorkingSet64 -Sum).Sum/1MB),[int](($p|Measure-Object PrivateMemorySize64 -Sum).Sum/1MB);Start-Sleep -Milliseconds 500}")


class Sampler:
    """Poll VRAM, free RAM and Ollama process memory while a test runs."""

    def __enter__(self):
        self.vram, self.ram, self.ws, self.priv = [], [], [], []
        self.procs = [subprocess.Popen(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-lms", "400"], stdout=subprocess.PIPE, text=True),
                      subprocess.Popen(["powershell", "-NoProfile", "-Command", PS], stdout=subprocess.PIPE, text=True)]
        threading.Thread(target=self._vram, daemon=True).start()
        threading.Thread(target=self._proc, daemon=True).start()
        return self

    def _vram(self):
        for line in self.procs[0].stdout:
            self.vram.append(int(line))
            self.ram.append(free_ram())

    def _proc(self):
        for line in self.procs[1].stdout:
            a, b = line.split()
            self.ws.append(int(a))
            self.priv.append(int(b))

    def __exit__(self, *a):
        for p in self.procs:
            p.terminate()

    def peak(self):
        return {"vram_peak_mb": max(self.vram, default=None), "free_ram_min_mb": round(min(self.ram, default=0)),
                "ollama_ws_peak_mb": max(self.ws, default=None), "ollama_private_peak_mb": max(self.priv, default=None)}


def vram_now():
    return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout)


def unload():
    for m in get("/api/ps").get("models", []):
        for path in ("/api/generate", "/api/embed"):
            try:
                call(path, {"model": m["name"], "keep_alive": 0, **({"input": "x"} if "embed" in path else {})}).read()
                break
            except OSError:
                continue
    for _ in range(40):
        if not get("/api/ps").get("models"):
            break
        time.sleep(0.5)
    time.sleep(2)


def generate(model, messages, device, n, temperature=0.0, images=None):
    opt = {"num_ctx": CTX, "num_predict": n, "temperature": temperature, "seed": 1}
    if device == "cpu":
        opt["num_gpu"] = 0
    if images:
        messages[-1]["images"] = images
    t0, first, text, last = time.perf_counter(), None, "", {}
    for line in call("/api/chat", {"model": model, "messages": messages, "stream": True, "think": False, "options": opt, "keep_alive": "10m"}):
        d = json.loads(line)
        if d.get("error"):
            raise RuntimeError(d["error"])
        c = d["message"].get("content", "")
        if c and first is None:
            first = time.perf_counter() - t0
        text += c
        last = d
    return text, {"ttft_s": round(first or 0, 2), "load_s": round(last.get("load_duration", 0) / 1e9, 2), "prompt_tokens": last.get("prompt_eval_count"),
                  "prompt_tps": round(last.get("prompt_eval_count", 0) / max(last.get("prompt_eval_duration", 1) / 1e9, 1e-9), 1),
                  "out_tokens": last.get("eval_count"), "gen_tps": round(last.get("eval_count", 0) / max(last.get("eval_duration", 1) / 1e9, 1e-9), 1),
                  "done": last.get("done_reason")}


def context(ids):
    return "\n\n".join(f"[{i}] {PASSAGES[i]}" for i in ids)


def long_prompt(k):
    """About 1,000 tokens of evidence, unique at the start so the prompt cache cannot help."""
    return [{"role": "system", "content": f"Session {k}-{time.time_ns()}. " + RULES},
            {"role": "user", "content": "\n\n".join(context(PASSAGES) for _ in range(3)) + "\n\nExplain how eigenvalues, step size and regularisation are connected, in about 300 words."}]


def speed(model, device):
    unload()
    base_v, base_r = vram_now(), free_ram()
    with Sampler() as s:
        runs = [generate(model, long_prompt(k), device, 256)[1] for k in range(4)]
        ps = [m for m in get("/api/ps")["models"]][0]
        time.sleep(1)
        out = {"model": model, "device": device, "ctx": CTX, "vram_before_mb": base_v, "free_ram_before_mb": round(base_r), **s.peak(),
               "loaded_mb": round(ps["size"] / 1e6), "on_gpu_mb": round(ps["size_vram"] / 1e6),
               "gpu_share": round(ps["size_vram"] / ps["size"], 2), "cold": runs[0], "warm": runs[1:]}
    return out


def stability(model, device, n=15):
    out, errors = [], 0
    with Sampler() as s:
        t = time.time()
        for k in range(n):
            try:
                text, m = generate(model, long_prompt(k), device, 300, temperature=0.7)
                tail = text[-120:]
                m["looping"] = len(tail) > 60 and text.count(tail[-40:]) > 2
                out.append(m)
            except (OSError, RuntimeError) as e:
                errors += 1
                out.append({"error": str(e)})
        return {"model": model, "device": device, "runs": n, "errors": errors, "minutes": round((time.time() - t) / 60, 1), **s.peak(),
                "looping": sum(bool(m.get("looping")) for m in out), "gen_tps": [m.get("gen_tps") for m in out], "ttft_s": [m.get("ttft_s") for m in out]}


def teach_reason(model, device):
    return teach(model, device, RULES_REASON)


def teach(model, device, rules=RULES):
    res = []
    for name, ids, q in TASKS:
        text, m = generate(model, [{"role": "system", "content": rules}, {"role": "user", "content": context(ids) + "\n\n" + q}], device, 700)
        res.append({"task": name, "question": q, "answer": text, **m})
        print("=====", name, m["gen_tps"], "tok/s", m["done"], "\n" + text)
    return res


def latex(model, device):
    import pymupdf

    from extraction_prototype import extract
    from make_synthetic import EQS
    doc = pymupdf.open(HERE / "synthetic" / "heldout_block_paragraphs.pdf")
    truth = json.loads((HERE / "synthetic" / "heldout_block_paragraphs.truth.json").read_text())
    eqs = [b for b in extract(doc) if b["kind"] == "equation"]
    want = [t["eq_index"] for t in truth["paragraphs"] if t["equation"]]
    res, seen = [], set()
    for b, k in zip(eqs, want):
        if k in seen:
            continue
        seen.add(k)
        pg, r = b["regions"][0]
        png = doc[pg].get_pixmap(clip=pymupdf.Rect(r) + (-8, -8, 8, 8), dpi=200).tobytes("png")
        text, m = generate(model, [{"role": "user", "content": "Transcribe this equation as LaTeX. Output only the LaTeX."}], device, 250, images=[base64.b64encode(png).decode()])
        res.append({"truth": EQS[k], "got": text, **m})
        print("TRUTH", EQS[k], "\nGOT  ", text.strip(), "\n", m["ttft_s"], "s\n")
    return res


if __name__ == "__main__":
    mode, model = sys.argv[1:3]
    device = sys.argv[3] if len(sys.argv) > 3 else "gpu"
    result = globals()[mode](model, device)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"{mode}_{model.replace(':', '-')}_{device}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    if mode in ("speed", "stability"):
        print(json.dumps(result))
