"""Verify historical text transcription counts, not physiognomic outcomes."""
import csv
from collections import defaultdict
from pathlib import Path

path = Path(__file__).with_name("GONGDU-DAMO-COUNT-LAYERS-R1.csv")
with path.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)
for r in rows:
    assert r["source"] == "S-194"
    assert len(r["text"]) == int(r["char_count"])
    groups[r["group"]].append(r)

expected = {
    "six_roles": (6, 36, "base"),
    "three_doubts": (3, 24, "base"),
    "three_tuo": (3, 27, "base"),
    "seven_shen": (7, 21, "base"),
    "measurement": (8, 30, "base"),
    "three_doubts_edit": (3, 15, "edit"),
    "six_roles_comment": (1, 6, "comment"),
}
assert set(groups) == set(expected)
for name, (n, chars, layer) in expected.items():
    g = groups[name]
    assert len(g) == n
    assert [int(r["ordinal"]) for r in g] == list(range(1, n + 1))
    assert sum(int(r["char_count"]) for r in g) == chars
    assert all(r["layer"] == layer for r in g)

assert sum(int(r["char_count"]) for r in rows if r["layer"] == "base") == 138
assert groups["six_roles"][1]["text"].startswith("专")
assert groups["six_roles_comment"][0]["text"].startswith("事")
assert groups["three_doubts"][2]["text"][2] == "身"
assert groups["three_doubts_edit"][2]["text"][2] == "神"
assert "浅深" in groups["three_tuo"][0]["text"]
assert [int(r["physical_page"]) for r in groups["seven_shen"]] == [53]*5 + [54]*2
print("Damo count-layer transcription verified: 138 base, 15 edit; commentary separate.")
