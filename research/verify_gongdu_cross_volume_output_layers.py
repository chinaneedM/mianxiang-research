#!/usr/bin/env python3
"""Check that literal outputs are not replaced by inferred five-element labels."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv"


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 44

    v8f = [r for r in rows if r["卷次"] == "卷八" and r["模型"] == "V8-F?T"]
    assert len(v8f) == 10
    assert set(r["输出词"] for r in v8f) == {"最忌令", "次忌令"}
    assert all("五行推算" in r["有向关系／原词"] for r in v8f)
    assert all(r["施事者Agent"] == "未明写" and r["受事者Patient"] == "未明写" for r in v8f)

    v8tc = [r for r in rows if r["卷次"] == "卷八" and r["模型"] == "V8-TC"]
    assert len(v8tc) == 10
    assert Counter(r["输出词"] for r in v8tc) == {"不忌": 5, "忌": 5}

    v9 = [r for r in rows if r["卷次"] == "卷九"]
    assert len(v9) == 5
    assert all(r["输出词"] == "合度" for r in v9)
    assert all(r["方向状态"].startswith("非五行有向边") for r in v9)

    v10 = [r for r in rows if r["卷次"] == "卷十"]
    assert Counter(r["输出词"] for r in v10) == {
        "最凶": 1, "次凶": 1, "又次凶": 1, "皆无害": 1
    }
    no_harm = next(r for r in v10 if r["输出词"] == "皆无害")
    assert no_harm["施事者Agent"] == "未定" and "未穷举" in no_harm["方向状态"]

    v12 = [r for r in rows if r["卷次"] == "卷十二"]
    assert len(v12) == 5
    assert set(r["输出词"] for r in v12) == {"得", "减", "得／减"}

    v13 = [r for r in rows if r["卷次"] == "卷十三"]
    assert len(v13) == 10
    assert set(r["输出词"] for r in v13) == {"死", "废", "囚", "旺／吐", "相"}
    assert all(r["参照对象I"] == "F" for r in v13 if r["条目"] == "形质对时令")
    assert all(r["参照对象I"] == "T" for r in v13 if r["条目"] == "时令对气色")

    print("PASS: 44-row matrix keeps literal output layers separate from inferred relations.")
    print("      V8 taboo labels, V9 harmony, V10 ranks, V12 gain/reduction, V13 states remain distinct.")


if __name__ == "__main__":
    verify()
