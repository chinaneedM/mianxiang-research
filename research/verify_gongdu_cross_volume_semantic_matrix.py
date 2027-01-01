#!/usr/bin/env python3
"""Validate the cross-volume relation matrix against the R1 direction schema."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv"


def load() -> list[dict[str, str]]:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    rows = load()
    assert len(rows) == 40
    counts = Counter(r["卷次"] for r in rows)
    assert counts == {"卷八": 20, "卷九": 1, "卷十": 4, "卷十二": 5, "卷十三": 10}

    v8_form = [r for r in rows if r["卷次"] == "卷八" and r["模型"] == "V8-F?T"]
    assert len(v8_form) == 10
    assert Counter(r["输出词"] for r in v8_form) == {"最忌令": 5, "次忌令": 5}
    assert all(r["施事者Agent"] == "未明写" and r["受事者Patient"] == "未明写" for r in v8_form)
    assert all(r["参照对象I"].startswith("F") for r in v8_form)
    assert [r["有向关系／原词"] for r in v8_form] == [
        "T克F（五行推算）", "T生F（五行推算）",
        "T克F（五行推算）", "T生F（五行推算）",
        "T克F（五行推算）", "T生F（五行推算）",
        "T克F（五行推算）", "T生F（五行推算）",
        "T克F（五行推算）", "T生F（五行推算）",
    ]

    v8_tc = [r for r in rows if r["卷次"] == "卷八" and r["模型"] == "V8-TC"]
    assert len(v8_tc) == 10
    assert sum(r["有向关系／原词"] == "T与C同" for r in v8_tc) == 5
    assert sum(r["有向关系／原词"] == "C克T" for r in v8_tc) == 5

    v9 = [r for r in rows if r["卷次"] == "卷九"]
    assert len(v9) == 1
    assert "非单一五行有向边" in v9[0]["方向状态"]
    assert v9[0]["施事者Agent"] == "不适用" and v9[0]["受事者Patient"] == "不适用"

    v9 = [r for r in rows if r["卷次"] == "卷九"]
    assert len(v9) == 5
    assert all(r["模型"] == "V9-COMPOSITE" and "非五行有向边" in r["方向状态"] for r in v9)
    assert {r["条目"] for r in v9} == {"形色合度", "声神合度", "神色合度", "神形合度", "声形合度"}

    v10 = [r for r in rows if r["卷次"] == "卷十"]
    assert len(v10) == 4
    unresolved = next(r for r in v10 if "相同相生" in r["有向关系／原词"])
    assert unresolved["施事者Agent"] == "未定"
    assert "未穷举" in unresolved["方向状态"]

    v12 = [r for r in rows if r["卷次"] == "卷十二"]
    assert len(v12) == 5
    assert {r["有向关系／原词"] for r in v12} == {"E与F同", "E生F", "F克E", "E克F", "F生E"}

    v13 = [r for r in rows if r["卷次"] == "卷十三"]
    assert len(v13) == 10
    first = [r for r in v13 if r["条目"] == "形质对时令"]
    second = [r for r in v13 if r["条目"] == "时令对气色"]
    assert len(first) == len(second) == 5
    assert all(r["参照对象I"] == "F" for r in first)
    assert all(r["参照对象I"] == "T" for r in second)

    print("PASS: 40 relation rows; volume 8/9/10/12/13 counts=20/1/4/5/10.")
    print("      omitted subjects, unresolved no-harm scope, and F/T referent shift preserved.")


if __name__ == "__main__":
    verify()
