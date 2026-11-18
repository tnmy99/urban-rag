"""The committed page manifest is the corpus contract; assert it stays intact."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METADATA = ROOT / "data" / "embeddings" / "metadata.json"


def load_rows() -> list[dict]:
    return json.loads(METADATA.read_text(encoding="utf-8"))


def test_manifest_has_the_738_embedded_pages():
    rows = load_rows()
    assert len(rows) == 738
    counts = Counter(row["source"] for row in rows)
    assert counts == {
        "urdpfi_vol1.pdf": 447,
        "urdpfi_vol2.pdf": 250,
        "swm_2016.pdf": 41,
    }


def test_every_row_points_at_a_real_page():
    for row in load_rows():
        assert set(row) == {"source", "page", "total_pages"}
        assert 1 <= row["page"] <= row["total_pages"]
