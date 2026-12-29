"""Refresh only pre-existing managed Skill copies. Never register a host or change MCP configuration."""

import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.integrations import HOSTS, _MARKER, _asset_root, _paths, _skill_hashes, integration_status
from core.version import VERSION


def _read_marker(path):
    if path.is_symlink() or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _replace(source, destination, marker, expected):
    # Keep the backup outside the discovered Skill directory, including the old release marker.
    with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=".fofamap-backup-", suffix=".zip", delete=False) as handle:
        backup = Path(handle.name)
        with zipfile.ZipFile(handle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(destination.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(destination))
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".fofamap-sync-") as folder:
        staged = Path(folder) / "new"
        previous = Path(folder) / "previous"
        shutil.copytree(source, staged)
        (staged / _MARKER).write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
        if _skill_hashes(staged) != expected:
            raise RuntimeError("Staged Skill SHA-256 mismatch")
        destination.rename(previous)
        try:
            staged.rename(destination)
            if _skill_hashes(destination) != expected or _read_marker(destination / _MARKER) != marker:
                raise RuntimeError("Installed Skill version or SHA-256 mismatch")
        except BaseException:
            if destination.exists() and not staged.exists():
                destination.rename(staged)
            previous.rename(destination)
            raise
    return backup


def sync_installed(root, *, home=None, local_only=False):
    home = (home or Path.home()).resolve()
    root = root.resolve()
    source = _asset_root() / "skills/fofamap"
    if f"FofaMap {VERSION} " not in (source / "SKILL.md").read_text(encoding="utf-8"):
        raise RuntimeError("Bundled Skill version mismatch")
    if any(path.is_symlink() for path in source.rglob("*")):
        raise RuntimeError("Bundled Skill contains a symbolic link")
    expected = _skill_hashes(source)
    visited = set()
    for scope in (("project",) if local_only else ("user", "project")):
        base = root if scope == "project" else home
        for host in HOSTS:
            config, skill = _paths(host.id, scope, root, home)
            parent = skill or config
            if not parent or not parent.is_relative_to(base):
                continue
            destination = skill or parent / "skills/fofamap"
            if destination in visited or not destination.is_dir():
                continue
            visited.add(destination)
            label = f"{host.id}/{scope}"
            if destination.resolve() != destination or any(p.is_symlink() for p in destination.rglob("*")):
                print(f"Skill {label}: skipped linked path")
                continue
            owner = _read_marker(parent / _MARKER)
            kind = "skill" if skill else "plugin"
            if owner.get("managed_by") != "fofamap" or owner.get("kind") != kind:
                continue
            marker = _read_marker(destination / _MARKER)
            if (destination / _MARKER).exists() and (marker.get("managed_by") != "fofamap" or marker.get("kind") != "skill"):
                continue
            state = integration_status(host.id, scope=scope, root=root, home=home)
            if state["ok"]:
                print(f"Skill {label}: verified {VERSION}, {len(expected)} SHA-256 checks")
                continue
            version = state["installed_version"]
            parts = str(version).split(".")
            if len(parts) != 3 or not all(p.isdecimal() for p in parts) or tuple(map(int, parts)) > tuple(map(int, VERSION.split("."))):
                print(f"Skill {label}: skipped unknown or newer version")
                continue
            if state["extra"] or marker.get("origin") == "import" or any(
                p.name.startswith(".") and p.name != _MARKER for p in destination.rglob("*")
            ):
                print(f"Skill {label}: skipped custom files, review manually")
                continue
            marker.update(managed_by="fofamap", kind="skill", version=VERSION)
            backup = _replace(source, destination, marker, expected)
            print(f"Skill {label}: verified {VERSION}, {len(expected)} SHA-256 checks, backup {backup}")


if __name__ == "__main__":
    sync_installed(Path(__file__).resolve().parents[1], local_only="--local-only" in sys.argv)
