"""Count duplicate keys in local exports without emitting rows or modifying files."""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

KEY = ("host", "ip", "port", "protocol")


class ExportAudit:
    """A temporary on-disk index stores digests only, bounded in memory by SQLite."""

    def __init__(self):
        self.db = sqlite3.connect("")
        self.db.execute("CREATE TABLE seen (digest BLOB PRIMARY KEY) WITHOUT ROWID")
        self.rows = self.incomplete = self.unique = 0

    def close(self):
        self.db.close()

    def add(self, row: dict) -> bool:
        """True only for the first occurrence of a complete key."""
        self.rows += 1
        parts = []
        for name in KEY:
            value = row.get(name)
            if type(value) not in (str, int) or not str(value).strip():
                self.incomplete += 1
                return False
            text = str(value).strip()
            # Preserve path and query case. Changing those could merge distinct records.
            if name == "host":
                text = re.sub(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*://)?[^/?#]*",
                              lambda m: m[0].lower(), text, count=1)
            parts.append(text.lower() if name in ("protocol", "ip") else text)
        digest = hashlib.sha256(json.dumps(parts, ensure_ascii=True).encode()).digest()
        inserted = self.db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (digest,)).rowcount
        self.unique += inserted
        return bool(inserted)

    def summary(self):
        return {"key": list(KEY), "rows": self.rows, "unique_keys": self.unique,
                "duplicate_rows": self.rows - self.incomplete - self.unique,
                "incomplete_key_rows": self.incomplete}


def audit_files(paths, reported_total=None):
    if reported_total is not None and reported_total < 0:
        raise ValueError("Reported total cannot be negative")
    with closing(ExportAudit()) as audit:
        for number, path in enumerate(paths, 1):
            suffix = path.suffix.lower()
            if suffix not in (".jsonl", ".csv"):
                raise ValueError("Expected JSONL or CSV")
            with path.open(encoding="utf-8-sig", newline="") as handle:
                if suffix == ".csv":
                    rows = csv.DictReader(handle, strict=True)
                    headers = rows.fieldnames or []
                    if len(set(headers)) != len(headers):
                        raise ValueError(f"File {number}: duplicate CSV headers")
                    for row in rows:
                        if None in row:
                            raise ValueError(f"File {number}, line {rows.line_num}: extra CSV fields")
                        audit.add(row)
                else:
                    for line, raw in enumerate(handle, 1):
                        if not raw.strip():
                            continue
                        try:
                            record = json.loads(raw)
                        except json.JSONDecodeError:
                            raise ValueError(f"File {number}, line {line}: invalid JSON") from None
                        if not isinstance(record, dict):
                            raise ValueError(f"File {number}, line {line}: expected a JSON object")
                        audit.add(record)
        result = audit.summary()
    result["reported_total"] = reported_total
    result["total_minus_unique_keys"] = (
        reported_total - result["unique_keys"]
        if reported_total is not None and not result["incomplete_key_rows"] else None
    )
    result["note"] = "A difference in counts does not establish missing records or a consistent snapshot."
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--reported-total", type=int)
    args = parser.parse_args()
    try:
        print(json.dumps(audit_files(args.files, args.reported_total), indent=2))
    except (OSError, ValueError, csv.Error, sqlite3.Error) as exc:
        parser.error(str(exc))
