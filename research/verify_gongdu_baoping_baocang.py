"""Rebuild the label comparison with --write. Otherwise check it against four source indexes."""
from pathlib import Path
import argparse
import csv
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
TARGET = BASE.parent / "assets/research/gongdu-baoping-baocang-r1.svg"
PANELS = [
    (223, "考正部位第一图", "P13L M07 P13R M08", "膜 脾 肠 胃", "- - - -"),
    (239, "考正部位第二图", "P12L M07 P12R M08", "宝屏 宝阙 宝屏 宝仓", "C16 C15 C16 C20"),
    (241, "疾厄第三总图", "P09L M06 P09R M07", "宝屏 宝阙 宝屏 宝仓", "T3 L8 T3 D8"),
    (253, "危险总图", "M04 M05", "宝阙 宝仓", "H10 H08"),
]


def draw():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="580" viewBox="0 0 1280 580" role="img" aria-labelledby="t d">',
           '<title id="t">鼻准两旁与人中附近的十四处图签</title>',
           '<desc id="d">223页脾下题胃。239和241页宝阙两侧各题宝屏，下题宝仓。253页保留宝阙与宝仓，未单列宝屏。仅供定位图签。</desc>',
           '<rect width="1280" height="580" fill="#faf9f5"/>',
           '<g font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">']
    ink, teal, rust, soft = "#183144", "#06665f", "#974421", "#435d6b"

    def label(x, y, size, value, color=ink, align="middle", weight=400):
        out.append(f'<text x="{x:g}" y="{y:g}" text-anchor="{align}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>')

    label(42, 45, 17, "公笃相法    /    卷十至十一     ·     图签对读    01", teal, "start", 600)
    label(42, 98, 37, "宝屏在两旁，宝仓在中线", ink, "start", 700)
    label(42, 134, 19, "四图按脾或宝阙的字心对齐。圆点代表字心，字签移到点旁，左右依读者所见。", soft, "start")
    total = 0
    for j, (page, title, ids, terms, entries) in enumerate(PANELS):
        with (BASE / f"GONGDU-{page}-LABELS-R1.csv").open(encoding="utf-8-sig", newline="") as f:
            source = list(csv.DictReader(f))
        index = {r["id"]: r for r in source}
        assert len(index) == len(source) and all(int(r["pdf_page"]) == page for r in source)
        selected = [index[key] for key in ids.split()]
        assert [r["reading"] for r in selected] == terms.split()
        assert [r["entry"] for r in selected] == entries.split()
        assert sum(r["reading"] == "宝屏" for r in source) == (2 if page in (239, 241) else 0)
        assert sum(r["reading"] == "宝仓" for r in source) == (0 if page == 223 else 1)
        left = 40 + j * 304
        cx, cy = left + 143, 305
        out.append(f'<rect x="{left}" y="166" width="286" height="292" rx="10" fill="#ffffff" stroke="#c8d4d3"/>')
        label(cx, 201, 20, f"{page}   {title}", ink, weight=600)
        out.append(f'<path d="M {cx} 222 V 437" stroke="#b9c8c7" stroke-dasharray="4 5"/>')
        center, below = selected[-3] if page != 253 else selected[0], selected[-1]
        x0, y0 = float(center["x_pt"]), float(center["y_pt"])
        assert center["viewer_side"] == below["viewer_side"] == "中"
        assert float(below["y_pt"]) > y0
        for row in selected:
            x = cx + 4.5 * (float(row["x_pt"]) - x0)
            y = cy + 4.5 * (float(row["y_pt"]) - y0)
            side = row["viewer_side"]
            assert {"左": x < cx, "右": x > cx, "中": abs(x - cx) < 10}[side]
            color = rust if row["relation"] == "疑读" else teal if side != "中" else ink
            text = row["reading"] + ("?" if row["relation"] == "疑读" else "")
            out.append(f'<circle id="p{page}-{row["id"]}" cx="{x:g}" cy="{y:g}" r="5" fill="{color}"/>')
            label(x, y - 15, 23, text, color, weight=600)
            label(x, y + 26, 15, row["id"], soft)
            total += 1
    assert total == 14
    label(42, 509, 18, "问号沿用原页索引的疑读。第 253 页未单列宝屏。各页的部位范围不能由字心距离推算。", rust, "start")
    label(42, 545, 17, "依据 S-001 四张图签索引重排，图内统一放大 4.5 倍。仅供版本查字，不表示人体结构或诊断关系。", soft, "start")
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    svg = draw()
    ET.fromstring(svg)
    if args.write:
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        TARGET.write_text(svg, encoding="utf-8")
    assert TARGET.read_text(encoding="utf-8") == svg
    print("PASS: 14 label centers from four page indexes")
