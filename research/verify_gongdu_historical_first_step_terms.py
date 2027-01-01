#!/usr/bin/env python3
"""Validate the first-step F-T term crosswalk with form F as the reference 'I'."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-HUAINANZI-WUXINGDAYI-FIRST-STEP-TERM-CROSSWALK-R1.csv"
OLD = BASE / "GONGDU-EARLY-RELATION-TERMS-R1.csv"
CYCLE = "木火土金水"
SEASONS = {"春": "木", "夏": "火", "六月": "土", "秋": "金", "冬": "水"}
TERMS = {
    "同我": ("壮", "王", "相", "相气", "次之"),
    "我生": ("老", "休", "旺", "吐气", "大吉"),
    "我克": ("死", "死", "废", "废气", "次之"),
    "克我": ("囚", "囚", "囚", "囚气", "又次之"),
    "生我": ("生", "相", "死", "死气", "不吉"),
}


def relation(form: str, season: str) -> str:
    d = (CYCLE.index(season) - CYCLE.index(form)) % 5
    return ["同我", "我生", "我克", "克我", "生我"][d]


def verify() -> None:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    with OLD.open(encoding="utf-8-sig", newline="") as f:
        old = list(csv.DictReader(f))
    assert len(rows) == 25 and len(old) == 25
    assert len({(r["时令题名"], r["形质五行F"]) for r in rows}) == 25

    counts = Counter(r["有向关系（以F为我）"] for r in rows)
    assert counts == {"同我": 5, "我生": 5, "我克": 5, "克我": 5, "生我": 5}

    for r in rows:
        t, f = r["时令五行T"], r["形质五行F"]
        assert t == SEASONS[r["时令题名"]]
        rel = relation(f, t)
        assert rel == r["有向关系（以F为我）"]
        expected = TERMS[rel]
        observed = (
            r["淮南子《地形训》原词"],
            r["《五行大义·论四时休王》原词"],
            r["公笃第一步分例词"],
            r["公笃卷末关系类名"],
            r["公笃第一步总说结果"],
        )
        assert observed == expected, (r["时令题名"], f, t, observed, expected)
        assert r["“我”的参照对象"] == "形质F（第一步以形质为我）"

    print("PASS: 25 first-step F-T cells; five directions occur five times each.")
    print("      all labels are oriented with form F as the reference 'I'.")


if __name__ == "__main__":
    verify()
