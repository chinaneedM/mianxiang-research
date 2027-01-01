"""Check the six lower-face labels per plate and regenerate the textual position plot."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets/research/gongdu-lower-face-order-r1.svg"
INK, TEAL, RUST, GRAY, RULE = "#182f42", "#05685f", "#9f3e20", "#526374", "#c3ced0"


def plate(page):
    with (ROOT / f"GONGDU-{page}-LABELS-R1.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    keys = ("命符", "浊关", "生化关", "血海")
    data = {}
    for name, count in zip(keys, (2, 2, 1, 1)):
        found = sorted((r for r in rows if r["reading"] == name), key=lambda r: float(r["x_pt"]))
        assert len(found) == count
        assert all(int(r["pdf_page"]) == page for r in found)
        if name == "浊关":
            assert all((r["relation"] == "疑读") == (page == 241) for r in found)
        data[name] = [(float(r["x_pt"]), float(r["y_pt"])) for r in found]
    a, b, c, d = (data[k] for k in keys)
    assert b[0][0] < a[0][0] < d[0][0] < a[1][0] < b[1][0]
    assert a[0][0] < c[0][0] < a[1][0]
    assert a[0][1] == a[1][1] and b[0][1] == b[1][1]
    paired = [r for r in rows if r["id"].startswith("P")]
    assert len(paired) == 28
    assert max(float(r["y_pt"]) for r in paired if r["reading"] != "浊关") == a[0][1]
    assert max(float(r["y_pt"]) for r in rows) == c[0][1]
    gaps = (b[0][1]-a[0][1], c[0][1]-b[0][1])
    width = a[1][0]-a[0][0]
    assert (*gaps, width) == {239: (11.5, 25.75, 77.75), 241: (11, 23, 71)}[page]
    assert min(gaps) > 2*4  # stress test, not a measurement of uncertainty
    assert abs(d[0][1]-b[0][1]) <= 2*4
    return data, gaps, width


def render():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="780" viewBox="0 0 1440 780" role="img" aria-labelledby="title desc">',
           '<title id="title">命符、浊关与生化关的图签次序</title>',
           '<desc id="desc">两图均为浊关字心低于命符而高于生化关。只比较书页，不界定人体部位。</desc>',
           '<rect width="1440" height="780" fill="#faf9f5"/>',
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">']
    def label(x, y, words, size, color=INK, weight=400, anchor="start"):
        out.append(f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{words}</text>')
    def line(x, y, u, v, color=RULE, stroke=1, dash="none"):
        out.append(f'<path d="M{x:g} {y:g} L{u:g} {v:g}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-dasharray="{dash}"/>')
    label(64, 57, "《公笃相法》   /   卷十图签校读", 21, TEAL, 700)
    label(1376, 57, "S-194     ·     物理页 239 / 241", 19, GRAY, 400, "end")
    label(64, 125, "两腮的“浊关”在图上排得最低吗？", 42, INK, 700)
    label(64, 174, "两图的浊关字心均低于口角的命符，高于口下的生化关。下图按原页字心作点，图面左右照录。", 23, GRAY)
    line(64, 208, 1376, 208, INK, 2)
    line(720, 230, 720, 646)
    for page, center, title in [(239, 380, "新修考正部位第二图"), (241, 1060, "新修考正疾厄第三总图")]:
        data, (first, second), width = plate(page)
        x0 = (data["命符"][0][0]+data["命符"][1][0])/2
        y0 = data["命符"][0][1]
        label(center-295, 263, f"{page}   /   {title}", 25, INK, 700)
        for delta in [0, first, first+second]:
            line(center-292, 351+delta*3.8, center+292, 351+delta*3.8, RULE, 1.5, "5 6")
        for name, color, dy in [("命符", INK, -21), ("浊关", RUST, 42),
                                ("生化关", TEAL, 43), ("血海", GRAY, -21)]:
            for x, y in data[name]:
                u, v = center+(x-x0)*3.8, 351+(y-y0)*3.8
                faint = page == 241 and name == "浊关"
                fill = "#faf9f5" if faint else color
                out.append(f'<circle cx="{u:g}" cy="{v:g}" r="7" stroke="{color}" stroke-width="3" fill="{fill}"/>')
                label(u, v+dy, name, 21, color, 700, "middle")
        line(center-295, 569, center+295, 569)
        for dx, word, gap, color in [(-295, "命符至浊关", first, RUST), (25, "浊关至生化关", second, TEAL)]:
            label(center+dx, 613, word, 19, GRAY)
            label(center+dx+138, 614, f"{gap:g} pt", 25, color, 700)
    line(64, 660, 1376, 660, INK, 2)
    label(64, 704, "空心点表示第 241 页末字待核。第 242 页总目作“浊阙”，第 250 页分条作“浊关”。", 20)
    label(64, 742, "两幅都以命符横行为基准，横纵同比例。数值为 PDF 字心纵距，不代表人体距离或区域边界。", 19, GRAY)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    svg = render()
    if parser.parse_args().write:
        OUT.write_text(svg, encoding="utf-8")
    assert svg == OUT.read_text(encoding="utf-8")
    print("PASS: lower-face labels on 239 and 241, SVG and vertical order")
