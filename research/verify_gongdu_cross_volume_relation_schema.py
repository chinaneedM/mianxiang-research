#!/usr/bin/env python3
"""Validate the cross-volume relation-direction schema and its key boundaries."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA-R1.csv"


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 17

    modules = {r["卷次模块"] for r in rows}
    assert modules == {"卷八", "卷九", "卷十", "卷十二", "卷十三"}

    v8 = [r for r in rows if r["卷次模块"] == "卷八"]
    assert len(v8) == 3
    assert "H1较强" in v8[0]["参照对象I"]
    assert "未定" in v8[0]["方向状态"]
    assert v8[1]["参照对象I"] == "T"
    assert v8[2]["参照对象I"] == "T"

    v9 = [r for r in rows if r["卷次模块"] == "卷九"]
    assert len(v9) == 5
    assert all("非五行有向边" in r["方向状态"] for r in v9)

    v10 = [r for r in rows if r["卷次模块"] == "卷十"]
    assert len(v10) == 2
    assert all(r["参照对象I"] == "无“我”代词；以C为显式克制主体" for r in v10)

    v12 = [r for r in rows if r["卷次模块"] == "卷十二"]
    assert len(v12) == 5
    assert {r["关系层"] for r in v12} == {
        "形音关系—同", "形音关系—音生形", "形音关系—形克音",
        "形音关系—音克形", "形音关系—形生音"
    }

    v13 = [r for r in rows if r["卷次模块"] == "卷十三"]
    assert len(v13) == 2
    assert v13[0]["参照对象I"] == "F"
    assert v13[1]["参照对象I"] == "T"
    assert "第一步大吉、第二步大旺" in v13[1]["不可省略的限制"]

    print("PASS: 17 cross-volume relation entries across volumes 8, 9, 10, 12, 13.")
    print("      omitted subjects, explicit agents, and changing 'I' references are preserved.")


if __name__ == "__main__":
    verify()
