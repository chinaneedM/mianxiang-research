#!/usr/bin/env python3
"""Validate the second-step term crosswalk with the season as the reference 'I'."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-HUAINANZI-WUXINGDAYI-SECOND-STEP-TERM-CROSSWALK-R1.csv"
OLD = BASE / "GONGDU-EARLY-RELATION-TERMS-R1.csv"
CYCLE = "木火土金水"
SEASONS = {"春": "木", "夏": "火", "六月": "土", "秋": "金", "冬": "水"}
TERMS = {
    "同我": ("壮", "王", "相", "相气", "次之"),
    "我生": ("生", "相", "旺", "吐气", "大旺"),
    "我克": ("死", "死", "废", "废气", "次之"),
    "克我": ("囚", "囚", "囚", "囚气", "又次之"),
    "生我": ("老", "休", "死", "死气", "不吉"),
}


def relation(t: str, c: str) -> str:
    d = (CYCLE.index(c) - CYCLE.index(t)) % 5
    return ["同我", "我生", "我克", "克我", "生我"][d]


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    with OLD.open(encoding="utf-8-sig", newline="") as f:
        old = list(csv.DictReader(f))

    assert len(rows) == 25
    assert len({(r["时令题名"], r["比较元素C"]) for r in rows}) == 25
    assert len(old) == 25

    counts = Counter(r["有向关系（以T为我）"] for r in rows)
    assert counts == {"同我": 5, "我生": 5, "我克": 5, "克我": 5, "生我": 5}

    for r in rows:
        t = r["时令主体T"]
        c = r["比较元素C"]
        assert t == SEASONS[r["时令题名"]]
        rel = relation(t, c)
        assert rel == r["有向关系（以T为我）"]
        expected = TERMS[rel]
        observed = (
            r["淮南子《地形训》原词"],
            r["《五行大义·论四时休王》原词"],
            r["公笃第二步分例词"],
            r["公笃卷末关系类名"],
            r["公笃第二步总说结果"],
        )
        assert observed == expected, (r["时令题名"], t, c, observed, expected)
        assert r["“我”的参照对象"] == "时令T（第二步以时令为我）"

    print("PASS: 25 seasonal relation cells; five directions occur five times each.")
    print("      all three textual traditions aligned with T as the reference 'I'.")


if __name__ == "__main__":
    verify()
