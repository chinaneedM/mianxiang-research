"""Verify source-located historical text coverage and object scope, not predictions."""
import csv
from collections import Counter
from itertools import product
from pathlib import Path

here = Path(__file__).parent
def read(name):
    with (here / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
rows = read("GONGDU-VOLUME4-FORM-COLOR-RELATIONS-R1.csv")
local = read("GONGDU-VOLUME4-LOCAL-CONTROL-EXAMPLES-R1.csv")
cycle = "木火土金水"
colors = dict(zip("青红黄白黑", cycle))
labels = ["same", "form_generates_color", "form_overcomes_color",
          "color_overcomes_form", "color_generates_form"]
assert len(rows) == 25
assert [int(r["id"]) for r in rows] == list(range(1, 26))
assert {(r["form"], r["color_key"]) for r in rows} == set(product(cycle, colors))
assert all(r["source"] == "S-194" and 85 <= int(r["physical_page"]) <= 87 for r in rows)
for r in rows:
    assert r["color_element"] == colors[r["color_key"]]
    d = (cycle.index(r["color_element"]) - cycle.index(r["form"])) % 5
    assert r["reference_direction"] == labels[d]
    assert r["color_reading"] == (r["color_key"] + "润" if d == 0 else r["color_key"])
    assert bool(r["phrase_index"])
assert Counter(r["reference_direction"] for r in rows) == Counter({k: 5 for k in labels})
issues = [r for r in rows if r["issue"]]
assert len(issues) == 1
assert (issues[0]["form"], issues[0]["color_key"], issues[0]["phrase_index"]) == ("水", "青", "相克而化")
assert issues[0]["reference_direction"] == "form_generates_color"
assert len(local) == 5
assert {(r["excess_element"], r["deficit_element"]) for r in local} == {
    (f, cycle[(i+2)%5]) for i, f in enumerate(cycle)}
assert all(r["physical_page"] == "88" for r in local)
assert all(r["excess_cue"] and r["deficit_cue"] for r in local)
# Same elemental key does not imply identical anatomical object.
assert {r["excess_site"] for r in local if r["excess_element"] == "水"} == {"地阁"}
assert {r["deficit_site"] for r in local if r["deficit_element"] == "水"} == {"口"}
print("25 form/color references and five local control examples verified; no predictive scoring.")
