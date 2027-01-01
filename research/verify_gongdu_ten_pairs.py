"""物288四段的枚举与图表互校。可附一份自标题至末句的本地简体转录。"""
import csv
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
with (root / "GONGDU-V12-TEN-PAIRS-R1.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
svg = ET.parse(root.parent / "assets/research/gongdu-v12-ten-pairs-r1.svg")
labels = {e.get("id"): e.text for e in svg.iter() if e.get("id")}
names = "神彩 气色 厄年 部位 性情".split()
parts = "一二三四"
pairs = [(r["首项"], r["接项"]) for r in rows]
assert pairs == list(combinations(names, 2))
assert Counter(x for pair in pairs for x in pair) == {x: 4 for x in names}
assert [r["S194行"] for r in rows] == (
    "6811 6812 6812–6813 6813 6815 6816 6817 6819–6820 6821 6823".split())
assert [r["首项用词"] for r in rows] == (
    ["神彩之变"] * 3 + ["神彩之受", "气色之爱"] + ["气色之变"] * 2
    + ["厄年之运"] * 2 + ["部位之陷痕"])
assert [r["加以所接"] for r in rows] == (
    "气色之受 厄年之运 部位之陷 性情之反常 厄年之运 部位之陷痕 性情之反常 部位之陷痕 性情之反常 性情之反常".split())
assert sum(k.startswith("p") for k in labels) == 10
for i, r in enumerate(rows, 1):
    j = names.index(r["首项"])
    assert (r["次序"], r["物页"], r["分段"]) == (str(i), "288", parts[j])
    assert (int(r["S234下行"]), int(r["S865行"])) == [(62,179),(63,180),(65,182),(67,184)][j]
    assert labels[f"p{i}"] == r["加以所接"] and r["加以所接"].startswith(r["接项"])
for j, part in enumerate(parts):
    assert sum(r["分段"] == part for r in rows) == int(labels[f"count{j+1}"]) == 4 - j


def check_text(path):
    raw = "".join(Path(path).read_text(encoding="utf-8-sig").split())
    body = raw.split("测量活法详愣第六", 1)[1].split("此为活法之用也。", 1)
    assert len(body) == 2
    intro, groups = body[0].split("兹特分解如下。")
    assert "三项应之" in intro and "神彩为第一重要" in intro
    seq = re.split(r"[一二三四五]．", groups)
    assert len(seq) == 6 and not seq[0] and seq[5].startswith("凡上列五项中")
    assert "三项之忧" in seq[5] and "加以" not in seq[5]
    for part, term, text in zip(parts, names, seq[1:5]):
        assert text.startswith(term)
        expected = [r for r in rows if r["分段"] == part]
        chunks = text.split("加以")
        assert len(chunks) == len(expected) + 1
        for before, after, row in zip(chunks, chunks[1:], expected):
            assert row["首项用词"] in before
            assert after.split("。", 1)[0] == row["加以所接"]


if __name__ == "__main__":
    for source in sys.argv[1:]:
        check_text(source)
    print(f"四段十对，每项四见。图表一致，另验本地转录 {len(sys.argv)-1} 份。")
