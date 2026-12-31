"""Verify scoped historical term referents; not an anatomical or prediction model."""
import csv
from itertools import combinations
from pathlib import Path

with Path(__file__).with_name("HISTORICAL-SANSHAN-REFERENT-SETS-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert [r["id"] for r in rows] == [f"M{i:02d}" for i in range(1, 8)]
explicit = [r for r in rows if r["status"] == "explicit_set"]
context = [r for r in rows if r["status"] == "context_only"]
assert len(explicit) == 4 and len(context) == 3
sets = {r["id"]: frozenset(r["comparison_set"].split(";")) for r in explicit}
assert all(len(s) == 3 for s in sets.values())
assert sets["M01"] == sets["M02"] == frozenset(["额", "左颧", "右颧"])
assert sets["M03"] == frozenset(["左颧", "右颧", "鼻"])
assert sets["M04"] == frozenset(["额", "鼻", "颏"])
assert len(set(sets.values())) == 3
assert not set.intersection(*(set(s) for s in sets.values()))
assert sets["M01"] & sets["M03"] == {"左颧", "右颧"}
assert sets["M01"] & sets["M04"] == {"额"}
assert sets["M03"] & sets["M04"] == {"鼻"}
assert all(not r["comparison_set"] for r in context)
assert [r["locator"] for r in context] == ["22", "275", "319"]
print("Three distinct historical referent sets; three unexpanded contextual occurrences; no common region.")
