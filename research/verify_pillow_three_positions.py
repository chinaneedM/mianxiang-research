"""Test compatibility of statements, not people. Generate the four-case comparison."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SVG = HERE / "GONGDU-PILLOW-THREE-POSITIONS-R1.svg"

# (name, red heading number, page, top count, top shape, lower shape,
#  upper larger, upper beyond auricle, lower level with ear rim).
# None means no condition asserted here. This is a transcription of explicit
# conditions only. Shape constraints are not inherited across sentences.
RULES = {
    "A": ("三星福寿骨", 21, 110, 1, "圆", "圆", True, True, True),
    "B": ("承露秉玉骨", 21, 110, 1, "方", "圆", None, None, None),
    "C": ("顺品字骨", 30, 113, 1, None, None, None, None, None),
    "D": ("反品字骨", 30, 113, 2, None, None, None, None, None),
}


def compatible(obs):
    assert len(obs) == 6
    return "".join(k for k, r in RULES.items() if all(
        x is None or y is None or x == y for x, y in zip(obs, r[3:])))


def verify():
    with (HERE / "GONGDU-BONE-HEADING-AND-CLAUSE-R1.csv").open(encoding="utf-8", newline="") as f:
        headings = {int(r["式次"]): r for r in csv.DictReader(f)}
    for name, n, p, *_ in RULES.values():
        row = headings[n]
        assert row["来源"] == "S-194" and row["起页"] == str(p)
        assert name in (row["首称"] + row["原页异同或附称"]) or (
            name in {"顺品字骨", "反品字骨"} and row["首称"] == "碧玉品字骨")
    assert compatible((1, None, None, None, None, None)) == "ABC"
    assert compatible((2, None, None, None, None, None)) == "D"
    assert compatible((1, "圆", "圆", True, True, True)) == "AC"
    assert compatible((1, "方", "圆", True, True, True)) == "BC"
    assert compatible((1, "圆", "圆", False, True, True)) == "C"
    assert compatible((1, "方", "圆", False, False, False)) == "BC"
    with (HERE / "PILLOW-FORMS-SHORTER-WITNESSES-R1.csv").open(encoding="utf-8", newline="") as f:
        h = {int(r["序"]): r["条名试读"] for r in csv.DictReader(f) if r["来源"] == "S-197"}
    assert [h[i] for i in (9, 11, 27)] == ["三星枕", "乘露枕", "品字枕"]


def render():
    ink, dim, teal, rust, line = "#182F41", "#425D6C", "#006F68", "#974814", "#B8C8CB"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="1336" viewBox="0 0 1050 1336" role="img" aria-labelledby="h d">',
           '<title id="h">只看上一下二，分不出三星、承露和顺品</title>',
           '<desc id="d">按第21式与第30式的文字重画位置。三星上圆大下圆小，承露上方下圆，顺品只数一上二下，反品为二上一下。十字符号只标位置。</desc>',
           '<rect width="1050" height="1336" fill="#FCFBF6"/>',
           """<g font-family="'Noto Sans CJK SC','PingFang SC','Microsoft YaHei',sans-serif">"""]

    def text(x, y, s, size=22, color=ink, weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')

    def rule(y, x=55, w=940, color=line):
        out.append(f'<path d="M{x} {y}h{w}" stroke="{color}" stroke-width="1.4"/>')

    def shape(x, y, kind, size, color):
        if kind == "圆":
            out.append(f'<circle cx="{x}" cy="{y}" r="{size}" stroke="{color}" fill="none" stroke-width="5"/>')
        elif kind == "方":
            out.append(f'<rect x="{x-size}" y="{y-size}" width="{size*2}" height="{size*2}" stroke="{color}" fill="none" stroke-width="5"/>')
        else:
            assert kind is None
            out.append(f'<path d="M{x-12} {y}h24M{x} {y-12}v24" stroke="{color}" stroke-width="4.5" stroke-linecap="round"/>')

    text(55, 55, "公笃相法    /    卷五骨相图说", 20, teal, 700)
    text(830, 55, "WP-002P  ·  344", 18, dim)
    text(52, 127, "只见「上一下二」，能定名吗？", 47, ink, 700)
    text(55, 181, "第 21 式按形状细分。第 30 式只写上下数目，两种说法可以同时符合。", 24, dim)
    rule(214, color=ink)
    comments = {
        "A": ["上圆而大，高过耳廓。", "下二圆而小，平过耳轮。"],
        "B": ["上方，下二圆。", "本句未重述大小、耳位。"],
        "C": ["上一，下二。", "本句未指定方圆和大小。"],
        "D": ["上二，下一。", "与左边相比，上下数目相反。"],
    }
    for i, (k, r) in enumerate(RULES.items()):
        x = 55 if i % 2 == 0 else 552
        y = 262 + 354 * (i // 2)
        name, n, p, top, upper, lower, larger, *_ = r
        color = teal if n == 21 else rust
        out.append(f'<g id="case-{k}" data-page="{p}">')
        text(x, y, k+"   "+name, 28, color, 700)
        text(x + 271, y - 1, f"{n} 式  /  物 {p}", 18, dim)
        for level, count, kind in [(0, top, upper), (1, 3-top, lower)]:
            for dx in ([0] if count == 1 else [-60, 60]):
                shape(x+207+dx, y+79+level*85, kind, 33 if larger and level == 0 else 22, color)
        for j, s in enumerate(comments[k]):
            text(x, y+235+j*35, s, 22)
        out.append('</g>')
        rule(y+298, x, 441)
    text(55, 976, "怎样读图", 23, dim, 700)
    text(202, 976, "圆和方按字面画。十字只标位置，不表示骨的形状。", 22, dim)
    text(202, 1013, "离得多远、占多大均未定。只有 A 的上下相对大小有明文。", 21, dim)
    rule(1054, color=ink)
    text(55, 1106, "如果只记录了三处的上下分布", 28, ink, 700)
    text(55, 1160, "上一下二", 24, teal, 700)
    text(244, 1160, "A、B、C 都须保留。确认上方下圆后，剩 B 和 C。", 23)
    text(55, 1204, "上二下一", 24, rust, 700)
    text(244, 1204, "在这四条中只合 D。不能据此排除书中其他描述。", 23)
    rule(1244)
    text(55, 1292, "据 S-194 物理页 110、113 整理。图为文字关系示意，未复原原图，不标人体坐标。", 20, dim)
    out.extend(["</g>", "</svg>"])
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    verify()
    svg = render()
    cases = [e for e in ET.fromstring(svg).iter() if e.get("data-page")]
    assert [e.get("id") for e in cases] == ["case-" + k for k in RULES]
    assert [int(e.get("data-page")) for e in cases] == [r[2] for r in RULES.values()]
    if sys.argv[1:] == ["--write"]:
        SVG.write_text(svg, encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert SVG.read_text(encoding="utf-8") == svg
    print("Three-position compatibility checks passed for the four readings.")
