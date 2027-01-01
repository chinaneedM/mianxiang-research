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

# Check separate manual collations against the previous digital transcription.
# Two scans of a shared layout do not establish two independent traditions.
with p.with_name("ZHOU-FORM-COLOR-VOICE-PLATES-R1.csv").open(encoding="utf-8", newline="") as f:
    plates = list(csv.DictReader(f))
sources = {"S-655": "12151392", "S-655b": "12498961"}
voices = dict(zip("水火木金土", ("圆急又飘扬", "焦烈", "高畅", "和润", "深厚如发瓮中")))
lookup = {row["form"]: row for row in rows}
assert len(plates) == 2 * len(rows)
assert {(r["source"], r["form"]) for r in plates} == {
    (s, form) for s in sources for form in cycle
}
for r in plates:
    form = r["form"]
    assert r["ssid"] == sources[r["source"]]
    assert r["page"] == ("35" if form == "水" else "36")
    for field in ("base", "paired", "avoided"):
        assert r[field] == lookup[form]["zhou_" + field]
    assert r["voice_form"] == form and r["voice_words"] == voices[form]
    assert r["web_voice_form"] == ("水" if form == "木" else form)
    assert (r["closing"], r["web_closing"]) == ("右", "上")
print("Two scans: 15 color terms each. Wood voice and closing markers kept separate from web text.")
