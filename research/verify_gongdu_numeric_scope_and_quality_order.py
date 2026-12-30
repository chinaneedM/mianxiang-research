"""Audit historical text sequences and numeric scope; not an individual scoring system."""
import csv
from collections import Counter
from pathlib import Path

here = Path(__file__).parent
def read(name):
    with (here / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

quality = read("GONGDU-FIFTEEN-QUALITY-ORDER-CROSSWALK-R1.csv")
assert len(quality) == 15
assert [int(x["detail_order"]) for x in quality] == list(range(1, 16))
assert sorted(int(x["summary_order"]) for x in quality) == list(range(1, 16))
assert len({x["quality_name"] for x in quality}) == 15
assert [x["quality_name"] for x in quality[:8]] == list("清秀奇古厚正匀严")
assert [x["quality_name"] for x in sorted(quality, key=lambda x: int(x["summary_order"]))[:8]] == list("清奇古秀正厚严匀")
assert sum(x["detail_order"] != x["summary_order"] for x in quality) == 7
seq = [int(x["summary_order"]) for x in quality]
assert sum(x > y for i, x in enumerate(seq) for y in seq[i+1:]) == 4

scopes = read("GONGDU-NUMERIC-SCOPE-REGISTER-R1.csv")
assert [r["id"] for r in scopes] == [f"N{i:02d}" for i in range(1, 13)]
assert all(r["source"] == "S-194" for r in scopes)
assert len({r["scope"] for r in scopes}) == 12
by_id = {r["id"]: r for r in scopes}
assert by_id["N08"]["denominator"] == "未明"
assert by_id["N08"]["status"] == "unresolved_measure"
assert all(by_id[k]["unit"] == "岁" for k in ("N09", "N10"))
assert all(by_id[k]["denominator"] == "不适用" for k in ("N09", "N10", "N11"))
weights = read("GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv")
totals = Counter()
for row in weights:
    totals[row["scheme"]] += int(row["points"])
expected = {"F1": "N01", "F2": "N02", "F4A": "N03", "F4H": "N04", "F4B": "N05", "F5": "N06"}
assert set(totals) == set(expected)
assert all(totals[k] == int(by_id[v]["denominator"]) for k, v in expected.items())
assert totals["F4H"] + totals["F4B"] == totals["F4A"]
print("15 quality terms: two orders, 7 shifted positions, 4 inversions; 12 numeric scopes verified.")
