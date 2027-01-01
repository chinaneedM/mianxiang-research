#!/usr/bin/env python3
"""Cross-check the 44-row cross-volume matrix against the R1 relation schema
and the detailed V10 B-C-T, V12 voice, and V13 two-step tables.
This validates field consistency, not historical interpretation or efficacy.
"""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    matrix = load("GONGDU-CROSS-VOLUME-RELATION-SEMANTICS-R1.csv")
    schema = load("GONGDU-CROSS-VOLUME-RELATION-DIRECTION-SCHEMA-R1.csv")
    v10 = load("GONGDU-V10-THREE-NODE-RELATION-SCHEMA-R1.csv")
    v12 = load("GONGDU-V12-V13-RELATION-OUTPUT-CROSSWALK-R1.csv")
    v13 = load("GONGDU-V13-TWO-STEP-UNIFIED-TERM-AUDIT-R1.csv")

    assert len(matrix) == 44
    assert Counter(r["卷次"] for r in matrix) == {
        "卷八": 20, "卷九": 5, "卷十": 4, "卷十二": 5, "卷十三": 10
    }
    assert len(schema) == 17
    assert len(v10) == 18
    assert len(v12) == 5
    assert len(v13) == 5

    # Volume 8: inferred five-element edges remain distinct from literal output.
    v8f = [r for r in matrix if r["卷次"] == "卷八" and r["模型"] == "V8-F?T"]
    assert len(v8f) == 10
    assert Counter(r["输出词"] for r in v8f) == {"最忌令": 5, "次忌令": 5}
    assert all(r["施事者Agent"] == "未明写" and r["受事者Patient"] == "未明写" for r in v8f)
    assert all("五行推算" in r["有向关系／原词"] for r in v8f)
    v8tc = [r for r in matrix if r["卷次"] == "卷八" and r["模型"] == "V8-TC"]
    assert len(v8tc) == 10
    assert all(r["输出词"] == "不忌" for r in v8tc[:5])
    assert all(r["输出词"] == "忌" and r["施事者Agent"] == "C" and r["受事者Patient"] == "T" for r in v8tc[5:])

    # Volume 9: five explicit harmony pairs; no invented directed relation.
    v9 = [r for r in matrix if r["卷次"] == "卷九"]
    assert {r["条目"] for r in v9} == {"形色合度", "声神合度", "神色合度", "神形合度", "声形合度"}
    assert all("非五行有向边" in r["方向状态"] for r in v9)
    assert all(r["施事者Agent"].startswith("不适用") and r["受事者Patient"].startswith("不适用") for r in v9)

    # The five volume-9 schema rows must correspond to the five matrix harmony pairs.
    v9s = [r for r in schema if r["卷次模块"] == "卷九"]
    assert len(v9s) == 5
    assert {frozenset((r["变量A"], r["变量B"])) for r in v9s} == {
        frozenset(("F形质", "C气色")),
        frozenset(("V声音", "S精神")),
        frozenset(("S精神", "C气色")),
        frozenset(("S精神", "F形质")),
        frozenset(("V声音", "F形质")),
    }

    # Volume 10: 18 detailed examples preserve both edges and no-harm remains unresolved.
    v10m = [r for r in matrix if r["卷次"] == "卷十"]
    assert len(v10m) == 4
    no_harm = next(r for r in v10m if "相同相生" in r["有向关系／原词"])
    assert no_harm["施事者Agent"] == "未定" and "未穷举" in no_harm["方向状态"]
    assert {r["条目"] for r in v10} == {
        "D8冬青", "D8冬黑", "D8春青", "D8春黑", "D8夏青", "D8秋青",
        "D9春黄", "D9夏黄", "D9秋黄", "D9冬黄",
        "D9春黑", "D9夏黑", "D9秋黑", "D9冬黑",
        "C22春黄", "C22夏黄", "C22秋黄", "C22冬黄"
    }

    # Volume 12: output layer remains gain/reduction, not death/waste/prison.
    v12m = [r for r in matrix if r["卷次"] == "卷十二"]
    assert {r["有向关系／原词"] for r in v12m} == {"E与F同", "E生F", "F克E", "E克F", "F生E"}
    assert next(r for r in v12m if r["有向关系／原词"] == "F克E")["输出词"] == "得／减"

    # Volume 13: first-step I=F, second-step I=T; retain separate outputs.
    v13m = [r for r in matrix if r["卷次"] == "卷十三"]
    first = [r for r in v13m if r["条目"] == "形质对时令"]
    second = [r for r in v13m if r["条目"] == "时令对气色"]
    assert all(r["参照对象I"] == "F" for r in first)
    assert all(r["参照对象I"] == "T" for r in second)
    assert next(r for r in v13 if r["五关系"] == "我生")["第一步总说结果"] == "大吉"
    assert next(r for r in v13 if r["五关系"] == "我生")["第二步总说结果"] == "大旺"

    print("PASS: 44-row matrix aligned with 17-row schema, 18 V10 cases,")
    print("      five V12 relations, and five V13 two-step term groups.")
    print("      Volume 8 inferred edges, Volume 9 non-directed pairs,")
    print("      Volume 10 unresolved scope, and Volume 13 I=F/T are preserved.")


if __name__ == "__main__":
    verify()
