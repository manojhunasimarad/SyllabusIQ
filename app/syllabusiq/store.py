"""SQLite storage: opening, migrations, backups, restore and complete deletion."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

MIGRATIONS = Path(__file__).parent / "migrations"
KEEP_BACKUPS = 7


class StoreError(RuntimeError):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    """One connection, used by one request at a time."""

    def __init__(self, folder: Path, migrations: Path = MIGRATIONS):
        self.folder = Path(folder)
        self.library = self.folder / "library"
        self.backups = self.folder / "backups"
        self.incoming = self.folder / "incoming"
        self.path = self.folder / "syllabusiq.db"
        self.migrations = migrations
        self.lock = threading.RLock()
        self._open()

    def _open(self):
        for f in (self.library, self.backups, self.incoming):
            f.mkdir(parents=True, exist_ok=True)
        for left in self.incoming.glob("*.part"):          # an import that was cut off
            left.unlink(missing_ok=True)
        self.db = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA journal_mode = WAL")
        self.db.execute("PRAGMA synchronous = FULL")
        self.db.execute("PRAGMA busy_timeout = 5000")
        try:
            self.migrate()
        except BaseException:
            self.db.close()                                # Windows will not let anyone touch an open file
            raise

    # ------------------------------------------------------------ migrations
    def migrate(self):
        self.db.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, checksum TEXT NOT NULL, at TEXT NOT NULL)")
        done = {r["version"]: r["checksum"] for r in self.db.execute("SELECT version, checksum FROM schema_version")}
        steps = []
        for path in sorted(self.migrations.glob("[0-9][0-9][0-9][0-9]_*.sql")):
            text = path.read_text("utf-8").replace("\r\n", "\n")
            steps.append((int(path.name[:4]), hashlib.sha256(text.encode()).hexdigest(), text))
        known = {v for v, *_ in steps}
        if set(done) - known:
            raise StoreError("This database was made by a newer version of SyllabusIQ. Nothing was changed.")
        for version, checksum, _ in steps:
            if version in done and done[version] != checksum:
                raise StoreError(f"Migration {version} was edited after it was used. Nothing was changed.")
        waiting = [s for s in steps if s[0] not in done]
        if waiting and done:
            self.backup("before-update")
        for version, checksum, text in waiting:
            try:
                self.db.executescript("BEGIN;\n" + text + f"\nINSERT INTO schema_version VALUES ({version}, '{checksum}', '{now()}');\nCOMMIT;")
            except sqlite3.Error as e:
                if self.db.in_transaction:
                    self.db.execute("ROLLBACK")
                raise StoreError(f"Migration {version} failed and was undone ({type(e).__name__}).") from None

    # ------------------------------------------------------------ reading and writing
    def all(self, sql, *args):
        return [dict(r) for r in self.db.execute(sql, args)]

    def one(self, sql, *args):
        r = self.db.execute(sql, args).fetchone()
        return dict(r) if r else None

    def run(self, sql, *args):
        return self.db.execute(sql, args)

    def write(self):
        return _Write(self)

    def setting(self, key, default=None):
        r = self.one("SELECT value FROM settings WHERE key = ?", key)
        return r["value"] if r else default

    def set(self, key, value):
        self.run("INSERT INTO settings VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", key, str(value))

    # ------------------------------------------------------------ backups
    def backup(self, why="daily") -> Path:
        self.backups.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S_%f")
        target = self.backups / f"{stamp}_{why}.db"
        part = target.with_suffix(".part")
        copy = sqlite3.connect(part)
        try:
            self.db.backup(copy)
            copy.execute("PRAGMA journal_mode = DELETE")
            if copy.execute("SELECT 1 FROM sqlite_master WHERE name = 'pages'").fetchone():
                # Page text can be read from the PDFs again, so seven backups need not hold seven copies of your books.
                copy.executescript("DELETE FROM pieces; DELETE FROM pages; UPDATE file_text SET status = 'waiting', pages_done = 0, pages_bad = 0; VACUUM;")
        finally:
            copy.close()
        self._verify(part)
        os.replace(part, target)
        for old in self.list_backups()[KEEP_BACKUPS:]:
            (self.backups / old["name"]).unlink(missing_ok=True)
        return target

    def daily_backup(self):
        today = datetime.now().strftime("%Y-%m-%d")
        if not any(b["name"].startswith(today) for b in self.list_backups()):
            self.backup()

    def list_backups(self) -> list:
        return [{"name": p.name, "bytes": p.stat().st_size} for p in sorted(self.backups.glob("*.db"), reverse=True)]

    @staticmethod
    def _verify(path: Path):
        db = sqlite3.connect(path)
        try:
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok" or db.execute("PRAGMA foreign_key_check").fetchone():
                raise StoreError("The backup is damaged. Your current data was not changed.")
            db.execute("SELECT count(*) FROM attempts").fetchone()
            db.execute("SELECT count(*) FROM schema_version").fetchone()
        except sqlite3.DatabaseError:
            raise StoreError("This file is not a SyllabusIQ backup. Your current data was not changed.") from None
        finally:
            db.close()

    def restore(self, name: str):
        """Replace the database with a backup, after saving the current one."""
        if not re.fullmatch(r"[\w.-]+\.db", name) or not (self.backups / name).is_file():
            raise StoreError("There is no backup with that name.")
        source_path = self.backups / name
        self._verify(source_path)
        trial = self.incoming / "restore.part"
        shutil.copyfile(source_path, trial)               # the chosen file may be the oldest, and about to be removed
        try:
            self.backup("before-restore")
            source = sqlite3.connect(trial)
            try:
                source.backup(self.db)
            finally:
                source.close()
        finally:
            trial.unlink(missing_ok=True)
        self.db.execute("PRAGMA journal_mode = WAL")
        self.migrate()

    def delete_everything(self):
        """Remove the database, its side files, the library, all backups and temporary files."""
        self.db.close()
        for f in (self.library, self.backups, self.incoming):
            shutil.rmtree(f, ignore_errors=False)
        for suffix in ("", "-wal", "-shm", "-journal"):
            Path(str(self.path) + suffix).unlink(missing_ok=True)
        self._open()

    def close(self):
        self.db.close()


class _Write:
    def __init__(self, store):
        self.store = store

    def __enter__(self):
        self.store.db.execute("BEGIN IMMEDIATE")
        return self.store

    def __exit__(self, kind, *_):
        self.store.db.execute("ROLLBACK" if kind else "COMMIT")
        return False
