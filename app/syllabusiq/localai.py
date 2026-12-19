"""The only code that talks to a model. It speaks to Ollama on this laptop, and to nothing else.

Nothing is downloaded or started by itself. Everything else in the app works without it.
"""
from __future__ import annotations

import ctypes
import http.client
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

HOST, PORT = "127.0.0.1", 11434
FIRST_WORD_SECONDS = 420       # M0 saw 146 s once, while Windows was paging
SILENCE_SECONDS = 120          # after the first word
LOW_RAM_MB = 900
# In order of preference. Measured on this laptop in M0: 72 tokens/s for the first, about 8 for the second.
PREFERRED = ("qwen3.5:2b-q4_K_M", "qwen3.5:2b", "qwen3.5:4b-q4_K_M", "qwen3.5:4b")
LARGEST = 3.6e9                # bytes. Anything bigger is never chosen automatically on 8 GB
SUGGESTED = "qwen3.5:2b-q4_K_M"


class AIError(RuntimeError):
    """Something went wrong with the local AI. The message is safe to show."""


class Busy(AIError):
    pass


def free_ram_mb():
    try:
        if os.name == "nt":
            class Status(ctypes.Structure):
                _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("total", "free", "a", "b", "c", "d", "e")]
            s = Status()
            s.size = ctypes.sizeof(s)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            return round(s.free / 1e6)
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable"):
                return round(int(line.split()[1]) / 1000)
    except (OSError, AttributeError, ValueError):
        pass
    return None


def program():
    """Where Ollama is installed, if it is."""
    found = shutil.which("ollama")
    if not found and os.name == "nt":
        usual = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
        found = str(usual) if usual.is_file() else None
    return found


class LocalAI:
    def __init__(self, port=PORT):
        self.port = port
        self.one_at_a_time = threading.Lock()
        self.known = {}               # digest -> capabilities
        self.child = None
        self.cpu_only = set()         # models that did not fit the GPU this session

    # ------------------------------------------------------------ talking to Ollama
    def _open(self, method, path, body=None, timeout=3.0):
        c = http.client.HTTPConnection(HOST, self.port, timeout=timeout)        # no proxy is ever used
        try:
            c.request(method, path, json.dumps(body).encode() if body is not None else None, {"Content-Type": "application/json"})
            return c, c.getresponse()
        except (OSError, http.client.HTTPException):
            c.close()
            raise AIError("Ollama is not running.") from None

    def _json(self, method, path, body=None, timeout=3.0):
        c, r = self._open(method, path, body, timeout)
        try:
            data = json.loads(r.read())
            if r.status != 200 or not isinstance(data, dict):
                raise AIError("Ollama gave an answer this app does not understand.")
            return data
        except (OSError, ValueError, http.client.HTTPException):
            raise AIError("Ollama gave an answer this app does not understand.") from None
        finally:
            c.close()

    def models(self) -> list:
        """Models on this laptop that can answer. Cloud models are left out: text would leave the machine."""
        found = []
        for m in self._json("GET", "/api/tags").get("models", []):
            name = m.get("name", "")
            if not name or m.get("remote_host") or m.get("remote_model") or name.split(":")[-1].endswith("cloud"):
                continue
            key = m.get("digest") or name
            if key not in self.known:
                try:
                    show = self._json("POST", "/api/show", {"model": name}, 10)
                except AIError:
                    continue
                if show.get("remote_host") or show.get("remote_model"):
                    self.known[key] = []
                else:
                    self.known[key] = show.get("capabilities") or ["completion"]
            can = self.known[key]
            if "completion" in can:
                found.append({"name": name, "bytes": m.get("size", 0), "vision": "vision" in can})
        return found

    @staticmethod
    def choose(models, wanted=None):
        names = {m["name"]: m for m in models}
        if wanted in names:
            return names[wanted]
        for name in PREFERRED:
            if name in names:
                return names[name]
        small = [m for m in models if m["bytes"] <= LARGEST]
        return max(small, key=lambda m: m["bytes"]) if small else None

    def status(self, wanted=None) -> dict:
        """What works now, and the one thing to do if it does not."""
        base = {"state": "off", "models": [], "model": None, "vision": False, "loaded": None, "free_ram_mb": free_ram_mb(), "can_start": False, "command": None}
        try:
            version = self._json("GET", "/api/version", timeout=1.5).get("version")
        except AIError:
            exe = program()
            return base | {"can_start": bool(exe), "message": "The local AI is off. Reading, notes, search and study all work without it." if exe else
                           "Ollama is not installed, so the AI tutor is off. Reading, notes, search and study all work without it."}
        try:
            models = self.models()
            running = self._json("GET", "/api/ps").get("models", [])
        except AIError as e:
            return base | {"state": "error", "version": version, "message": str(e)}
        model = self.choose(models, wanted)
        if not model:
            return base | {"state": "no_model", "version": version, "models": models, "command": f"ollama pull {SUGGESTED}",
                           "message": "Ollama is running, but has no model that suits this laptop. The suggested one is a 1.9 GB download." if not models else
                                      "Your models are too large to be chosen automatically on 8 GB. Pick one in Settings, or get the suggested one, a 1.9 GB download."}
        now = next((m for m in running if m.get("name") == model["name"]), None)
        loaded = None
        if now:
            size = now.get("size") or 1
            loaded = {"gpu": round(100 * (now.get("size_vram") or 0) / size), "mb": round(size / 1e6)}
        ram = base["free_ram_mb"]
        low = ram is not None and ram < LOW_RAM_MB and not loaded
        return base | {"state": "ready", "version": version, "models": models, "model": model["name"], "vision": model["vision"], "loaded": loaded,
                       "message": (f"Only {ram} MB of memory is free, so the first answer may take minutes. Closing other apps helps." if low else "")}

    # ------------------------------------------------------------ generating
    def chat(self, model, messages, *, limit=700, context=4096, temperature=0.2, device="auto", keep="10m", shape=None, waiting=1.0):
        """Yield ("wait", seconds), ("text", words) and finally ("end", facts). Close it to stop the model."""
        if not self.one_at_a_time.acquire(timeout=8):
            raise Busy("The AI is still busy with another answer. Try again in a moment.")
        try:
            cpu = device == "cpu" or model in self.cpu_only
            try:
                yield from self._chat(model, messages, limit, context, temperature, cpu, keep, shape, waiting)
            except _NoRoom:
                if cpu:
                    raise AIError("There is not enough free memory to load the model. Close some apps, then try again.") from None
                self.cpu_only.add(model)                        # slower, but it works
                yield from self._chat(model, messages, limit, context, temperature, True, keep, shape, waiting)
        finally:
            self.one_at_a_time.release()

    def _chat(self, model, messages, limit, context, temperature, cpu, keep, shape, waiting):
        options = {"num_ctx": context, "num_predict": limit, "temperature": temperature}
        if cpu:
            options["num_gpu"] = 0
        body = {"model": model, "messages": messages, "stream": True, "think": False, "options": options, "keep_alive": keep}
        if shape:
            body["format"] = shape
        started, lines, held = time.monotonic(), queue.Queue(), {}

        def listen():
            """Reads in its own thread, so that the app notices when you press Stop, even while a model loads."""
            c = None
            try:
                c = http.client.HTTPConnection(HOST, self.port, timeout=FIRST_WORD_SECONDS)
                held["c"] = c
                c.request("POST", "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
                r = c.getresponse()
                if r.status != 200:
                    lines.put(("bad", (r.status, r.read(4000).decode("utf-8", "replace"))))
                    return
                for line in r:
                    if line.strip():
                        lines.put(("line", line))
                lines.put(("over", None))
            except Exception:
                lines.put(("lost", None))
            finally:
                if c:
                    c.close()

        threading.Thread(target=listen, daemon=True, name="local AI").start()
        first, quiet, words = None, time.monotonic(), 0
        try:
            while True:
                try:
                    kind, value = lines.get(timeout=waiting)
                except queue.Empty:
                    silent = time.monotonic() - quiet
                    if silent > (SILENCE_SECONDS if first else FIRST_WORD_SECONDS):
                        raise AIError("The model stopped answering. Try again, or free its memory in Settings.") from None
                    yield "wait", round(time.monotonic() - started)
                    continue
                quiet = time.monotonic()
                if kind == "bad":
                    raise self._explain(*value)
                if kind in ("lost", "over"):
                    raise AIError("The local AI stopped in the middle of the answer." if first else "Ollama is not running, or it closed while loading the model.")
                d = json.loads(value)
                if d.get("error"):
                    raise self._explain(500, str(d["error"]))
                text = (d.get("message") or {}).get("content") or ""
                if text:
                    first = first or time.monotonic() - started
                    words += 1
                    yield "text", text
                if d.get("done"):
                    speed = d.get("eval_count", 0) / (d.get("eval_duration") or 1) * 1e9
                    yield "end", {"model": model, "cpu": cpu, "first_word_s": round(first or 0, 1), "seconds": round(time.monotonic() - started, 1),
                                  "prompt_tokens": d.get("prompt_eval_count"), "tokens": d.get("eval_count"), "tokens_per_s": round(speed, 1),
                                  "cut_off": d.get("done_reason") == "length"}
                    return
        finally:
            c = held.get("c")                                   # closing the line makes Ollama stop at once
            if c:
                try:
                    if c.sock:
                        c.sock.shutdown(2)
                except OSError:
                    pass
                c.close()

    @staticmethod
    def _explain(status, text):
        low = text.lower()
        if "memory" in low or "allocate" in low or "vram" in low or "terminated" in low:
            return _NoRoom()
        if status == 404 or "not found" in low:
            return AIError("That model is no longer on this laptop. Choose another in Settings.")
        if "image" in low or "vision" in low or "multimodal" in low:
            return AIError("This model cannot look at pictures. Select text instead, or choose a model with vision.")
        return AIError("The local AI could not answer. Restarting Ollama usually helps.")

    def unload(self, model):
        """Give the memory back to the rest of the laptop."""
        self._json("POST", "/api/generate", {"model": model, "keep_alive": 0}, 30)

    # ------------------------------------------------------------ starting and stopping
    def start(self):
        """Only when asked. Stops again when the app stops."""
        exe = program()
        if not exe:
            raise AIError("Ollama is not installed on this laptop.")
        flags = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
        env = os.environ | {"OLLAMA_HOST": f"{HOST}:{self.port}", "OLLAMA_NO_CLOUD": "1", "OLLAMA_MAX_LOADED_MODELS": "1"}
        self.child = subprocess.Popen([exe, "serve"], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **flags)
        for _ in range(40):
            time.sleep(0.5)
            try:
                self._json("GET", "/api/version", timeout=1)
                return
            except AIError:
                if self.child.poll() is not None:
                    break
        raise AIError("Ollama did not start. Start it from the Windows Start menu, then try again.")

    def stop(self):
        if self.child and self.child.poll() is None:
            self.child.terminate()


class _NoRoom(Exception):
    pass
