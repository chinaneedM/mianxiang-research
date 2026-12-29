"""Rebuild the three page-coordinate indexes from transcribed labels, without a source PDF."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "assets" / "research"
# The origins are page points, not coordinates on a person.
PAGES = {
    223: ("卷十", "新修考正部位第一图", 200, 9, 15, "图中左右异名各自保留。灰蓝色为图读，赭色为疑读。"),
    239: ("卷十", "新修考正部位第二图", 280, 11, 14, "正文 24 条中有 23 条候选。中勾陈未辨独签。机、枢为疑读。"),
    253: ("卷十一", "新修考正危险总图", 220, 6, 6, "图上 18 处题签可对 12 条。原书的危险分类仅作历史文字索引。"),
}
COLORS = {"图读": "#34556b", "同名": "#135952", "异字": "#714997",
          "分题": "#714997", "疑读": "#96400c"}


def read(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def validate(page, dots, terms):
    _, _, start, mid, pairs, _ = PAGES[page]
    items = {r["id"]: r for r in dots}
    assert len(items) == len(dots) == mid + 2 * pairs
    assert len({(r["x_pt"], r["y_pt"]) for r in dots}) == len(dots)
    assert all(r["pdf_page"] == str(page) and r["reading"] and r["comment"]
               and r["relation"] in COLORS for r in dots)
    assert all(148 <= float(r["x_pt"]) <= 365 and start <= float(r["y_pt"]) <= start + 254
               for r in dots)
    for i in range(1, mid + 1):
        r = items[f"M{i:02d}"]
        assert r["viewer_side"] == "中" and 250 <= float(r["x_pt"]) <= 265
    for i in range(1, pairs + 1):
        a, b = (items[f"P{i:02d}{s}"] for s in "LR")
        assert a["viewer_side"] + b["viewer_side"] == "左右"
        assert float(a["x_pt"]) < 256 < float(b["x_pt"])
        assert a["entry"] == b["entry"]
    entries = defaultdict(list)
    for r in dots:
        key = r["entry"]
        entries[key].append(r["reading"])
        if r["relation"] == "同名":
            assert r["reading"] in terms[key].split("／")
    if page == 223:
        assert set(entries) == {"-"}
        for i, expected in [(8, ["肺管", "肝管"]), (13, ["膜", "肠"]),
                            (14, ["小肠", "大肠"]), (15, ["子宫", "膀胱"])]:
            assert [items[f"P{i:02d}{s}"]["reading"] for s in "LR"] == expected
    elif page == 239:
        assert set(entries) == {k for k in terms if k.startswith("C")} - {"C12"}
        assert entries["C03"] == ["祖气", "祖气", "天门", "天门"]
        assert entries["C01"] == ["天关"] and entries["C06"] == ["右弼", "左辅"]
        assert entries["C21"] == ["气海", "血海"] and entries["C10"] == ["枢", "机"]
        assert all(r["relation"] == "疑读" for r in dots if r["entry"] == "C10")
        assert len({r["entry"] for r in dots if r["relation"] != "疑读"}) == 22
    else:
        assert set(entries) == {k for k in terms if k.startswith("H")}
        assert Counter(map(len, entries.values())) == {1: 6, 2: 6}
        assert all(set(v) == {terms[k]} for k, v in entries.items())
        assert entries["H07"] == ["三阴"] * 2 and entries["H11"] == ["元武"] * 2


def render(page, dots):
    volume, title, start, mid, pairs, caption = PAGES[page]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 1440" width="1180" height="1440" role="img" aria-labelledby="title desc">',
        f'<title id="title">《公笃相法》{title}题签索引</title>',
        f'<desc id="desc">{caption} 坐标表示原页字串约中心。图面方向，无人体边界。</desc>',
        '<rect width="1180" height="1440" fill="#fcfaf5"/>',
        '<g font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">',
    ]

    def label(x, y, word, size, color="#183544", anchor="start", weight=400):
        parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(word)}</text>')

    def line(x1, y1, x2, y2, color="#dee5e2"):
        parts.append(f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}"/>')

    label(54, 52, f"《公笃相法》  /  {volume}     ·     原页题签索引", 21, "#506777")
    label(1126, 52, f"PDF   {page}", 22, "#506777", "end", 600)
    label(54, 113, title, 42, weight=700)
    label(1126, 111, f"中部 {mid} 处    两侧 {pairs} 对    共 {len(dots)} 处", 23, "#506777", "end")
    line(54, 143, 1126, 143, "#9bb4af")
    label(54, 183, "图面左", 19, "#506777")
    label(1126, 183, "图面右", 19, "#506777", "end")
    label(590, 183, "左上为页面原点    /    刻度单位为 PDF 点", 18, "#506777", "middle")

    def px(x):
        return 590 + (x - 257) * 4.1

    def py(y):
        return 233 + (y - start) * 4.1

    for x in range(160, 361, 40):
        line(px(x), 216, px(x), 1270)
        label(px(x), 1295, str(x), 16, "#657b82", "middle")
    for y in range(start, start + 250, 40):
        line(92, py(y), 1090, py(y))
        label(75, py(y)+6, str(y), 16, "#657b82", "end")
    for r in dots:
        x, y = px(float(r["x_pt"])), py(float(r["y_pt"]))
        color = COLORS[r["relation"]]
        detail = "   ".join(r[k] for k in ("id", "reading", "x_pt", "y_pt", "entry", "relation", "comment"))
        parts.append(f'<g id="{r["id"]}"><title>{escape(detail)}</title>')
        parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="3.8" fill="{color}"/>')
        label(x, y - 10, r["reading"], 21, color, "middle", 600)
        parts.append('</g>')
    line(54, 1317, 1126, 1317, "#9bb4af")
    label(54, 1356, caption, 20, weight=600)
    label(54, 1401, "圆点只标字串约中心。", 18, "#506777")
    legend = {"图读": "图读", "同名": "同名", "分题": "异字或分题", "疑读": "疑读"}
    colors = {COLORS[d["relation"]] for d in dots}
    x = 1100
    for key, name in reversed(legend.items()):
        if COLORS[key] in colors:
            label(x, 1401, "●  " + name, 18, COLORS[key], "end", 600)
            x -= 90 + 19 * len(name)
    parts.append("</g></svg>")
    data = "\n".join(parts) + "\n"
    assert len(ET.fromstring(data).findall(".//{*}circle")) == len(dots)
    return data


def verify(write=False):
    terms = {r["entry"]: r["term"] for r in read("GONGDU-24-12-REGION-CROSSWALK-R1.csv")}
    for page in PAGES:
        rows = read(f"GONGDU-{page}-LABELS-R1.csv")
        validate(page, rows, terms)
        data = render(page, rows)
        svg = OUTPUT / f"gongdu-{page}-labels-r1.svg"
        if write:
            OUTPUT.mkdir(parents=True, exist_ok=True)
            svg.write_text(data, encoding="utf-8")
        assert svg.read_text(encoding="utf-8") == data, f"figure {page} differs from transcription"
        print(f"PASS: page {page}, {len(rows)} label centers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="重画三张题签索引")
    verify(parser.parse_args().write)
