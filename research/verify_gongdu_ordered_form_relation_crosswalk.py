"""Check the historical 20-pair crosswalk, not predictive validity."""
import csv
from collections import Counter
from itertools import permutations
from pathlib import Path

here = Path(__file__).parent
with (here / "GONGDU-ORDERED-FORM-RELATION-CROSSWALK-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
with (here / "GONGDU-FORM-COMBINATION-STRUCTURE-R1.csv").open(encoding="utf-8", newline="") as f:
    index = {int(r["clause"]): r for r in csv.DictReader(f) if r["group"] == "ordered"}
cycle = "木火土金水"
labels = {1: "host_generates_guest", 2: "host_overcomes_guest",
          3: "guest_overcomes_host", 4: "guest_generates_host"}
assert len(rows) == 20
assert [int(r["clause"]) for r in rows] == list(range(6, 26))
assert {(r["host"], r["guest"]) for r in rows} == set(permutations(cycle, 2))
for r in rows:
    old = index[int(r["clause"])]
    assert (r["host"], r["guest"]) == (old["first"], old["second"])
    assert int(old["physical_start"]) <= int(r["v13_physical_page"]) <= int(old["physical_end"])
    assert 268 <= int(r["v11_physical_page"]) <= 270
    delta = (cycle.index(r["guest"]) - cycle.index(r["host"])) % 5
    assert r["cycle_relation"] == labels[delta]
    assert r["v11_summary"] and r["v13_summary"]
assert Counter(r["cycle_relation"] for r in rows) == Counter({k: 5 for k in labels.values()})
assert Counter(r["comparison"] for r in rows) == Counter({"analogy_retained":5,"related":8,"expanded":1,"emphasis_changed":6})
pairs = {(r["host"], r["guest"]): r for r in rows}
assert pairs[("金", "火")]["v13_summary"] != pairs[("火", "金")]["v13_summary"]
assert pairs[("水", "火")]["v13_summary"] != pairs[("火", "水")]["v13_summary"]
assert pairs[("火", "木")]["comparison"] == "emphasis_changed"
print("20 historical ordered pair records verified; four directional classes of five.")
