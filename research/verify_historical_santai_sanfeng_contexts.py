"""Verify scoped historical textual records, not anatomy or personal predictions."""
import csv
from collections import Counter
from pathlib import Path

with Path(__file__).with_name("HISTORICAL-SANTAI-SANFENG-CONTEXTS-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert [r["id"] for r in rows] == [f"T{i:02d}" for i in range(1, 15)]
d = {r["id"]: r for r in rows}
assert Counter(r["evidence_layer"] for r in rows) == {"direct_image": 11, "digital_text": 3}
for a, b, c in [("T01", "T02", "T03"), ("T04", "T05", "T06")]:
    assert d[a]["explicit_referents"] == d[b]["explicit_referents"] == "两颧;鼻"
    assert d[c]["explicit_referents"] == "两福堂;印堂"
assert d["T07"]["explicit_referents"] == "两辅;额角"
assert d["T08"]["explicit_referents"] == "司空至印堂;两福堂骨"
assert d["T07"]["object_scope"] == d["T08"]["object_scope"] == "face_region"
assert d["T11"]["object_scope"] == "vertex_context"
assert d["T12"]["object_scope"] == "person_title"
assert d["T13"]["object_scope"] == "palm_context"
assert all(not r["explicit_referents"] for r in rows[8:])
print("14 scoped records verified; face-group terms and non-equivalent contextual usages kept separate.")
