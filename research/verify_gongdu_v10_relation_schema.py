#!/usr/bin/env python3
"""Validate normalized Agent/Patient fields for V10 B-C-T relation rows."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAW = BASE / "GONGDU-V10-THREE-NODE-DIRECTED-RELATIONS-R1.csv"
NORMAL = BASE / "GONGDU-V10-THREE-NODE-RELATION-SCHEMA-R1.csv"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def endpoints(relation: str, left: str, right: str) -> tuple[str, str, str]:
    if relation == "同":
        return "", "", "同类／无有向施受者"
    mapping = {
        f"{left}克{right}": (left, right),
        f"{right}克{left}": (right, left),
        f"{left}生{right}": (left, right),
        f"{right}生{left}": (right, left),
    }
    assert relation in mapping, relation
    agent, patient = mapping[relation]
    return agent, patient, "原文／五行关系可定向"


def verify() -> None:
    raw = read(RAW)
    normalized = read(NORMAL)
    assert len(raw) == len(normalized) == 18
    assert [r["条目"] for r in raw] == [r["条目"] for r in normalized]

    for src, dst in zip(raw, normalized):
        assert src["C相对B有向关系"] == dst["C-B关系"]
        assert src["C相对T有向关系"] == dst["C-T关系"]
        cb = endpoints(dst["C-B关系"], "C", "B")
        ct = endpoints(dst["C-T关系"], "C", "T")
        assert (dst["C-B施事者Agent"], dst["C-B受事者Patient"], dst["C-B方向状态"]) == cb
        assert (dst["C-T施事者Agent"], dst["C-T受事者Patient"], dst["C-T方向状态"]) == ct
        assert dst["参照对象I"].startswith("无固定")
        assert dst["解析行范围"] == src["解析行范围"]

    print("PASS: all 18 V10 rows preserve both directed edges and Agent/Patient.")
    print("      same-element relations remain undirected; I is not invented.")


if __name__ == "__main__":
    verify()
