"""Verify the reading order on three photographed openings, not physical anatomy."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
with (root / "GONGDU-V11-NDL926764-R1.csv").open(encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
svg = ET.parse(root.parent / "assets/research/gongdu-eye-twelve-r1.svg")
tags = svg.findall(".//{http://www.w3.org/2000/svg}text")
assert len(rows) == 12
assert [r["heading_or_key"] for r in rows] == (
    "赤脈貫瞳 赤脈自坎貫睛 赤脈自兌貫睛 网目 胞裏 枝 满 红浊 龍宮 浊 捲睛 蔓".split())
for i, row in enumerate(rows):
    spread, pos = divmod(i, 4)
    assert int(row["item"]) == i+1
    assert int(row["pdf_page"]) == 36+spread
    assert int(row["printed_page"]) == 74+i//2
    assert row["column"] == "右左"[i%2]
    number, = (t for t in tags if t.text == f"{i+1:02d}")
    x, y = int(number.get("x")), int(number.get("y"))
    assert (x, y) == (1010-284*pos, 199+147*spread)
    for col, dx, dy in [("heading_or_key",40,0), ("gloss_note",0,39)]:
        assert any(t.text == row[col] and (int(t.get("x")), int(t.get("y"))) == (x+dx, y+dy)
                   for t in tags)
for word, expected in [("目頭",[2,9,12]), ("目尻",[1,3,12])]:
    assert [int(r["item"]) for r in rows if word in r["gloss_note"]] == expected
assert "震与目頭" in rows[-1]["gloss_note"]
assert "兌与目尻" in rows[-1]["gloss_note"]
print("PASS NDL 926764: 3 openings, 6 pages, 12 entries, 2 sets of glosses")
