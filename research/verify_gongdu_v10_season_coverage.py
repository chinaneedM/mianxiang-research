#!/usr/bin/env python3
"""Validate the seasonal-variable coverage of the 27 volume-10 disease entries.

This checks the project's transcription/index consistency only. It does not
validate the historical claims or substitute for page-image collation.
"""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
TABLE = BASE / "GONGDU-V10-SIX-FU-SEASON-R1.csv"
PAIR = BASE / "GONGDU-V10-SEASON-PAIR-R1.csv"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    rows = read(TABLE)
    assert len(rows) == 27, len(rows)
    assert sum(r["entry"].startswith("D") for r in rows) == 11
    assert sum(r["entry"].startswith("L") for r in rows) == 12
    assert sum(r["entry"].startswith("T") for r in rows) == 4

    seasonal = {r["entry"] for r in rows if r["season_rule"] == "1"}
    assert seasonal == {"D8", "D9"}, seasonal

    by_entry = {r["entry"]: r for r in rows}
    assert by_entry["L4"]["season_word"] == "秋水（譬喻）"
    assert by_entry["L4"]["season_rule"] == "0"
    assert by_entry["D6"]["season_word"] == "-"
    assert by_entry["D6"]["jue_reading"] == "肾绝"
    assert by_entry["D7"]["season_word"] == "-"
    assert by_entry["D7"]["jue_reading"] == "两绝"

    pairs = read(PAIR)
    assert {r["条号"] for r in pairs} == {"D8", "D9", "C22"}
    assert sum(r["条号"] == "D8" for r in pairs) == 6
    assert any(r["条号"] == "D8" and r["季名"] == "夏" and r["色对令"] == "生" for r in pairs)
    assert any(r["条号"] == "D8" and r["季名"] == "秋" and r["色对令"] == "受克" for r in pairs)
    assert sum(r["条号"] == "D9" for r in pairs) == 8
    assert {r["物理页"] for r in pairs if r["条号"] == "D8"} == {"245"}
    assert {r["物理页"] for r in pairs if r["条号"] == "D9"} == {"245"}
    assert sum(r["条号"] == "C22" for r in pairs) == 4
    assert {r["物理页"] for r in pairs if r["条号"] == "C22"} == {"236–237"}

    print("PASS: 27 entries; D8/D9 are the only explicit seasonal rules;")
    print("      L4 autumn-water is a simile; D6/D7 jue terms are not seasons.")
    print("      D8/D9/C22 relation-pair coverage is consistent.")


if __name__ == "__main__":
    verify()
