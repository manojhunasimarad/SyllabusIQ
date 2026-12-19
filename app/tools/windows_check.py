"""Checks SyllabusIQ on the real laptop, with the Python, Ollama and Windows that you use. Started by WindowsCheck.bat.

    python app/tools/windows_check.py [stage ...]      stages: tests app course exam old-exam cpu book

Your own database is only read, to make a copy. Everything else happens in a temporary folder and on another port, so a
SyllabusIQ that is open keeps running. Reports hold counts, times and answers about invented books, and go to private/,
which Git ignores. Answers about your real textbook go to a separate file there.
"""
from __future__ import annotations

import ctypes
import http.client
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import datetime
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
REPORTS = ROOT / "private" / "checks"
PORT = 8791
STAGES = ("tests", "app", "course", "exam", "book", "cpu")
KEPT = ("attempts", "concepts", "items", "subjects", "books", "files", "sections", "notes", "bookmarks", "conversations", "messages", "answer_ratings", "difficulties", "feedback", "settings", "source_links")
ENV = os.environ | {"PYTHONUTF8": "1"}


def say(text):
    print(f"{datetime.now():%H:%M:%S}  {text}", flush=True)


# ---------------------------------------------------------------- the unit tests, with this Python
def tests():
    began = time.monotonic()
    r = subprocess.run([sys.executable, "-W", "error::ResourceWarning", "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=APP, capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    tail = r.stderr.strip().splitlines()
    return {"ok": r.returncode == 0, "ran": next((x for x in reversed(tail) if x.startswith("Ran ")), None), "result": tail[-1] if tail else "nothing was printed",
            "failed": [x for x in tail if x.startswith(("FAIL:", "ERROR:"))], "detail": "\n".join(tail[-160:])[-9000:] if r.returncode else "", "seconds": round(time.monotonic() - began, 1)}


# ---------------------------------------------------------------- the app, started the way you start it
def call(method, path, body=None, timeout=20):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=timeout)
    try:
        c.request(method, path, json.dumps(body).encode() if body is not None else None, {"X-SyllabusIQ": "1", "Content-Type": "application/json"})
        r = c.getresponse()
        raw = r.read()
        return r.status, json.loads(raw) if raw[:1] in (b"{", b"[") else raw
    finally:
        c.close()


def start(data, *more):
    """Run SyllabusIQ.bat and wait until it answers. Returns the process and how long that took."""
    began = time.monotonic()
    child = subprocess.Popen(["cmd", "/c", str(ROOT / "SyllabusIQ.bat"), "--port", str(PORT), "--data", str(data), "--no-browser", *more], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    while time.monotonic() - began < 90:
        try:
            if call("GET", "/api/settings", timeout=2)[0] == 200:
                return child, round(time.monotonic() - began, 1)
        except (OSError, http.client.HTTPException, ValueError):
            pass
        if child.poll() is not None:
            break
        time.sleep(0.3)
    stop(child)
    raise RuntimeError("SyllabusIQ.bat did not start the app. It printed: " + child.stdout.read().decode("utf-8", "replace")[-600:])


def stop(child):
    """What closing the black window does: everything under it ends at once."""
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True)
    child.wait(20)


def server_facts():
    """The server's process: memory, and every connection that leaves this laptop. There must be none."""
    lines = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, errors="replace").stdout.splitlines()
    pid = next((x.split()[-1] for x in lines if f"127.0.0.1:{PORT} " in x and "LISTENING" in x), None)
    mine = [x.split() for x in lines if pid and x.split()[-1:] == [pid]]
    away = [x[2] for x in mine if not x[2].startswith(("127.0.0.1:", "0.0.0.0:"))]
    memory = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="replace").stdout if pid else ""
    kb = re.sub(r"\D", "", memory.strip().split('","')[-1]) if '","' in memory else ""
    return {"pid": pid, "memory_mb": round(int(kb) / 1024) if kb else None, "listens_on": [x[1] for x in mine if "LISTENING" in x], "connections_that_leave": away}


def counts(path):
    db = sqlite3.connect(path)
    try:
        have = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        return {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in KEPT if t in have}, [r[0] for r in db.execute("SELECT version FROM schema_version ORDER BY version")]
    finally:
        db.close()


def app():
    out, data = {}, Path(tempfile.mkdtemp(prefix="siq-win-"))
    checks = out["checks"] = {}
    child = None
    try:
        # 1. an older copy of your own data is upgraded, and nothing in it goes missing
        old = sorted((ROOT / "data" / "backups").glob("*.db"))
        if old:
            shutil.copyfile(old[0], data / "syllabusiq.db")
            (data / "library").mkdir()
            for pdf in (ROOT / "data" / "library").glob("*.pdf"):
                shutil.copyfile(pdf, data / "library" / pdf.name)
        before, versions = counts(data / "syllabusiq.db") if old else ({}, [])
        child, out["start_s"] = start(data)
        out["settings_version"] = call("GET", "/api/settings")[1]["version"]
        t = time.monotonic()
        while (text := call("GET", "/api/library")[1])["books"] and any(f.get("text", {}).get("status") in ("waiting", "working") for b in text["books"] for f in b["files"]) and time.monotonic() - t < 180:
            time.sleep(0.5)
        files = [f for b in text["books"] for f in b["files"]]
        out["books_read"] = [{"pages": f["pages"], "status": f["text"]["status"], "bad_pages": f["text"]["bad"], "sections": f["sections"]} for f in files]
        out["books_read_s"] = round(time.monotonic() - t, 1)
        out["server"] = server_facts()
        checks["only this laptop can reach it, and it reaches nothing else"] = bool(out["server"]["pid"]) and not out["server"]["connections_that_leave"] and all(x.startswith("127.0.0.1:") for x in out["server"]["listens_on"])

        # 2. something is written, the window is closed without warning, and it is still there
        note = call("POST", "/api/notes", {"kind": "note", "text": "Windows check: Ω ≤ λ₁ हिन्दी ಕನ್ನಡ"})[1]["id"]
        call("POST", "/api/draft", {"key": "windows-check", "text": "half an answer"})
        if files:
            call("POST", f"/api/read/{files[0]['id']}/moved", {"page": 7, "zoom": "page-width", "seconds": 1})
        twice = subprocess.run(["cmd", "/c", str(ROOT / "SyllabusIQ.bat"), "--port", str(PORT), "--data", str(data), "--no-browser"], capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
        checks["starting it twice opens the first one"] = "already running" in twice.stdout and twice.returncode == 0
        stop(child)
        child, out["restart_s"] = start(data)
        checks["a note survives closing the window"] = any(n["id"] == note and "ಕನ್ನಡ" in n["text"] for n in call("GET", "/api/notes")[1]["notes"])
        if files:
            checks["the place in the book survives"] = call("GET", f"/api/read/{files[0]['id']}")[1]["page"] == 7
            checks["a page of the PDF can be opened"] = call("GET", f"/files/{files[0]['id']}.pdf", timeout=60)[0] == 200

        # 3. backup and restore, with Windows holding files open
        made = call("POST", "/api/backups", {})[1]["name"]
        call("DELETE", f"/api/notes/{note}", {})
        status, _ = call("POST", "/api/backups/restore", {"name": made}, timeout=60)
        checks["a backup brings a deleted note back"] = status == 200 and any(n["id"] == note for n in call("GET", "/api/notes")[1]["notes"])
        call("DELETE", f"/api/notes/{note}", {})
        stop(child)
        child = None
        after, now = counts(data / "syllabusiq.db")
        out["database"] = {"from_version": versions, "to_version": now, "rows_before": before, "rows_after": after}
        steps = len(list((APP / "syllabusiq" / "migrations").glob("*.sql")))
        checks["the database was upgraded"] = now == list(range(1, steps + 1))
        checks["no row of yours was lost"] = all(after.get(k, 0) >= v for k, v in before.items())
        checks["a copy was kept before the upgrade"] = versions == now or any("before-update" in p.name for p in (data / "backups").glob("*.db"))

        # 4. without Ollama
        child, _ = start(data, "--ollama-port", "1")
        ai = call("GET", "/api/ai")[1]
        status, refused = call("POST", "/api/ask", {"mode": "explain", "question": "anything"})
        checks["without the AI, it says so"] = ai["state"] == "off" and status == 400 and bool(refused.get("error"))
        checks["without the AI, search and reading work"] = not files or call("GET", "/api/find?q=the+and+salt+matrix")[0] == 200 and call("GET", "/api/today")[0] == 200

        # 5. deleting everything
        status, _ = call("POST", "/api/delete-everything", {"confirm": "DELETE"}, timeout=60)
        checks["everything can be deleted on Windows"] = status == 200 and not list((data / "library").glob("*.pdf"))
    finally:
        if child:
            stop(child)
        for _ in range(10):
            shutil.rmtree(data, ignore_errors=True)
            if not data.exists():
                break
            time.sleep(0.5)
    checks["nothing is left behind"] = not data.exists()
    out["ok"] = all(checks.values())
    return out


# ---------------------------------------------------------------- the real model
def exam(where=APP, *more):
    target = Path(tempfile.gettempdir()) / f"siq-exam-{os.getpid()}.json"
    target.unlink(missing_ok=True)
    r = subprocess.run([sys.executable, "-m", "syllabusiq.aicheck", "--out", str(target), *more], cwd=where, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if not target.is_file():
        return {"ok": False, "said": r.stdout[-1500:]}
    report = json.loads(target.read_text("utf-8"))
    target.unlink()
    for x in report["results"]:
        if not x["ok"] or x["strict"]:
            say(f"   look at: {x['part']}: {x['name']}: {'; '.join(x['why'] + x['strict'])[:150]}")
    say(f"   {report['passed']} of {report['of']}; first exam {report['first_exam']['passed']} of {report['first_exam']['of']}; held out {report['held_out']['passed']} of {report['held_out']['of']}")
    return report | {"ok": True}


def course():
    """Reads the real course from its website, the way the button does."""
    r = subprocess.run([sys.executable, str(APP / "courseworker" / "fetch_course.py"), "llm-from-zero"], capture_output=True, env=ENV, timeout=200)
    got = json.loads(r.stdout.decode("utf-8"))
    return {"ok": not got.get("error"), "error_said": got.get("error"), "version": got.get("version"), **{k: len(got.get(k, [])) for k in ("lessons", "exercises", "topics", "papers")}}


def book():
    r = subprocess.run([sys.executable, str(APP / "tools" / "check_book.py"), "--out", str(REPORTS)], env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    lines = r.stdout.strip().splitlines()
    return {"ok": r.returncode == 0, "said": lines[-60:]}


def facts():
    class Status(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("total", "free", "a", "b", "c", "d", "e")]
    s = Status()
    s.size = ctypes.sizeof(s)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    try:
        import pymupdf
        reader = "PyMuPDF " + pymupdf.__version__
    except ImportError:
        reader = "no PyMuPDF"
    gpu = shutil.which("nvidia-smi")
    card = subprocess.run([gpu, "--query-gpu=name,memory.used,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip() if gpu else "not seen"
    return {"windows": platform.platform(), "python": sys.version.split()[0], "reader": reader, "ram_mb": round(s.total / 1e6), "free_mb": round(s.free / 1e6), "gpu": card}


def main(wanted) -> int:
    if os.name != "nt":
        print("This check is for Windows. A result from anywhere else would not be a Windows result.")
        return 2
    REPORTS.mkdir(parents=True, exist_ok=True)
    target = REPORTS / f"{datetime.now():%Y-%m-%d_%H%M%S}.json"
    plan = ROOT / "private" / "check_plan.json"           # which stages to run, when the file was double-clicked
    if not wanted and plan.is_file():
        wanted = json.loads(plan.read_text("utf-8"))
    wanted = wanted or list(STAGES)
    run = {"tests": tests, "app": app, "course": course, "exam": exam, "old-exam": lambda: exam(ROOT / "private" / "exam_030"), "cpu": lambda: exam(APP, "--device", "cpu", "--only", "Says when"), "book": book}
    report = {"facts": facts(), "stages": []}
    say(f"Windows check: {', '.join(wanted)}. {report['facts']}")
    for name in wanted:
        if name not in run:
            print("Unknown stage:", name)
            return 2
        say(f"{name} …")
        began = time.monotonic()
        try:
            result = run[name]()
        except Exception as e:
            result = {"ok": False, "error": f"{type(e).__name__}: {e}", "at": traceback.format_exc()[-1500:]}
        report["stages"].append({"stage": name, "took_s": round(time.monotonic() - began, 1)} | result)
        target.write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
        say(f"{name}: {'good' if result.get('ok') else 'LOOK AT THIS'}")
    report["finished"] = True
    target.write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    say(f"Finished. The report is {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
