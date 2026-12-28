"""核对两幅图的读点与分条。默认检查现有 SVG，--write 从 CSV 重画索引。"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "assets" / "research"
CHARTS = {
    177: ("191-193", "卷八  ·  新修紧要气色总图", 8, 21, 25, {"20"}),
    241: ("242-251", "卷十  ·  新修考正疾厄第三总图", 10, 14, 27, {"D10", "D11", "L5"}),
}
COLORS = {"同名": "#184f59", "异字": "#64488f", "疑读": "#9e431d",
          "待对": "#9e431d", "互释": "#64488f", "分题": "#64488f", "省称": "#64488f"}


def rows(filename):
    with (HERE / f"GONGDU-{filename}-R1.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def keys(value):
    return [] if value == "-" else value.split("+")


def check(page):
    span, _, middle, pairs, total, missing = CHARTS[page]
    dots = rows(f"{page}-LABELS")
    entries = rows(f"{span}-ENTRIES")
    labels = {r["id"]: r for r in dots}
    assert len(dots) == len(labels) == middle + 2 * pairs
    assert len({(r["x_pt"], r["y_pt"]) for r in dots}) == len(dots)
    expected = ([str(n) for n in range(1, 26)] if page == 177 else
                [f"{prefix}{n}" for prefix, end in (("D", 11), ("L", 12), ("T", 4))
                 for n in range(1, end + 1)])
    assert [e["entry"] for e in entries] == expected
    assert len(entries) == total
    assert {e["entry"] for e in entries if not keys(e["link_key"])} == missing
    lo, hi = map(int, span.split("-"))
    forward = set()
    for row in entries:
        pages = list(map(int, row["page"].split("-")))
        assert lo <= min(pages) <= max(pages) <= hi and pages == sorted(pages)
        forward.update((key, row["entry"]) for key in keys(row["link_key"]))
    reverse = set()
    for dot in dots:
        assert int(dot["pdf_page"]) == page and dot["comment"].strip()
        key = dot["id"][:3]
        assert 140 < int(dot["x_pt"]) < 370
        assert (188 if page == 177 else 344) < int(dot["y_pt"]) < (425 if page == 177 else 565)
        assert dot["relation"] in COLORS
        reverse.update((key, e) for e in keys(dot["entry"]))
    assert forward == reverse, forward ^ reverse
    for n in range(1, middle + 1):
        assert labels[f"M{n:02}"]["viewer_side"] == "中"
    for n in range(1, pairs + 1):
        a, b = [labels[f"P{n:02}{side}"] for side in "LR"]
        assert a["viewer_side"] + b["viewer_side"] == "左右"
        assert int(a["x_pt"]) < 255 < int(b["x_pt"])
        assert (a["entry"], a["y_pt"]) == (b["entry"], b["y_pt"])
    if page == 177:
        assert {d["id"][:3] for d in dots if d["entry"] == "-"} == {"P12", "P14", "P19"}
        assert labels["P02L"]["entry"] == "4+7"
        assert labels["P01L"]["reading"] == labels["P01R"]["reading"] == "日角"
    else:
        changes = {(d["list242"], d["article"]) for d in entries if d["list242"] != d["article"]}
        assert changes == {("命官", "命宫"), ("后卫", "亶中更名后卫"), ("浊阙", "浊关"), ("玄武", "元武")}
        assert all(d["entry"] != "-" for d in dots)
    print(f"{page} 页：{middle} 个轴签 + {pairs} 对，分条可对 {total-len(missing)}/{total}")
    return dots


def scenarios(dots):
    """先取有候选条号的读点。只变动文中明列的四个假设。"""
    grouped = Counter(r["id"][:3] for r in dots)
    base = sum(d["entry"] != "-" for d in dots)
    counts = defaultdict(list)
    for ears, tears, nostrils, combine in product((0, 1), repeat=4):
        n = base + ears * grouped["P12"] + tears * grouped["P14"] + nostrils * grouped["P19"]
        counts[n - combine].append((ears, tears, nostrils, combine))
    assert base == 44 and set(counts[45]) == {(0, 0, 1, 1), (0, 1, 0, 1), (1, 0, 0, 1)}
    print("177 页有限试算，各计数对应的方案数", {n: len(counts[n]) for n in sorted(counts)})


def render(page, dots):
    """按原页点数等比绘制文字中心。无原书底图、面部轮廓或区域推断。"""
    _, title, middle, pairs, _, _ = CHARTS[page]
    top = 190 if page == 177 else 348
    factor = 4.0 if page == 177 else 4.3
    ink, dim = "#14313e", "#516474"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 1280" width="1060" height="1280" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title} · 题签位置索引</title>',
        f'<desc id="desc">读者视角。{middle}处中轴和{pairs}对双侧题签。圆点为字串约中心，无面部边界。</desc>',
        '<rect width="1060" height="1280" fill="#fcfaf5"/>',
        '<g font-family="Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif">',
    ]

    def text(x, y, s, size=20, c=ink, align="start", weight=400):
        parts.append(f'<text x="{x:g}" y="{y:g}" fill="{c}" text-anchor="{align}" font-size="{size}" font-weight="{weight}">{escape(s)}</text>')

    def line(x1, y1, x2, y2, color="#dfe6e3"):
        parts.append(f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" stroke="{color}" fill="none"/>')

    text(52, 48, f"《公笃相法》   /   校勘用图     ·     PDF {page}", 20, dim)
    text(52, 102, title, 37, ink, weight=600)
    text(1004, 101, f"{middle} 处中轴  +  {pairs} 对双侧", 23, dim, "end")
    text(52, 148, "画面左", 18, dim)
    text(1008, 148, "画面右", 18, dim, "end")
    text(530, 148, "横纵刻度为原页点数，原点在页面左上", 18, dim, "middle")

    def px(x):
        return 530 + (x - 258) * factor

    def py(y):
        return 192 + (y - top) * factor

    for x in range(160, 361, 40):
        line(px(x), 180, px(x), 1110)
        text(px(x), 1140, str(x), 16, dim, "middle")
    for y in range(200 if page == 177 else 360, top+211, 40):
        line(74, py(y), 986, py(y))
        text(58, py(y)+5, str(y), 16, dim, "end")
    for r in dots:
        x, y = px(int(r["x_pt"])), py(int(r["y_pt"]))
        color = COLORS[r["relation"]]
        legend = f'{r["id"]}  {r["reading"]}  ({r["x_pt"]}, {r["y_pt"]})  {r["relation"]}  {r["entry"]}  {r["comment"]}'
        parts.append(f'<g id="{r["id"]}"><title>{escape(legend)}</title>')
        parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="4" fill="{color}"/>')
        # 相邻题字的横向间距有时不足两字，使用紧凑字号，点位始终不动。
        size = 19 if len(r["reading"]) > 2 else 20
        text(x, y-10, r["reading"], size, color, "middle", 600)
        parts.append("</g>")
    line(52, 1166, 1008, 1166, "#a9bab8")
    for x, label, meaning in ((52, "同名", "图文同名"), (305, "异字", "异字、省称、分题或互释"), (700, "疑读", "疑读或待对")):
        text(x, 1207, "●  " + meaning, 20, COLORS[label], weight=600)
    text(52, 1250, "点示题签约中心。文字按检索名横排。原图未划区，不能据此推定边界或人物左右。", 19, dim)
    parts.append("</g></svg>")
    data = "\n".join(parts) + "\n"
    assert len(ET.fromstring(data).findall(".//{*}circle")) == len(dots)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="重绘两个题签索引")
    args = parser.parse_args()
    for page in CHARTS:
        dots = check(page)
        if page == 177:
            scenarios(dots)
        path = OUTPUT / f"gongdu-{page}-labels-r1.svg"
        svg = render(page, dots)
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(svg, encoding="utf-8")
        assert path.read_text(encoding="utf-8") == svg, f"索引图与 CSV 不符，复查后用 --write 重绘 {path}"
