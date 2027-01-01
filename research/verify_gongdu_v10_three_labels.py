"""Build a register from the four plate tables. Points denote type centres only."""
from pathlib import Path
from xml.sax.saxutils import escape
import csv
import io
import sys

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "assets/research/gongdu-v10-three-labels-r1.svg"
TABLE = HERE / "GONGDU-V10-THREE-LABELS-R1.csv"
PAGES = (177, 239, 241, 253)
WANTED = {"天真": "D10", "命宫": "D11", "三阴": "L5"}


def read(key):
    with (HERE / f"GONGDU-{key}-R1.csv").open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def verify(plates):
    items = read("242-251-ENTRIES")
    linked = {r["entry"] for r in plates[241]}
    assert [len(plates[n]) for n in PAGES] == [50, 39, 38, 18]
    assert len(items) == 27 and len(linked) == 24
    assert {r["article"]: r["entry"] for r in items if r["entry"] not in linked} == WANTED
    assert {r["entry"] for r in items if r["link_key"] == "-"} == set(WANTED.values())
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(["entry241", "name", "page", "label_count", "label_ids", "page_points_pt"])
    expected = {"天真": [0, 2, 0, 0], "命宫": [1, 0, 0, 0], "三阴": [2, 0, 0, 2]}
    for name, key in WANTED.items():
        for n, count in zip(PAGES, expected[name]):
            points = [p for p in plates[n] if p["reading"] == name]
            assert len(points) == count
            if count:
                assert [r["viewer_side"] for r in points] == (["中"] if count == 1 else ["左", "右"])
            out.writerow([key, name, n, count, "/".join(p["id"] for p in points) or "-",
                          "/".join(p["x_pt"] + " " + p["y_pt"] for p in points) or "-"])
    def span(n, word):
        left, right = sorted(float(r["x_pt"]) for r in plates[n] if r["reading"] == word)
        return right - left

    def offset(n, name, anchor):
        y = [float(r["y_pt"]) for r in plates[n] if r["reading"] == name]
        y0, = [float(r["y_pt"]) for r in plates[n] if r["reading"] == anchor]
        return sum(y) / len(y) - y0

    assert [offset(177, "三阴", "印堂"), offset(253, "三阴", "元首")] == [48, 48.125]
    a, b = [span(n, "三阴") for n in (177, 253)]
    u, v = [span(n, "命门") for n in (177, 253)]
    assert (a, b, u, v) == (89, 48.25, 185, 180)
    # Stress the measured centres by up to 2 pt per endpoint in the adverse direction.
    assert (a - 4) / (u + 4) > (b + 4) / (v - 4)
    assert span(239, "天真") == 85.25
    active = {r["id"]: r for r in plates[239]}
    assert [float(active["P07" + side]["y_pt"]) - float(active["P06" + side]["y_pt"])
            for side in "LR"] == [12, 12.75]
    return buf.getvalue()


def draw(plates):
    ink, sub, teal, red = "#162d39", "#516673", "#006b66", "#a7361c"
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1070" viewBox="0 0 1360 1070" role="img" aria-labelledby="ttl desc">',
             '<title id="ttl">天真、命宫、三阴在四图中的题签位置</title>',
             '<desc id="desc">按版面字心平移。177有命宫与三阴，239有天真，241未见三名独签，253有三阴。仅示题字。</desc>',
             '<rect width="1360" height="1070" fill="#fbfaf6"/>',
             '<g font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">']

    def label(x, y, s, size=18, color=ink, weight=400, align="start"):
        lines.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}">{escape(s)}</text>')

    def rule(x1, y1, x2, y2, color="#d9e1df", width=1):
        lines.append(f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{width}"/>')

    label(49, 44, "《公笃相法》   /   卷八、十、十一     ·     图签校读", 18, teal, 700)
    label(48, 97, "天真、命宫、三阴，在哪一幅图里有独立题签？", 37, ink, 700)
    label(50, 139, "各图以印堂或元首的字心为原点，保持原页方向与相同比例。圆点标示原签字心，旁注为今排。", 19, sub)
    label(1090, 46, "●  核查的三名", 17, red, 700)
    label(1232, 46, "●  邻签", 17, sub)
    heads = ["卷八  ·  气色", "卷十  ·  部位考正", "卷十  ·  疾厄", "卷十一  ·  危险"]
    notes = ["命宫居中，三阴左右各一签", "两处天真另在枢、机下方", "全图未辨三名独签", "三阴与屏藩各自成对"]
    for i, n in enumerate(PAGES):
        x, y = 50 + 650 * (i % 2), 172 + 397 * (i // 2)
        rule(x, y, x + 610, y, teal if n == 241 else ink, 2)
        label(x, y + 35, str(n), 24, teal, 700)
        label(x + 68, y + 34, heads[i], 21, ink, 700)
        label(x + 610, y + 33, notes[i], 17, red if n == 241 else sub, 500, "end")
        origin, = [r for r in plates[n] if r["reading"] == ("印堂" if n == 177 else "元首")]
        ox, oy, scale = x + 305, y + 93, 4.22
        rule(ox, oy - 35, ox, oy + 273)
        for dy in (0, 20, 40, 60):
            rule(x + 12, oy + scale * dy, x + 598, oy + scale * dy, "#e1e4df")
        shown = []
        for p in plates[n]:
            dx = float(p["x_pt"]) - float(origin["x_pt"])
            dy = float(p["y_pt"]) - float(origin["y_pt"])
            if abs(dx) > 64 or dy < 0 or dy > 65:
                continue
            tx, ty = ox + scale * dx, oy + scale * dy
            focus = p["reading"] in WANTED
            color = red if focus else (teal if p == origin else sub)
            name = p["reading"] + ("?" if p["relation"] == "疑读" else "")
            lines.append(f'<g id="p{n}-{p["id"]}"><title>{n} {p["id"]} {p["x_pt"]}, {p["y_pt"]} pt</title>')
            lines.append(f'<circle cx="{tx:g}" cy="{ty:g}" r="{5 if focus else 3.5}" fill="{color}"/>')
            label(tx, ty - 10, name, 18 if focus else 16, color, 700 if focus else 500, "middle")
            lines.append("</g>")
            shown.append(p["id"])
        assert len(shown) == (15, 11, 13, 8)[i], (n, shown)
        assert all(p["id"] in shown for p in plates[n] if p["reading"] in WANTED)
    rule(50, 960, 1310, 960, "#a5b6b5")
    label(50, 999, "读图范围", 18, teal, 700)
    label(160, 999, "原点左右各 64 pt，向下 65 pt。横线间隔 20 pt。问号表示暂读。左右按读者所见。", 18, sub)
    label(50, 1036, "判读限度", 18, teal, 700)
    label(160, 1036, "有无独签据全部 145 处题字核查。图中仅展示局部，字心距离不代表人体距离，未见题签处不补点。", 18, sub)
    return "\n".join(lines + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    data = {n: read(f"{n}-LABELS") for n in PAGES}
    for path, content in [(TABLE, verify(data)), (ART, draw(data))]:
        if sys.argv[1:] == ["--write"]:
            path.write_text(content, encoding="utf-8")
        elif path.read_text(encoding="utf-8") != content:
            raise ValueError(f"Mismatch: {path.name}")
    print("PASS: 145 labels, 27 entries, 3 unlinked names, 12 comparisons")
