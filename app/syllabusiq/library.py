"""Your books: importing PDFs, their sections and page numbers. Knows nothing about progress."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path

from .store import Store, now

WORKER = Path(__file__).resolve().parents[1] / "pdfworker" / "pdfinfo.py"
MAX_PDF = 500 * 1024 * 1024
WORKER_SECONDS = 90


class Refused(ValueError):
    """Something the student can fix. The message is shown as it is."""


def read_pdf(path: Path) -> dict:
    flags = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    try:
        done = subprocess.run([sys.executable, str(WORKER), str(path)], capture_output=True, timeout=WORKER_SECONDS, **flags)
        info = json.loads(done.stdout.decode("utf-8"))
    except subprocess.TimeoutExpired:
        raise Refused("Reading this PDF took too long, so it was not added.") from None
    except ValueError:
        raise Refused("This PDF could not be read. It may be damaged.") from None
    if info.get("error") == "locked":
        raise Refused("This PDF needs a password. Save a copy without one, then add that.")
    if info.get("error") == "unreadable":
        raise Refused("This PDF could not be read. It may be damaged.")
    return info


def receive(store: Store, stream, length: int) -> tuple:
    """Copy an upload to disk while hashing it. Returns (temporary path, sha256)."""
    if length <= 0:
        raise Refused("The file is empty.")
    if length > MAX_PDF:
        raise Refused("The file is larger than 500 MB.")
    part = store.incoming / f"{uuid.uuid4().hex}.part"
    digest, left, first = hashlib.sha256(), length, b""
    try:
        with open(part, "wb") as out:
            while left:
                chunk = stream.read(min(1 << 20, left))
                if not chunk:
                    raise Refused("The upload stopped before the end.")
                if not first:
                    first = chunk[:1024]
                digest.update(chunk)
                out.write(chunk)
                left -= len(chunk)
        if b"%PDF-" not in first:
            raise Refused("This is not a PDF. For anything else, use “Add without a file”.")
    except BaseException:
        part.unlink(missing_ok=True)
        raise
    return part, digest.hexdigest()


def add_pdf(store: Store, part: Path, sha: str, name: str, subject_id: int) -> dict:
    """Called with the store unlocked: reading the PDF can take seconds."""
    try:
        with store.lock:
            old = store.one("SELECT book_id FROM files WHERE id = ?", sha)
            if old:
                with store.write():
                    _shelve(store, old["book_id"], subject_id)
                if not (store.library / f"{sha}.pdf").is_file():      # it had gone missing
                    os.replace(part, store.library / f"{sha}.pdf")
                return {"book_id": old["book_id"], "file_id": sha, "already": True}
        info = read_pdf(part)
        with store.lock, store.write():
            if not store.one("SELECT 1 AS x FROM subjects WHERE id = ?", subject_id):
                raise Refused("Choose a subject first.")
            title = info.get("title") or re.sub(r"[_\s]+", " ", Path(name).stem).strip() or "Untitled"
            book = store.run("INSERT INTO books (title, kind, created_at) VALUES (?, 'book', ?)", title[:300], now()).lastrowid
            labels = info.get("labels")
            pages = info.get("pages")
            store.run("INSERT INTO files (id, book_id, original_name, bytes, pages, labels, text_layer, added_at) VALUES (?,?,?,?,?,?,?,?)",
                      sha, book, name[:300], part.stat().st_size, pages,
                      json.dumps(labels) if labels and len(labels) == pages else None,
                      {True: "yes", False: "scan"}.get(info.get("text"), "unknown"), now())
            for n, (level, heading, first, last) in enumerate(with_ends(info.get("toc") or [], pages)):
                store.run("INSERT INTO sections (file_id, position, level, title, first_page, last_page) VALUES (?,?,?,?,?,?)",
                          sha, n, level, heading, first, last)
            _shelve(store, book, subject_id)
            os.replace(part, store.library / f"{sha}.pdf")
        return {"book_id": book, "file_id": sha, "already": False, "no_reader": info.get("error") == "no_reader"}
    finally:
        part.unlink(missing_ok=True)


def with_ends(toc, pages) -> list:
    """A section ends where the next one at the same level or above begins."""
    rows = [(lv, title, p) for lv, title, p in toc if title and (pages is None or 1 <= p <= pages)]
    found = []
    for i, (level, title, first) in enumerate(rows):
        after = next((p for lv, _, p in rows[i + 1:] if lv <= level), None)
        last = after if after is not None else pages or first
        found.append((level, title, first, max(first, last)))
    return found


def _shelve(store, book, subject):
    role = "supplementary" if store.one("SELECT 1 AS x FROM shelves WHERE subject_id = ?", subject) else "primary"
    store.run("INSERT OR IGNORE INTO shelves VALUES (?, ?, ?)", book, subject, role)


def printed(file: dict, page: int) -> str | None:
    """The number printed on a page, if known."""
    if file.get("label_offset"):
        n = page - file["label_offset"] + 1
        return str(n) if n >= 1 else None
    labels = json.loads(file["labels"]) if file.get("labels") else None
    return labels[page - 1] if labels and page <= len(labels) else None


def place(file: dict, first: int, last: int) -> str:
    a, b = printed(file, first), printed(file, last)
    pdf = f"PDF {first}" if first == last else f"PDF {first}–{last}"
    if a and b:
        return (f"p. {a}" if a == b else f"pp. {a}–{b}") + f" ({pdf})"
    return pdf
