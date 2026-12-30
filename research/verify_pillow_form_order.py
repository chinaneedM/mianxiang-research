"""Compare the order of two lists of illustrated terms. These are textual observations."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from xml.etree import ElementTree as ET
import csv
import sys

HERE = Path(__file__).resolve().parent
SVG = HERE / "PILLOW-FORMS-ORDER-R1.svg"


def load():
    with (HERE / "PILLOW-FORMS-59167-473-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert all(len(r) == 7 and all(r.values()) for r in rows)
    a = [int(r["文艺序"]) for r in rows]
    b = [int(r["集成序"]) for r in rows]
    assert a == sorted(b) == list(range(1, 36))
    assert [r["文艺页"] for r in rows] == ["449"] + ["450"] * 12 + ["451"] * 14 + ["452"] * 8
    assert len({(r["文艺页"], r["文艺栏"]) for r in rows}) == len(rows)
    assert [r["集成层"] for r in sorted(rows, key=lambda r: int(r["集成序"]))] == ["上"] * 13 + ["中"] * 22
    names = [r["正名"] for r in rows]
    assert Counter(names).most_common(1) == [("山字枕", 2)] and len(set(names)) == 34
    assert [(i, b[i - 1]) for i in a if names[i - 1] == "山字枕"] == [(24, 23), (32, 31)]
    assert "橫山一字" in rows[23]["定位提示"] and "三骨直起" in rows[31]["定位提示"]
    return rows, b


def increasing_length(b):
    # Longest ordered subsequence of the destination ranks.
    ends = []
    for i, x in enumerate(b):
        ends.append(1 + max((ends[j] for j in range(i) if b[j] < x), default=0))
    return max(ends)


def compare(b):
    inv = [(i + 1, j + 1) for i, x in enumerate(b) for j, y in enumerate(b) if i < j and x > y]
    fixed = [i for i, x in enumerate(b, 1) if i == x]
    # An item can stay in the retained sequence only if no retained pair is inverted.
    # Exhaustive check independent of the dynamic program above.
    for n in range(5):
        cuts = [c for c in combinations(range(1, 36), n)
                if all(x in c or y in c for x, y in inv)]
        if cuts:
            break
    assert len(inv) == 14 and len(fixed) == 17
    assert increasing_length(b) == len(b) - n == 31
    assert cuts == [(2, 21, 31, 35), (2, 21, 32, 35)]
    # A separate, purely name-based matching allows the two Shan names to cross.
    other = b.copy()
    other[23], other[31] = other[31], other[23]
    assert increasing_length(other) < increasing_length(b)
    return cuts, len(inv), len(fixed), increasing_length(other)


def shorter(order):
    # Align on independently recorded text and diagrams, never on the closest rank.
    with (HERE / "PILLOW-FORMS-SHORTER-WITNESSES-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 51
    for source, pages in [("S-157", [47]*4 + [48]*9 + [49]*5), ("S-197", [3]*3 + [4]*14 + [5]*16)]:
        group = [r for r in rows if r["来源"] == source]
        assert [int(r["序"]) for r in group] == list(range(1, len(pages)+1))
        assert [int(r["物页"]) for r in group] == pages
        for r in group:
            assert r["取舍"] in ("取", "弱", "留")
            assert bool(r["文艺序候选"]) == (r["取舍"] != "留")
            assert len(r) == 8 and r["栏位"] and r["条名试读"] and r["比对依据"]
        ranks = [int(r["文艺序候选"]) for r in group if r["文艺序候选"]]
        assert len(set(ranks)) == len(ranks) and all(1 <= i <= 35 for i in ranks)
        prefix = group[:18] if source == "S-157" else group[:17]
        assert [int(r["序"]) for r in prefix if r["取舍"] == "弱"] == ([10] if source == "S-157" else [4, 12])
        keep = [int(r["文艺序候选"]) for r in prefix]
        target = list(range(1, 14)) + list(range(31, 36))
        if source == "S-197":
            target.remove(11)
            assert [r["条名试读"] for r in group[17:] if r["取舍"] == "留"] == ["方枕", "十字枕", "品字枕"]
        assert [order[i-1] for i in keep] == target
        for strict in [False, True]:
            a = [int(r["文艺序候选"]) for r in prefix if not strict or r["取舍"] == "取"]
            b = [order[i-1] for i in a]
            assert increasing_length(b) == len(b)
            assert increasing_length(a) == len(a)-3
            print(source, "excluding weak" if strict else "including weak", len(a),
                  "longest retained from Wenyi, Jicheng:", increasing_length(a), increasing_length(b))


def render(rows, order):
    ink, dim, teal, brown = "#1A3343", "#4D6675", "#006D67", "#96451B"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1110" height="1578" viewBox="0 0 1110 1578" role="img" aria-labelledby="title desc">',
             '<title id="title">枕骨图式三十五项的逐项次序对照</title>',
             '<desc id="desc">两列由上到下各三十五项。相背、酒樽、象牙必在最小移项集合内。叠玉和第二个山字只须选择其一。编号为本次比较所加。</desc>',
             '<rect width="1110" height="1578" fill="#FCFBF7"/>',
             """<g font-family="'Noto Sans CJK SC','PingFang SC','Microsoft YaHei',sans-serif">"""]

    def text(x, y, value, size=20, color=ink, weight=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    def line(x1, x2, y, color):
        parts.append(f'<path d="M{x1} {y}H{x2}" stroke="{color}"/>')

    text(54, 49, "《神相全编》与《古今图书集成》   /   书影次序对照", 18, teal, 700)
    text(1056, 49, "WP-002P    ·    336", 17, dim, anchor="end")
    text(52, 112, "三十五项枕骨图式，哪些条目换了位置？", 39, ink, 700)
    text(54, 157, "左右各从上往下读。两版有 17 项序号相同，最多可让 31 项保持彼此先后。", 21, dim)
    line(54, 1056, 184, ink)
    text(54, 225, "文艺书局本   ·   卷十", 24, ink, 700)
    text(1056, 225, "《集成》  ·  第 473 册", 24, ink, 700, "end")
    text(54, 260, "物 449–452     页  /  右起栏", 17, dim)
    text(1056, 260, "物 105     上栏与中栏", 17, dim, anchor="end")
    text(555, 235, "同一图说左右相连", 18, dim, anchor="middle")
    for lo, hi in [(2, 8), (21, 26), (31, 35)]:
        parts.append(f'<rect x="46" y="{277+(lo-1)*32}" width="1018" height="{32*(hi-lo+1)}" fill="#F0F3F1"/>')
    for k in range(36):
        line(54, 1056, 277+k*32, "#E0E6E3")
    y = lambda i: 293 + (i - 1)*32
    for i, r in enumerate(rows, 1):
        z = order[i-1]
        left = f'{r["文艺页"]} / {r["文艺栏"]}'
        name = r["正名"] + ({24: " 甲", 32: " 乙"}.get(i, ""))
        color = teal if i in (2, 21, 35) else brown if i in (31, 32) else ink
        weight = 700 if color != ink else 400
        parts.append(f'<g id="pair-{i:02d}" data-to="{z}">')
        text(58, y(i)+6, left, 15, dim)
        text(166, y(i)+7, f"{i:02d}", 18, color, weight)
        text(211, y(i)+7, name, 20, color, weight)
        text(735, y(z)+7, name, 20, color, weight)
        text(912, y(z)+7, f"{z:02d}", 18, color, weight)
        text(1053, y(z)+6, r["集成层"]+"栏", 16, dim, anchor="end")
        parts.append("</g>")
    for i in sorted(range(1, 36), key=lambda j: abs(j-order[j-1])):
        j = order[i-1]
        color = teal if i in (2, 21, 35) else brown if i in (31, 32) else "#92A8AB"
        w = 3 if i in (2, 21, 31, 32, 35) else 1.5
        parts.append(f'<path d="M368 {y(i)} C502 {y(i)} 570 {y(j)} 707 {y(j)}" fill="none" stroke="{color}" stroke-width="{w}"/>')
    line(54, 1056, 1419, ink)
    text(54, 1458, "最少移四项", 21, ink, 700)
    text(213, 1458, "相背、酒樽、象牙都要移", 20, teal, 700)
    text(546, 1458, "再从叠玉与山字乙中选一个", 20, brown, 700)
    text(54, 1504, "山字甲另名横山一字。山字乙有三骨直起、下有横承的说明。甲乙及左右序号为本次所加。", 18, dim)
    text(54, 1540, "移项指取出一条再插入。连线表示图说配对，不能用来推定刊刻先后或谁抄自谁。", 18, dim)
    parts += ["</g>", "</svg>"]
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    rows, order = load()
    print("minimum moves, inversions, fixed positions, crossed Shan sensitivity:", compare(order))
    shorter(order)
    svg = render(rows, order)
    nodes = [e for e in ET.fromstring(svg).iter() if "data-to" in e.attrib]
    assert [int(e.get("data-to")) for e in nodes] == order
    if sys.argv[1:] == ["--write"]:
        SVG.write_text(svg, encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert SVG.read_text(encoding="utf-8") == svg
