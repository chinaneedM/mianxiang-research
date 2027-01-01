"""Check seven label positions against the index, without anatomy or face inference."""
import csv
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

base = Path(__file__).resolve().parent
with (base / "GONGDU-V1-SIX-LUMINARIES-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
svg = ET.parse(base.parent / "assets/research/gongdu-six-luminaries-r1.svg")
items = {e.get("id")[3:]: e for e in svg.iter() if e.get("id", "").startswith("tag")}
assert [r["id"] for r in rows] == list("ABCDEFG")
assert set(items) == set("ABCDEFG")
names = [r["图签读作"] for r in rows]
assert names == "計都 羅侯 月孛 太陰 太陽 命門 命門".split()
assert len(set(names)) == 6 and Counter(names).most_common(1) == [("命門", 2)]
assert Counter(r["物16正文词"] for r in rows) == {"罗计二曜":2,"太阳太阴":2,"月孛":1,"命门二曜":2}
def coord(key, axis="x"):
    return int(items[key].get(axis))
for row in rows:
    key = row["id"]
    assert items[key].text == row["图签读作"]
    side = "中" if key == "C" else ("图左" if coord(key) < coord("C") else "图右")
    assert side == row["图面横向"]
assert coord("F") < coord("D") < coord("C") < coord("E") < coord("G")
for a, b in ("AD", "BE"):
    assert coord(a,"y") < coord("C","y") < coord(b,"y")
print("S-001 p16: 7 anchors, 6 distinct labels, 4 textual groups")
