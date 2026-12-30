"""Validate fixed text comparisons. Count grouped passages, never editions or patients."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / ("GONGDU-" + name + "-R1.csv")).open(encoding="utf8", newline="") as f:
        data = list(csv.DictReader(f))
    assert all(None not in row and None not in row.values() for row in data)
    return data


def check_variants():
    verses = read("JINSUO-FIVE-PASSAGES")
    assert len(verses) == 8
    assert all((r["恢下一"], r["恢下二"], r["二十下"]) == ("弘", "主", "之") for r in verses[:-1])
    assert [r["曲者多下"] for r in verses] == ["学", "疑学"] + ["学"] * 5 + ["男"]
    assert [r["眉要下"] for r in verses] == ["曲"] * 6 + ["典", "由"]
    assert verses[-1]["见证"] == "S-194" and verses[-1]["二十下"] == "以"
    # Bounds 20 < 3k < 30 and 30 < 4k < 40 force k < 10.
    assert [k for k in range(1, 10) if 0 < 3*k-20 < 10 and 0 < 4*k-30 < 10] == [8, 9]
    assert [39-20, 49-30] == [19, 19]
    assert [3*9-20, 4*9-30] == [7, 6]


def check_passages():
    r = read("AGE-PHRASES-WITNESS-SCOPE")
    assert [int(s["组"]) for s in r] == list(range(1, 25))
    cols = ("三九", "四九", "六七", "七七")
    assert all(line[x] in ("0", "1") for line in r for x in cols)
    assert [s["组"] for s in r if all(s[x] == "1" for x in cols)] == ["1", "19", "20"]
    assert {s["组"] for s in r if s["六七"] == "1" and s["单位或时义"] != "日"} == {"1"}
    assert [s["组"] for s in r if s["有无释成整岁"] == "36"] == ["4", "5", "6"]
    assert all(s["四九"] == s["七七"] == "1" and s["有无释成整岁"] == "未直释" for s in r[6:11])
    assert all(s["单位或时义"] == "荣达" for s in r[11:16])


def check_events():
    entries = read("P79-AGE-EVENTS")
    e = {r["记录"]: r for r in entries}
    assert len(e) == len(entries) == 14
    for k, r in e.items():
        assert k[0] == {"管辂": "G", "颜渊": "Y"}[r["人物"]]
        assert int(r["下值"]) <= int(r["上值"])
    assert e["G1"]["下值"] == e["G2"]["下值"] == e["G3"]["下值"] == str(4*9)
    assert e["G3"]["事项"] == "举荐语境"
    assert (e["G5"]["下值"], e["G5"]["上值"]) == ("47", "48")
    assert e["G4"]["下值"] == "39" and e["G7"]["下值"] == "47"
    assert e["G6"]["下值"] == e["G8"]["下值"] == "48"
    assert e["Y2"]["事项"] == "发白" and e["Y2"]["下值"] == "29"
    assert e["Y6"]["下值"] == str(71-30)
    for person, expected in [("管辂", {47, 48}), ("颜渊", {31, 32, 41})]:
        ages = {int(r["下值"]) for r in entries if r["人物"] == person
                and r["事项"] == "卒" and r["记录层"] != "陈氏叙事"}
        assert ages == expected


if __name__ == "__main__":
    check_variants()
    check_passages()
    check_events()
    print("OK: 8 readings, 24 passage groups, 14 narrative claims")
