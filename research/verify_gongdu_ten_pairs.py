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
    "6811 6812 6812–6813 6813–6814 6815 6816 6817 6819–6820 6820–6821 6823".split())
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


# S-187 is a separate transcription. Its eighth pairing has only “以”.
edits = {
    (1, 1): "气色之变", (4, 0): "神彩之变", (5, 0): "气色之变",
    (9, 0): "厄年之法", (10, 0): "部位之陷",
}
assert [r["S187行"] for r in rows] == (
    "3436 3437 3438 3439 3441 3442–3443 3444 3446–3447 3448 3451–3452".split())
for i, row in enumerate(rows, 1):
    for j, field in enumerate(("首项用词", "加以所接")):
        key = ("S187首项用词", "S187接项用词")[j]
        assert row[key] == edits.get((i, j), row[field])


def check_lines(path, source, lo, hi, fields):
    """Compare the ordered qualifiers and their exact line spans across line breaks."""
    lines = {}
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        number, text = line.split(" ", 1)
        lines[int(number.removeprefix("L"))] = "".join(text.split())
    assert list(lines) == list(range(lo, hi + 1))
    raw = "".join(lines.values())
    line_at = [n for n, line in lines.items() for _ in line]
    matches = list(re.finditer(r"(?:神彩|气色|厄年|部位|性情)之(?:反常|陷痕|陷|变|爱|受|运|法)", raw))
    assert [m.group() for m in matches] == [row[k] for row in rows for k in fields]
    for i, row in enumerate(rows):
        left, right = matches[2*i:2*i+2]
        first, last = line_at[left.start()], line_at[right.end()-1]
        assert row[source+"行"] == (str(first) if first == last else f"{first}–{last}")
        connector = "以" if source == "S187" and i == 7 else "加以"
        between = raw[left.end():right.start()]
        assert between.endswith(connector) and ("加以" in between) == (connector == "加以")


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
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("texts", nargs="*", help="自第六红题至收句的原句读简体摘录")
    parser.add_argument("--lines", nargs=2, metavar=("S194", "S187"), help="两份带行号的四段摘录")
    args = parser.parse_args()
    for source in args.texts:
        check_text(source)
    if args.lines:
        check_lines(args.lines[0], "S194", 6811, 6825, ("首项用词", "加以所接"))
        check_lines(args.lines[1], "S187", 3436, 3453, ("S187首项用词", "S187接项用词"))
        print("两份各二十处短语、连接语及跨行范围通过。")
    print(f"四段十对，每项四见。图表一致，另验本地转录 {len(args.texts)} 份。")
