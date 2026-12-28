"""Verify historical text transcription and arithmetic, not personal scoring."""
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
P = Path(__file__).parent

def read(name):
    with (P / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def main():
    weights = read("GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv")
    expected = {"F1": (4, 100), "F2": (4, 100), "F4A": (2, 100),
                "F4H": (12, 70), "F4B": (18, 30), "F5": (15, 100)}
    groups = defaultdict(list)
    for r in weights:
        groups[r["scheme"]].append(r)
    assert set(groups) == set(expected)
    for key, (n, total) in expected.items():
        g = groups[key]
        assert len(g) == n
        assert [int(r["index"]) for r in g] == list(range(1, n+1))
        assert {int(r["declared_total"]) for r in g} == {total}
        assert sum(int(r["points"]) for r in g) == total
        assert len({r["label"] for r in g}) == n
    fifth = {r["label"]: int(r["points"]) for r in groups["F5"]}
    assert fifth["两颧"] == 8 and fifth["发鬓"] == 2 and "两额" not in fifth
    fourth = {r["label"]: int(r["points"]) for r in groups["F4H"]}
    assert fourth["发鬓"] == 1 and fourth["法令两腮合项"] == 1
    rel = read("GONGDU-SIX-CHANNELS-RELATION-CLAUSES-R1.csv")
    assert [r["entry"] for r in rel] == [f"Q{i:02d}" for i in range(1, 7)]
    assert Counter(r["末句组合型"] for r in rel) == {"A": 4, "B": 2}
    for r in rel:
        a = r["末句组合型"] == "A"
        assert r["末句手侧关系"] == ("正系|通过系" if a else "正系|连带系")
        assert r["末句足侧关系"] == ("应系|连带系" if a else "应系|通过系")
    c24 = read("GONGDU-C24-RELATION-WORD-INDEX-R1.csv")
    assert [r["entry"] for r in c24] == [f"C{i:02d}" for i in range(1, 25)]
    assert sum(len(set(r["opening_relation_words"].split("|"))) for r in c24) == 38
    assert sum("|" in r["opening_relation_words"] for r in c24) == 10
    # An explicitly hypothetical independent combination reading of paragraph 5.
    sums = Counter(map(sum, product([15, 20], [15, 20], [15, 20], [5, 10])))
    assert sums == {50: 1, 55: 4, 60: 6, 65: 4, 70: 1}
    clauses = read("GONGDU-METHOD3-CLAUSE-AUDIT-R1.csv")
    assert [r["entry"] for r in clauses] == [f"M3-{i:02d}" for i in range(1, 13)]
    assert Counter(r["算术类型"] for r in clauses) == {
        "完整列项": 5, "合并分值": 1, "部分小计": 2, "直接总值": 3, "符号约束": 1}
    # Fixed, text-only arithmetic checks; not rules for assessing a person.
    examples = [
        ([30], [25], [15], [20, 25, 30]),
        ([30], [25], [15], [10, 20]),
        ([20, 25], [15, 20], [15], [20]),
        ([20, 25], [20], [20], [10]),
        ([15, 20], [15, 20], [15, 20], [5, 10]),
        ([20, 25], [20, 25]),
    ]
    for i, choices in enumerate(examples):
        vals = list(map(sum, product(*choices)))
        row = clauses[i]
        assert set(map(int, row["列项可见值或小计或直接总值"].split("|"))) == set(vals)
        assert int(row["独立组合次数_仅明列列项"]) == len(vals)
        bounds = row["原文明列总分条件"]
        if bounds:
            low, high = map(int, bounds.split("–"))
            assert sum(not low <= v <= high for v in vals) == int(row["超明列区间次数_假设检验"])
    for i in (6, 7):
        assert clauses[i]["算术类型"] == "部分小计"
        assert clauses[i]["独立组合次数_仅明列列项"] == ""
        assert clauses[i]["超明列区间次数_假设检验"] == ""
    assert clauses[11]["列项可见值或小计或直接总值"] == ""
    # Check only abstract historical labels and completeness, not ages or predictions.
    era_group = read("GONGDU-ERA-GROUP-CLAUSES-R1.csv")
    assert [r["entry"] for r in era_group] == [f"R{i:02d}" for i in range(1, 10)]
    assert Counter(r["乱时文字层"] for r in era_group) == {
        "明列一三互换": 3, "泛述反用": 3, "援引前法": 3}
    assert [r["entry"] for r in era_group if r["过渡明示置换"]] == ["R02"]
    assert [r["entry"] for r in era_group if r["乱时明示置换"]] == ["R02", "R03", "R04"]
    assert {r["乱时明示置换"] for r in era_group if r["乱时明示置换"]} == {"3|2|1"}
    # The only explicit transitional permutation.
    assert era_group[1]["过渡明示置换"] == "2|3|1"
    def compose(a, b):
        return tuple(a[x - 1] for x in b)
    identity = (1, 2, 3)
    reverse, cycle = (3, 2, 1), (2, 3, 1)
    assert compose(reverse, reverse) == identity
    assert compose(cycle, compose(cycle, cycle)) == identity
    assert compose(cycle, cycle) != reverse
    era = read("GONGDU-FIVE-ERA-TERMS-R1.csv")
    assert [r["entry"] for r in era] == [f"E{i:02d}" for i in range(1, 6)]
    assert [r["时代原称"] for r in era] == ["极盛", "次盛", "一治一乱", "极乱", "次乱"]
    assert all(len(r["尤多项"].split("|")) == 3 and len(r["次之项"].split("|")) == 2 for r in era)
    assert "形格" in era[1]["尤多项"].split("|")
    assert "形格之眉目" in era[3]["尤多项"].split("|")
    assert "精神" in era[4]["尤多项"].split("|")
    print("PASS: historical measurement records, relation clauses and bounded era label checks.")

if __name__ == "__main__":
    main()
