"""Preserve two different passages. Do not infer identity from an ordinal or graph label."""
from collections import Counter
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent


def read(stem):
    with (ROOT / (stem + "-R1.csv")).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def links(value):
    if value == "-":
        return []
    result = [tuple(x.split("/")) for x in value.split("|")]
    assert all(len(x) == 2 and all(x) and x[1].endswith("系") for x in result)
    return result


def verify(rows):
    expected = [f"H{i:02}" for i in range(1, 13)]
    assert [r["键"] for r in rows] == expected
    cross = {r["entry"]: r for r in read("GONGDU-24-12-REGION-CROSSWALK") if r["scheme"] == "H"}
    chart = read("GONGDU-253-LABELS")
    chart_count = Counter(r["entry"] for r in chart)
    assert set(chart_count) == set(cross) == set(expected)
    assert Counter(chart_count.values()) == {1: 6, 2: 6}
    assert all(r["reading"] == cross[r["entry"]]["term"] for r in chart)
    assert [int(r["甲行"]) for r in rows] == [11,13,15,16,18,20,22,23,25,27,29,31]
    assert [int(r["乙行"]) for r in rows] == [67,68,70,71,73,74,76,77,79,81,82,84]
    assert rows[0]["乙起页"] == "262" and rows[-1]["乙止页"] == "265"
    assert [r["键"] for r in rows if r["乙起页"] != r["乙止页"]] == ["H01", "H05", "H10"]
    assert all(a["乙止页"] == b["乙起页"] for a, b in zip(rows, rows[1:]))
    for r in rows:
        entry = cross[r["键"]]
        assert r["甲名"] == entry["term"] and r["甲页"] == entry["S001_条首页"]
        assert int(r["乙止页"]) - int(r["乙起页"]) in (0, 1)
    raw = [(r["甲名"], r["乙分题"]) for r in rows if r["甲名"] != r["乙分题"]]
    assert raw == [("后卫", "后徫"), ("前卫", "前徫"), ("元武", "玄武")]
    assert [r["键"] for r in rows if r["乙句首"] != r["乙分题"]] == ["H04"]
    pairs = [(links(r["甲对象和关系"]), links(r["乙对象和关系"])) for r in rows]
    same_relation, same_pairs, totals = [], [], [0, 0]
    for key, (a, b) in zip(expected, pairs):
        totals[0] += len(a)
        totals[1] += len(b)
        if Counter(t for _, t in a) == Counter(t for _, t in b):
            same_relation.append(key)
        if Counter(a) == Counter(b):
            same_pairs.append(key)
    assert same_relation == ["H02", "H05", "H06", "H08", "H10"]
    assert same_pairs == ["H05"]
    assert pairs[6][0][1] == pairs[6][1][1] == ("子肾", "通过系")
    assert pairs[7] == ([("胃肺", "正系")], [("胃腑", "正系")])
    assert pairs[-1] == ([("膀胱子宫", "王系")], [("膀胱子宫", "正系")])
    t = {r["entry"]: r for r in read("GONGDU-242-251-ENTRIES")}
    assert [t["T2"][x] for x in ("list242","article")] == [rows[10]["乙分题"], rows[10]["甲名"]]
    assert t["T4"]["article"] == rows[-1]["甲名"]
    assert totals == [16, 17]
    def matches(changes):
        def clean(side):
            return Counter((changes.get(a, a), changes.get(b, b)) for a, b in side)
        return [key for key, (a, b) in zip(expected, pairs) if clean(a) == clean(b)]

    trial = {"王系": "正系", "胃肺": "胃腑"}
    assert matches(trial) == ["H05", "H08", "H12"]
    assert matches({**trial, "大肾": "母肾", "脾脏": "脾络"}) == ["H02", "H05", "H08", "H10", "H12"]
    assert sum(r["乙分题"].replace("徫", "卫") == r["甲名"] for r in rows) == 11
    assert sum(r["乙分题"].replace("徫", "卫").replace("玄武", "元武") == r["甲名"] for r in rows) == 12
    print("PASS 12 rows / 18 labels / 9 exact headings / 5 equal relation bags / 1 equal pair bag", totals)


if __name__ == "__main__":
    verify(read("GONGDU-V11-TWO-TWELVES"))
