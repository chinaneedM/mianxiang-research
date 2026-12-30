"""Rebuild the paper-position figure and check label placement, never facial anatomy."""
import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "SHANLIN-AGE-CHART-COMPARISON-R1.svg"
TITLES = {
    "S-079": ("1587　人相编", "物 6 右图 · 圈心"),
    "S-097": ("1602　人相编", "第一册物 5 右图 · 首字上缘"),
    "S-650": ("1882　文兴堂", "物 2 下左图 · 首字上缘"),
    "S-099": ("1925　神相全编", "物 63 · 首字上缘"),
    "S-146": ("1925　麻衣相法", "第一册物 4 · 首字上缘"),
    "S-001": ("公笃相法", "物 6 · 两字框中心"),
}


def load():
    coords = {}
    with (HERE / "SHANLIN-AGE-CHART-ANCHORS-R1.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            src, side = r["source"], r["side"]
            assert (src, side) not in coords
            assert r["page"] == {"S-079": "6", "S-097": "5", "S-650": "2", "S-099": "63", "S-146": "4"}[src]
            assert r["mark"] in TITLES[src][1]
            pts = [(int(r[s+"_x"]), int(r[s+"_y"])) for s in ("fu", "bian", "shan")]
            assert all(0 <= x < int(r["width"]) and 0 <= y < int(r["height"]) for x, y in pts)
            coords[src, side] = pts
    with (HERE / "GONGDU-06-AGE-LABEL-WINDOWS.csv").open(encoding="utf-8") as f:
        boxes = list(csv.DictReader(f))
    assert len(boxes) == 6
    for side, ages in (("左", [21, 24, 30]), ("右", [20, 23, 29])):
        pts = []
        for age, word in zip(ages, ("辅角", "边城", "山林")):
            row, = (r for r in boxes if int(r["age"]) == age)
            assert (row["viewer_side"], row["label"], row["pdf_page"]) == (side, word, "6")
            pts.append(tuple((int(row[d+"0"]) + int(row[d+"1"]))/2 for d in "xy"))
        coords["S-001", side] = pts
    assert set(coords) == {(s, side) for s in TITLES for side in "左右"}
    return coords


def compare(src, side, pts):
    (a, b), (x, y), (u, v) = pts
    direction = -1 if side == "左" else 1
    assert direction * (x - a) > 0
    dx, dy = u - x, v - y
    if src == "S-001":
        assert -dy > abs(dx)
        margin = -dy - abs(dx)
    else:
        assert direction * dx > abs(dy)
        margin = direction * dx - abs(dy)
    # Each endpoint can move independently by e on each axis.
    assert margin > 4 * 2
    return dx, dy, margin / 4


def render(coords):
    c = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1016" viewBox="0 0 1080 1016" role="img" aria-labelledby="title desc">',
         '<title id="title">六张流年图中辅角、边城、山林的纸面相对位置</title>',
         '<desc id="desc">图左与图右分列。五张旧图山林签在边城签外，公笃本在上。不同取点方法分别标明，未将字签换算成人脸位置。</desc>',
         '<rect width="1080" height="1016" fill="#FCFBF7"/>',
         '<g font-family="Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif">']
    def label(x, y, s, size=18, color="#223F49", weight=400, anchor="start"):
        c.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>')
    def line(x, y, xx, yy, col="#D1DAD9"):
        c.append(f'<path d="M{x} {y}L{xx} {yy}" stroke="{col}" stroke-width="1.3"/>')
    label(44, 54, "山林在边城的哪一边？", 33, weight=700)
    label(44, 93, "比较六张流年图上的印字。五张旧图向外排，《公笃相法》这张图向上排。", 21)
    label(44, 150, "版本与取点", 20, weight=700)
    label(482, 150, "图左", 19, weight=700, anchor="middle")
    label(866, 150, "图右", 19, weight=700, anchor="middle")
    colors = ["#126681", "#74716B", "#B23E21"]
    for i, (src, (name, ref)) in enumerate(TITLES.items()):
        top = 171 + i * 111
        line(44, top, 1036, top)
        base = top + (107 if src == "S-001" else 42)
        label(44, top+44, name, 22, weight=700)
        label(44, top+78, ref, 16, "#516870")
        for side, mid in (("左", 482), ("右", 866)):
            points = coords[src, side]
            (ax, _), (bx, by), _ = points
            scale = 75 / abs(bx - ax)
            line(mid-145, base, mid+145, base, "#DBDAD1")
            ages = (21, 24, 30) if side == "左" else (20, 23, 29)
            for (x, y), word, age, col in zip(points, ("辅角", "边城", "山林"), ages, colors):
                px, py = round(mid + (x-bx)*scale, 1), round(base + (y-by)*scale, 1)
                c.append(f'<circle cx="{px}" cy="{py}" r="5.7" fill="{col}"/>')
                label(px, round(py+25, 1), f"{word} {age}", 16, col, 600, "middle")
    line(44, 882, 1036, 882)
    label(44, 918, "两侧按读者视角。数字是各签岁次，浅线穿过边城签。点的颜色表示题名。", 18)
    label(44, 951, "各小图把辅角与边城的横距缩放到同宽，纵向同比例。不得跨图比较绝对距离。", 18)
    label(44, 984, "图内的点仅代指字签或旁圈，不能据此给真人面部划界。详见研读札记 316、356。", 18)
    c.append("</g></svg>")
    return "\n".join(c)+"\n"


if __name__ == "__main__":
    data = load()
    for (s, side), points in data.items():
        print(s, side, compare(s, side, points))
    svg = render(data)
    assert len(ET.fromstring(svg).findall(".//{*}circle")) == len(TITLES) * 6
    if sys.argv[1:] == ["--write"]:
        OUT.write_text(svg, encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert OUT.read_text(encoding="utf-8") == svg
