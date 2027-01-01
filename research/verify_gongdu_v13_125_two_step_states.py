#!/usr/bin/env python3
"""Recompute the two-stage F-T / T-C states across all 125 volume-13 clauses."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv"
EXCEPTIONS = BASE / "GONGDU-V13-EXCEPTION-ANCHORS-R1.csv"
CYCLE = "木火土金水"
TERMS = ("相", "旺", "废", "囚", "死")
FORM_ORDER = (
    ["木"] * 5 + ["火"] * 5 + ["金"] * 5 + ["水"] * 5 + ["土"] * 5
)
CLAUSE_ORDER = (
    "一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 "
    "十六 十七 十八 十九 二十 廿一 廿二 廿三 廿四 廿五"
).split()


def season_element(text: str) -> str:
    if "春" in text:
        return "木"
    if "夏" in text:
        return "火"
    if "秋" in text:
        return "金"
    if "冬" in text:
        return "水"
    if "土令" in text:
        return "土"
    raise AssertionError(f"Unknown season: {text}")


def color_element(text: str) -> str:
    if "青" in text:
        return "木"
    if "红" in text or "紫" in text:
        return "火"
    if "白" in text:
        return "金"
    if "黑" in text:
        return "水"
    if "黄" in text:
        return "土"
    raise AssertionError(f"Unknown color: {text}")


def source_state(source: str, target: str) -> str:
    delta = (CYCLE.index(target) - CYCLE.index(source)) % 5
    return TERMS[delta]


def leading_state(text: str) -> str:
    value = text.strip()
    while value.startswith("又"):
        value = value[1:]
    assert value and value[0] in TERMS, text
    return value[0]


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify() -> None:
    rows = load(DATA)
    exceptions = load(EXCEPTIONS)
    assert len(rows) == 125
    assert len(CLAUSE_ORDER) == 25
    assert len(exceptions) == 12

    first_mismatches = []
    second_mismatches = []
    second_exceptions = []

    for i, row in enumerate(rows):
        clause_index = CLAUSE_ORDER.index(row["形序"])
        form = FORM_ORDER[clause_index]
        season = season_element(row["时令原字"])
        color = color_element(row["色题原字"])

        expected_form_state = source_state(form, season)
        expected_time_state = source_state(season, color)
        observed_form_state = leading_state(row["分释形"])
        observed_time_state = leading_state(row["分释时"])

        if observed_form_state != expected_form_state:
            first_mismatches.append((i + 1, row["形序"], row["时令原字"], expected_form_state, observed_form_state))
        if observed_time_state != expected_time_state:
            second_mismatches.append((i + 1, row["形序"], row["时令原字"], row["色题原字"], expected_time_state, observed_time_state))
            if "白莹" in row["色题原字"]:
                second_exceptions.append((row["形序"], row["时令原字"], row["色题原字"]))

    assert not first_mismatches, first_mismatches
    assert len(second_mismatches) == 4, second_mismatches
    assert len(second_exceptions) == 4, second_exceptions
    assert {r[0] for r in second_exceptions} == {"三", "七"}
    assert {r[1] for r in second_exceptions} == {"春", "夏"}

    recorded_white = [r for r in exceptions if r["异常类型"] == "白莹第二步例外"]
    assert len(recorded_white) == 4
    assert {(r["卷十三条序"], r["时令"]) for r in recorded_white} == {
        ("三", "春"), ("三", "夏"), ("七", "春"), ("七", "夏")
    }

    print("PASS: all 125 first-step shape states match the F-T relation rule.")
    print("      second-step time states have exactly four white-color exceptions.")
    print("      all four exceptions match the independently maintained anchor register.")


if __name__ == "__main__":
    verify()
