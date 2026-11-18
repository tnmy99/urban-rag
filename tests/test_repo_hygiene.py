"""Repository hygiene: the 1000-line cap holds for every tracked source file."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_no_source_file_reaches_1000_lines():
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "check_lines.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
