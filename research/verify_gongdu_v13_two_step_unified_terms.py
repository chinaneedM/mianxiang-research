#!/usr/bin/env python3
"""Validate the unified two-step volume-13 relation-term audit."""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load(name: str) -> list[dict[str, str]]:
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    unified = load("GONGDU-V13-TWO-STEP-UNIFIED-TERM-AUDIT-R1.csv")
    first = load("GONGDU-HUAINANZI-WUXINGDAYI-FIRST-STEP-TERM-CROSSWALK-R1.csv")
    second = load("GONGDU-HUAINANZI-WUXINGDAYI-SECOND-STEP-TERM-CROSSWALK-R1.csv")
    layers = load("GONGDU-V13-RELATION-TERM-LAYERS-R1.csv")
    anchors = load("GONGDU-FIVE-ELEMENT-SEASONAL-LINE-ANCHORS-R1.csv")
    exceptions = load("GONGDU-V13-EXCEPTION-ANCHORS-R1.csv")

    assert len(unified) == len(layers) == 5
    assert len(first) == len(second) == 25
    assert len(anchors) == 25 and len(exceptions) == 12
    assert {r["五关系"] for r in unified} == {"同我", "我生", "我克", "克我", "生我"}

    direction1 = {
        "生我": "T生F", "我克": "F克T", "克我": "T克F",
        "我生": "F生T", "同我": "F与T同",
    }
    direction2 = {
        "生我": "C生T", "我克": "T克C", "克我": "C克T",
        "我生": "T生C", "同我": "T与C同",
    }

    for row in unified:
        key = row["五关系"]
        f = next(r for r in first if r["有向关系（以F为我）"] == key)
        t = next(r for r in second if r["有向关系（以T为我）"] == key)
        layer = next(r for r in layers if r["五关系"] == key)

        assert row["第一步参照对象"] == "形质F"
        assert row["第二步参照对象"] == "时令T"
        assert row["第一步F—T有向关系"] == direction1[key]
        assert row["第二步T—C有向关系"] == direction2[key]
        assert f["有向关系（以F为我）"] == key
        assert t["有向关系（以T为我）"] == key
        assert row["第一步原句短语"] == layer["第一步F—T原句"]
        assert row["第一步总说结果"] == layer["第一步总说结果"]
        assert row["第二步原句短语"] == layer["第二步T—C原句"]
        assert row["第二步总说结果"] == layer["第二步总说结果"]
        assert row["125段形质分释常用词"] == row["125段时令分释常用词"] == layer["125段分释常用词"]
        assert row["338卷末类名"] == layer["338卷末类名"]
        assert row["形质分释频数"] == row["时令分释频数"] == "25"
        assert row["卷末类名频数"] == "1"

    i_grow = next(r for r in unified if r["五关系"] == "我生")
    assert i_grow["第一步总说结果"] == "大吉"
    assert i_grow["第二步总说结果"] == "大旺"
    assert i_grow["125段形质分释常用词"] == "旺"
    assert i_grow["338卷末类名"] == "吐气"

    print("PASS: 5 unified relation classes; first-step I=F, second-step I=T.")
    print("      first-step 我生=大吉; second-step 我生=大旺; term layers preserved.")
    print("      25 clause anchors and 12 exception anchors remain separately indexed.")


if __name__ == "__main__":
    verify()
