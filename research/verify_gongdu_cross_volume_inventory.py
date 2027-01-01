#!/usr/bin/env python3
"""Cross-volume inventory checks for the GCA-393–398 evidence tables.

This validates row counts, group counts, and selected source-anchor invariants.
It does not decide the meaning of the classical text or test real-world claims.
"""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(name: str, expected_rows: int) -> list[dict[str, str]]:
    rows = read(name)
    assert len(rows) == expected_rows, (name, len(rows), expected_rows)
    return rows


def verify() -> None:
    v13 = check("GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv", 125)
    v13_groups = Counter(r["形序"] for r in v13)
    assert len(v13_groups) == 25 and set(v13_groups.values()) == {5}

    v12 = check("GONGDU-VOICE-FORM-CLOSINGS-R1.csv", 50)
    v12_groups = Counter(r["条序"] for r in v12)
    assert len(v12_groups) == 10 and set(v12_groups.values()) == {5}

    v8 = check("GONGDU-SEASONAL-ORDERS-R1.csv", 5)
    assert {r["形"] for r in v8} == set("木火金水土")

    v8_subjects = check("GONGDU-V8-FIVE-FORMS-SUBJECT-ALTERNATIVES-R1.csv", 5)
    assert {r["形质"] for r in v8_subjects} == {"木形", "火形", "金形", "水形", "土形"}

    v10 = check("GONGDU-V10-SIX-FU-SEASON-R1.csv", 27)
    assert Counter(r["entry"][0] for r in v10) == {"D": 11, "L": 12, "T": 4}
    assert {r["entry"] for r in v10 if r["season_rule"] == "1"} == {"D8", "D9"}
    l4 = next(r for r in v10 if r["entry"] == "L4")
    assert l4["season_word"] == "秋水（譬喻）" and l4["season_rule"] == "0"

    v10_pairs = check("GONGDU-V10-SEASON-PAIR-R1.csv", 16)
    assert Counter(r["条号"] for r in v10_pairs) == {"D8": 4, "D9": 8, "C22": 4}
    assert {r["物理页"] for r in v10_pairs if r["条号"] == "C22"} == {"236–237"}

    cross = check("GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv", 39)
    assert {r["卷次"] for r in cross} == {"卷八", "卷十", "卷十二", "卷十三"}

    print("PASS: V8=5; V10=27 (D8/D9 seasonal only; L4 simile);")
    print("      V10 season pairs=16 (D8=4, D9=8, C22=4);")
    print("      V12=50; V13=125; cross-volume semantic matrix=39.")


if __name__ == "__main__":
    verify()
