#!/usr/bin/env python3
"""Download the embedding and page-image assets from the project's Drive folder.

The index is ~600 MB, so it lives outside git. Metadata stays in the repo as
the corpus contract; this script fetches the binaries and verifies them against it.

    uv pip install gdown        # or: pip install gdown
    python3 tools/fetch_assets.py          # fetch into ./data
    python3 tools/fetch_assets.py --check  # verify what is already on disk
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

FOLDER_ID = "1cAXUc5Yk24spGDQOxczJgCYYWd0ORlPx"
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXPECTED_FILES = {"embeddings.pt", "metadata.json"}
EXPECTED_PAGES = 738


def verify() -> list[str]:
    problems = []
    embeddings = DATA / "embeddings" / "embeddings.pt"
    metadata = DATA / "embeddings" / "metadata.json"
    images = DATA / "page_images"

    if not embeddings.is_file():
        problems.append(f"missing {embeddings.relative_to(ROOT)}")
    elif embeddings.stat().st_size < 500 * 1024 * 1024:
        problems.append(f"{embeddings.relative_to(ROOT)} is smaller than 500 MB")
    if not metadata.is_file():
        problems.append(f"missing {metadata.relative_to(ROOT)}")
    else:
        rows = json.loads(metadata.read_text(encoding="utf-8"))
        if len(rows) != EXPECTED_PAGES:
            problems.append(f"metadata has {len(rows)} rows, expected {EXPECTED_PAGES}")
    if not images.is_dir():
        problems.append(f"missing {images.relative_to(ROOT)}")
    else:
        found = len(list(images.glob("*.png")))
        if found != EXPECTED_PAGES:
            problems.append(f"{found} page images, expected {EXPECTED_PAGES}")
    return problems


def fetch() -> int:
    if shutil.which("gdown") is None:
        print("gdown is not installed. Install it with: uv pip install gdown")
        return 2
    DATA.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["gdown", "--folder", FOLDER_ID, "-O", str(DATA)],
        check=False,
    )
    if result.returncode != 0:
        return result.returncode
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify only, no download")
    args = parser.parse_args()

    if not args.check:
        code = fetch()
        if code != 0:
            return code

    problems = verify()
    if problems:
        print("assets are not ready:")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print("assets verified: embeddings.pt, metadata.json (738 rows), 738 page images")
    return 0


if __name__ == "__main__":
    sys.exit(main())
