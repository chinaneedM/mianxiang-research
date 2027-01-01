#!/usr/bin/env python3
"""Validate the predecessor voice crosswalk and witness separation."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    crosswalk = load("GONGDU-V12-PREDECESSOR-FIVE-TONE-CROSSWALK-R1.csv")
    clusters = load("GONGDU-VOICE-PREDECESSOR-TEXTUAL-CLUSTERS-R1.csv")
    candidates = load("GONGDU-PREDECESSOR-WITNESS-CANDIDATE-REGISTER-R1.csv")

    assert len(crosswalk) == 6
    assert len(clusters) == 4
    assert {r["五音"] for r in crosswalk[:5]} == {"宫土", "商金", "角木", "征火", "羽水"}

    ids = {r["source_id"] for r in clusters}
    assert ids == {"S-160", "S-319", "S-158", "S-406-TX"}
    assert "S-406-TX" in {r["source_id"] for r in candidates}
    assert "S-406" in {r["source_id"] for r in candidates}
    assert "S-319" in {r["source_id"] for r in candidates}
    assert "S-158" in {r["source_id"] for r in candidates}

    s160 = next(r for r in clusters if r["source_id"] == "S-160")
    s319 = next(r for r in clusters if r["source_id"] == "S-319")
    assert "与形相养相生者吉" in s160["shape_voice_relation_clause"]
    assert "与形相养相生者吉" in s319["shape_voice_relation_clause"]
    assert "未核" in next(r for r in clusters if r["source_id"] == "S-158")["evidence_status"]

    print("PASS: five-tone crosswalk and four-witness text cluster are structurally consistent.")
    print("      S-406 image and S-406-TX transcript remain separate; S-319/S-158 retained.")


if __name__ == "__main__":
    verify()
