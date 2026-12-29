"""Local page journal for offline rendering. Never stores a continuation cursor or budget token."""

import asyncio
import hashlib
import hmac
import json
import os
from pathlib import Path

from core.export_receipt import export_window
from core.models import ExportRequest, SearchPage


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _binding(job_id, request, budget_id):
    return _digest([job_id, request.model_dump(mode="json"), budget_id])


def journal_path(root: Path, job_id: str) -> Path:
    return root / f".local-{job_id}.pages"


class PageJournal:
    def __init__(self, root, job_id, request, budget_id):
        self.path = journal_path(root, job_id)
        self.binding = _binding(job_id, request, budget_id)
        self.digest = hashlib.sha256()
        self.rows = self.pages = 0

    def __enter__(self):
        self.file = os.fdopen(os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb")
        return self

    def __exit__(self, *args):
        self.file.close()

    def append(self, page):
        block = page.model_dump_json(include={"fields", "records"}).encode() + b"\n"
        self.file.write(block)
        self.file.flush()
        os.fsync(self.file.fileno())
        self.digest.update(block)
        self.rows += len(page.records)
        self.pages += 1

    def snapshot(self):
        return {"rows": self.rows, "pages": self.pages, "sha256": self.digest.hexdigest(),
                "binding": self.binding, "sealed": False}


def validate_checkpoint(job, budget_id, budgets):
    state = (job["result"] or {}).get("checkpoint")
    if job["kind"] != "export" or job["status"] not in ("failed", "cancelled", "running") or not state or not state["sealed"]:
        raise ValueError("No complete local checkpoint. Partial input cannot be published.")
    request = ExportRequest.model_validate(job["payload"])
    if not request.local_checkpoint or not hmac.compare_digest(state["binding"], _binding(job["id"], request, budget_id)):
        raise ValueError("Original export settings and budget must match")
    if state["rows"] > export_window(request.search)["row_ceiling"] or state["pages"] > request.search.max_pages:
        raise ValueError("Checkpoint exceeds original export limits")
    if budget_id is not None:
        # No new reservations. Other jobs can have spent more of the same shared budget.
        now = budgets.remaining(budget_id)
        before = state["usage"].get("budget_remaining")
        if not before or any(now[key] > before[key] for key in ("pages", "records")):
            raise ValueError("Original budget cannot be verified")
    return request, state


async def replay(path, state):
    """Validate the exact bytes read by the renderer before it can publish anything."""
    if path.is_symlink() or not path.is_file():
        raise ValueError("Local checkpoint is missing or already restored")
    digest = hashlib.sha256()
    rows = pages = 0
    with os.fdopen(os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)), "rb") as stream:
        for block in stream:
            digest.update(block)
            try:
                page = SearchPage(query="", **json.loads(block))
            except (TypeError, ValueError):
                raise ValueError("Invalid checkpoint data") from None
            pages += 1
            rows += len(page.records)
            if rows > state["rows"] or pages > state["pages"]:
                raise ValueError("Unexpected checkpoint rows or pages")
            yield page
            await asyncio.sleep(0)
    if rows != state["rows"] or pages != state["pages"] or digest.hexdigest() != state["sha256"]:
        raise ValueError("Checkpoint count or SHA-256 mismatch")
