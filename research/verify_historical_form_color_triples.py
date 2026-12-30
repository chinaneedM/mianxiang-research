"""Check historical textual color correspondences; not personal or medical predictions."""
import csv
from pathlib import Path
p = Path(__file__).with_name("HISTORICAL-FORM-COLOR-TRIPLE-CROSSWALK-R1.csv")
with p.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
cycle = "木火土金水"
colors = dict(zip(cycle, "青红黄白黑"))
assert len(rows) == 5
assert {r["form"] for r in rows} == set(cycle)
for r in rows:
    i = cycle.index(r["form"])
    assert r["jicheng_base"] == colors[r["form"]]
    assert r["jicheng_paired"] == colors[cycle[(i + 4) % 5]]
    assert r["jicheng_avoided"] == colors[cycle[(i + 3) % 5]]
    assert r["jicheng_evidence"] == "page_image"
    assert r["zhou_evidence"] == "digital_transcription"
    for col in ("base", "paired", "avoided"):
        assert r[f"jicheng_{col}"] == r[f"zhou_{col}"]
assert sum(r[f"jicheng_{c}"] == r[f"zhou_{c}"] for r in rows for c in ("base", "paired", "avoided")) == 15
print("Five historical triples, 15 matching terms, distinct evidence layers verified.")
