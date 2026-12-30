"""Audit the coverage of historical printed headings; no predictive model."""
import csv
from itertools import permutations, combinations
from pathlib import Path

with Path(__file__).with_name("GONGDU-FORM-COMBINATION-STRUCTURE-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
forms = set("木土金水火")
assert len(rows) == 35
assert [int(r["clause"]) for r in rows] == list(range(1, 36))
assert all(r["source"] == "S-194" for r in rows)
assert all(318 <= int(r["physical_start"]) <= int(r["physical_end"]) <= 325 for r in rows)
pure = rows[:5]
ordered = rows[5:25]
equal = rows[25:]
assert all(r["group"] == "pure" and not r["second"] for r in pure)
assert {r["first"] for r in pure} == forms
assert all(r["group"] == "ordered" for r in ordered)
assert {(r["first"], r["second"]) for r in ordered} == set(permutations(forms, 2))
assert all(r["group"] == "equal" for r in equal)
assert {frozenset((r["first"], r["second"])) for r in equal} == {frozenset(p) for p in combinations(forms, 2)}
assert [r["first"] for r in pure] == list("木土金水火")
# Volume XI explicitly lists one host and two guests as examples for wood and metal.
# Count distinct guest pairs, not a claimed complete printed three-form taxonomy.
examples = {"木": ["金火", "金土", "金水", "水土", "水火", "火土"],
            "金": ["木火", "木水", "木土", "水土", "火土", "水火"]}
for host, guests in examples.items():
    assert {frozenset(p) for p in guests} == {frozenset(p) for p in combinations(forms - {host}, 2)}
assert sum(len(guests) for guests in examples.values()) == 12
assert len(forms) * len(list(combinations(forms - {"木"}, 2))) == 30
assert sum([40, 18, 20, 15, 7]) == 100
print("35 printed headings verified (5 + 20 + 10); 12 explicit triple examples, not a full taxonomy.")
