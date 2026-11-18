#!/usr/bin/env python3
"""Fail if any tracked source file reaches the 1000-line cap.

Tanmay's rule: no source file may reach 1000 lines. Split at a module
boundary before it gets there; this gate enforces the cap in CI and in the
pre-commit hook, because a prompt rule loses after 40 turns.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

CAP = 1000
SKIP_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".ruff_cache",
    ".mypy_cache",
    ".pytest_cache",
}
SKIP_SUFFIXES = {
    ".json",
    ".jsonl",
    ".csv",
    ".ipynb",
    ".lock",
    ".png",
    ".jpg",
    ".jpeg",
    ".pt",
    ".pdf",
    ".woff2",
    ".ttf",
}


def source_files(root: Path):
    """Tracked files when inside a git repo, else everything on disk."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True
        ).stdout
        names = [n for n in out.decode("utf-8", "replace").split("\0") if n]
    except (subprocess.CalledProcessError, FileNotFoundError):
        names = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()]

    for name in names:
        path = root / name
        if any(part in SKIP_DIRS for part in Path(name).parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES or not path.is_file():
            continue
        yield path


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    offenders = []
    for path in source_files(root):
        try:
            lines = sum(1 for _ in path.open("rb"))
        except OSError:
            continue
        if lines >= CAP:
            offenders.append((path.relative_to(root), lines))

    if offenders:
        print(f"FAIL: {len(offenders)} file(s) at or over the {CAP}-line cap:")
        for path, lines in sorted(offenders, key=lambda item: -item[1]):
            print(f"  {lines:>5}  {path}")
        print("Split at a module boundary, not at line 1000.")
        return 1

    print(f"OK: no file reaches {CAP} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
