"""Check the passage-level transcription table and render its textual relations."""
import csv
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "PILLAR-PASSAGES-R1.svg"


def records():
    with (ROOT / "PILLAR-PASSAGES-R1.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [r["键"] for r in rows] == [k + str(i) for k in "ABC" for i in range(1, 6)]
    assert [r["组"] for r in rows] == list("甲" * 5 + "乙" * 5 + "丙" * 5)
    for row in rows:
        assert len(row) == 13 and None not in row and None not in row.values()
        assert int(row["物页"]) > 0 and row["来源"].startswith("S-")
        assert row["语法"] in {"称名", "又名", "如", "释义", "亦为", "一曰"}
        assert len(list(ROOT.glob(f'RESEARCH-NOTE-{row["札记"]}-*.md'))) == 1
    return {r["键"]: r for r in rows}


def named(r):
    # These are the references actually specified, not inferred waypoints.
    return tuple(r[k] for k in ("参照一", "明说经过", "参照二") if r[k])


def check(d):
    assert {k for k, r in d.items() if r["明说经过"]} == {"A5"}
    assert {k for k, r in d.items() if r["数量用语"] == "二"} == {"B1"}
    assert d["B2"]["语法"] == d["C5"]["语法"] == "如"
    assert all(d[k]["数量用语"] == "名五" for k in ("B3", "B4", "B5"))
    assert [d[k]["对象"] for k in ("B3", "B4", "B5")] == ["金神骨", "金神骨", "金城骨"]
    assert named(d["A5"]) == ("山根", "印堂", "百会")
    assert named(d["C1"]) == named(d["C2"]) == ("印堂", "天庭")
    assert [named(d[k]) for k in ("C3", "C4", "C5")] == [("后颈",), ("鼻",), ("大椎之骨节", "百会")]
    # Deliberately try joining the two half-routes. Identify the false citations.
    pairs = []
    for x in ("A1", "A2", "A3", "A4"):
        for y in ("A1", "A2", "A3", "A4"):
            a, b = d[x], d[y]
            if a["参照二"] == b["参照一"]:
                assert named(a) + named(b)[1:] == named(d["A5"])
                assert (a["物页"], a["段落"]) != (b["物页"], b["段落"])
                pairs.append((x, y))
    assert pairs == [("A1", "A3"), ("A1", "A4"), ("A2", "A3"), ("A2", "A4")]
    assert [p for p in pairs if d[p[0]]["物页"] == d[p[1]]["物页"]] == [("A1", "A3")]
    return pairs


def render(d):
    ink, grey, green, rust = "#152C3C", "#445E6D", "#09665F", "#94441D"
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="1240" viewBox="0 0 1240 1240" role="img" aria-labelledby="title desc">',
         '<title id="title">天柱与玉柱，十五处原文的部位与称名</title>',
         '<desc id="desc">上表点名三处者只有公笃相法物理页一七二浙江段。一七五页分属廿一与廿三。下表分别呈现左右两根、比作双柱、五柱别名与天柱不同所指。</desc>',
         '<rect width="1240" height="1240" fill="#FCFCF9"/>',
         """<g font-family="'Noto Sans CJK SC','PingFang SC','Microsoft YaHei',sans-serif">"""]

    def label(x, y, t, size=19, color=ink, bold=False, anchor="start"):
        s.append(f'<text x="{x}" y="{y}" fill="{color}" font-weight="{700 if bold else 400}" font-size="{size}" text-anchor="{anchor}">{escape(t)}</text>')

    def line(x1, x2, y, color="#D6DEDE", thick=1):
        s.append(f'<path d="M{x1} {y}H{x2}" fill="none" stroke="{color}" stroke-width="{thick}"/>')

    def dot(x, y):
        s.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{green}"/>')

    def row(k, y):
        r = d[k]
        s.append(f'<g id="{k}">')
        label(52, y, k, 16, grey, True)
        label(103, y, f'{r["来源"]} · {r["物页"]}', 17, grey)
        label(242, y, r["段落"], 18, ink)
        label(394, y, r["对象"], 19, ink, True)
        return r

    label(52, 51, "《公笃相法》文献对读     /     骨相图说", 18, green, True)
    label(1187, 51, "WP-002P     ·     325–334", 16, grey, anchor="end")
    label(50, 115, "天柱与玉柱，原文各指哪里？", 42, ink, True)
    label(52, 159, "按原句记录参照和称名。横向排列只表示行文顺序，不能用来量取脸部距离。", 21, grey)
    line(52, 1188, 187, ink, 2)
    label(52, 231, "甲    四段短句，一段完整叙述", 25, green, True)
    dot(861, 222)
    label(882, 229, "句内明写", 17, grey)
    label(1002, 229, "空白为本句未写", 17, grey)
    coords = {"山根": 615, "印堂": 766, "百会": 917}
    for x, t in ((52, "号"), (103, "来源 · 物理页"), (242, "段落"), (394, "称名"), (993, "辨读")):
        label(x, 278, t, 16, grey)
    for t, x in coords.items():
        label(x, 278, t, 18, ink, True, "middle")
    for i in range(5):
        k, y = f"A{i+1}", 323 + 49*i
        if i == 4:
            s.append(f'<rect x="42" y="{y-31}" width="1156" height="49" fill="#E3F2ED"/>')
        line(52, 1188, y-31)
        r = row(k, y)
        pts = [coords[n] for n in named(r)]
        line(pts[0], pts[-1], y-7, green, 3)
        for x in pts:
            dot(x, y-7)
        label(993, y, r["形势或限定"], 17, green if i == 4 else grey, i == 4)
        s.append("</g>")
    label(52, 578, "同页易误读", 18, rust, True)
    label(183, 578, "A1、A3 都在 175 页，分属两段。要引山根、印堂、百会连续出现的原句，请用 A5。", 18, ink)
    for group, y0, title in (("B", 641, "乙    根数、比喻与别名"), ("C", 900, "丙    天柱在前额、后颈、鼻与脑后的不同用法")):
        line(52, 1188, y0-34, ink, 1.5)
        label(52, y0, title, 23, green, True)
        for j in range(5):
            k, y = f"{group}{j+1}", y0+44+j*39
            line(52, 1188, y-26)
            r = row(k, y)
            label(583, y, r["语法"], 17, rust, True)
            places = " → ".join(named(r))
            label(655, y, places or "未给起止", 17, grey)
            label(928, y, r["形势或限定"], 17, ink)
            s.append("</g>")
    line(52, 1188, 1131, ink, 2)
    label(52, 1167, "S-194 公笃相法　｜　S-079、153 人相编　｜　S-146 秦校麻衣相法　｜　S-171 神相水镜集　｜　S-643 人伦广鉴集说", 17, grey)
    label(52, 1205, "资料范围为表列十五处。点、线和箭头仅供查句，原图、人体测量与效验均未纳入。", 17, grey)
    s += ["</g>", "</svg>"]
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    data = records()
    pairs = check(data)
    svg = render(data)
    doc = ET.fromstring(svg)
    assert [g.get("id") for g in doc.findall(".//{*}g") if g.get("id")] == list(data)
    assert len(doc.findall(".//{*}circle")) == 12  # includes legend
    if sys.argv[1:] == ["--write"]:
        FILE.write_text(svg, encoding="utf-8")
    else:
        assert not sys.argv[1:]
        assert FILE.read_text(encoding="utf-8") == svg
    print("15 records. Spliced pairs:", pairs, "Direct full phrase: A5.")
