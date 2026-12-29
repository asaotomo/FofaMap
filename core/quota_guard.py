"""Optional MCP spending limits. Never store queries or account data."""

import hashlib
import secrets
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path
from threading import Lock


class BudgetStop(ValueError):
    """The caller must stop, including on expired or unknown handles."""


class QuotaGuard:
    def __init__(self, *, ttl=3600, capacity=1024, clock=time.monotonic):
        self._limits: dict[str, tuple[float, int, int]] = {}
        self._lock = Lock()
        self._clock, self._ttl, self._capacity = clock, ttl, capacity

    def issue(self, pages: int, records: int) -> str:
        if min(pages, records) < 1:
            raise ValueError("Budget limits must be positive.")
        with self._lock:
            now = self._clock()
            self._limits = {k: v for k, v in self._limits.items() if v[0] > now}
            if len(self._limits) >= self._capacity:
                raise BudgetStop("Budget capacity reached. Stop and review active budgets.")
            handle = secrets.token_urlsafe(24)
            self._limits[handle] = (now + self._ttl, pages, records)
            return handle

    def _lookup(self, handle):
        entry = self._limits.get(handle)
        if not entry or entry[0] <= self._clock():
            raise BudgetStop("Unknown or expired budget. Stop and reconcile prior usage.")
        return entry

    def remaining(self, handle: str) -> dict[str, int]:
        with self._lock:
            _, pages, records = self._lookup(handle)
            return {"pages": pages, "records": records}

    def debit(self, handle: str, size: int) -> None:
        # Prepay requested capacity, even for errors, timeouts or empty pages.
        with self._lock:
            expiry, pages, records = self._lookup(handle)
            if size < 1 or pages < 1 or size > records:
                raise BudgetStop(f"Budget insufficient. Remaining pages={pages}, records={records}. Stop.")
            self._limits[handle] = (expiry, pages - 1, records - size)


class SQLiteQuotaGuard:
    """Shared limits across processes. Store only handle digests, expiration and counters."""

    def __init__(self, path, *, ttl=3600, capacity=1024, clock=time.time):
        self.path = Path(path)
        self._clock, self._ttl, self._capacity = clock, ttl, capacity

    @contextmanager
    def _transaction(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self.path, timeout=2)) as db, db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("""CREATE TABLE IF NOT EXISTS quota_limits (
                    digest BLOB PRIMARY KEY, expires REAL NOT NULL,
                    pages INTEGER NOT NULL CHECK (pages >= 0),
                    records INTEGER NOT NULL CHECK (records >= 0))""")
                yield db
        except (OSError, sqlite3.Error) as exc:
            raise BudgetStop("Budget storage unavailable. Stop and reconcile usage.") from exc

    @staticmethod
    def _digest(handle):
        return hashlib.sha256(handle.encode()).digest()

    def issue(self, pages: int, records: int) -> str:
        if min(pages, records) < 1:
            raise ValueError("Budget limits must be positive.")
        with self._transaction() as db:
            now = self._clock()
            db.execute("DELETE FROM quota_limits WHERE expires <= ?", (now,))
            if db.execute("SELECT COUNT(*) FROM quota_limits").fetchone()[0] >= self._capacity:
                raise BudgetStop("Budget capacity reached. Stop and review active budgets.")
            handle = secrets.token_urlsafe(24)
            db.execute("INSERT INTO quota_limits VALUES (?,?,?,?)",
                       (self._digest(handle), now + self._ttl, pages, records))
        return handle

    def _lookup(self, db, handle):
        row = db.execute("SELECT pages,records FROM quota_limits WHERE digest=? AND expires>?",
                         (self._digest(handle), self._clock())).fetchone()
        if row is None:
            raise BudgetStop("Unknown or expired budget. Stop and reconcile prior usage.")
        return row

    def remaining(self, handle: str) -> dict[str, int]:
        with self._transaction() as db:
            pages, records = self._lookup(db, handle)
            return {"pages": pages, "records": records}

    def debit(self, handle: str, size: int) -> None:
        with self._transaction() as db:
            pages, records = self._lookup(db, handle)
            if size < 1 or pages < 1 or size > records:
                raise BudgetStop(f"Budget insufficient. Remaining pages={pages}, records={records}. Stop.")
            db.execute("UPDATE quota_limits SET pages=pages-1, records=records-? WHERE digest=?",
                       (size, self._digest(handle)))
