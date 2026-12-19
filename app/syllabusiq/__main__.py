"""Start the app:  python -m syllabusiq  (run it from the app folder, or use SyllabusIQ.bat)"""
from __future__ import annotations

import argparse
import http.client
import sys
import threading
import webbrowser
from pathlib import Path

from . import __version__

PORT = 8765


def running(port) -> bool:
    """Is a copy of this app already on the port?"""
    try:
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
        c.request("GET", "/api/settings", headers={"X-SyllabusIQ": "1"})
        return c.getresponse().getheader("Server", "").strip() == "SyllabusIQ"
    except (OSError, http.client.HTTPException):
        return False


def main() -> int:
    if sys.version_info < (3, 10):
        print("SyllabusIQ needs Python 3.10 or newer.")
        return 1
    p = argparse.ArgumentParser(prog="syllabusiq", description="SyllabusIQ, a private study coach.")
    p.add_argument("--port", type=int, default=PORT)
    p.add_argument("--data", type=Path, default=Path(__file__).resolve().parents[2] / "data", help="where your books and answers are kept")
    p.add_argument("--ollama-port", type=int, default=11434, help="only if your Ollama listens on another port")
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args()
    address = f"http://127.0.0.1:{a.port}/"
    if a.port and running(a.port):
        print("SyllabusIQ is already running. Opening it.")
        if not a.no_browser:
            webbrowser.open(address)
        return 0

    from .localai import LocalAI
    from .server import Server
    from .service import Service
    from .store import Store, StoreError
    try:
        store = Store(a.data)
        server = Server(Service(store, ai=LocalAI(a.ollama_port), background=True), a.port)
    except StoreError as e:
        print(f"SyllabusIQ did not start. {e}")
        return 1
    except OSError:
        print(f"SyllabusIQ did not start. Port {a.port} is in use, or {a.data} cannot be written. Try:  --port 8777")
        return 1
    store.daily_backup()
    address = f"http://127.0.0.1:{server.server_port}/"
    print(f"SyllabusIQ {__version__} is running at {address}")
    print("Keep this window open while you study. Close it, or press Ctrl+C, to stop.", flush=True)
    if not a.no_browser:
        threading.Timer(0.5, webbrowser.open, [address]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped. Everything is saved.")
    finally:
        server.server_close()
        server.app.stop()
        store.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
