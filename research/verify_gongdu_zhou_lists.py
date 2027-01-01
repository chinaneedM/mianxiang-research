"""核对卷十三两周条两列次序，可加四份完整条文独立比字。"""
import csv
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
with (root / "GONGDU-V13-ZHOU-LISTS-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 10
for j, row in enumerate(rows):
    assert (row["列"], row["原序"]) == (("专门", "用神")[j//5], str(j%5+1))
    assert (row["页"], row["S559"], row["S235"]) == ("299", "67", "124")
    assert row["S194"] == "7070 7070 7070 7070 7071 7072 7072–7073 7073 7073 7073–7074".split()[j]
    assert row["S187"] == "3748 3749 3749 3749 3749 3751 3751–3752 3752 3752 3753".split()[j]
    assert bool(row["所知"]) == (j >= 5)
left = [r["原词"].removesuffix("相法") for r in rows[:5]]
right = [r["原词"] for r in rows[5:]]
ends = [r["所知"] for r in rows[5:]]
assert left == "精神 气魄 骨质 灵根 举止动静".split()
assert right == "灵根 精神 举止动静 言词 神气".split()
assert ends == "才智 贵贱 容量 行为 心理及吉凶".split()
links = [(i+1, right.index(t)+1) for i, t in enumerate(left) if t in right]
assert links == [(1, 2), (4, 1), (5, 3)]
assert not any(x == y for x, y in zip(left, right))
fig = ET.parse(root.parent / "assets/research/gongdu-v13-zhou-lists-r1.svg")
for i, row in enumerate(rows):
    e = fig.find(f".//*[@id='term{i}']")
    assert e.text == row["原词"] and int(e.get("y")) == 258 + 67*(i%5)
    assert int(e.get("x")) == (112 if i < 5 else 614)
    if i >= 5:
        end = fig.find(f".//*[@id='end{i-5}']")
        assert end.text == row["所知"] and int(end.get("y")) == 257 + 67*(i-5)
paths = fig.findall(".//*[@data-match]")
assert len(paths) == len(links)
for path, (a, b) in zip(paths, links):
    assert path.get("data-match") == f"{a}-{b}"
    assert path.get("d").startswith(f"M310 {250+67*(a-1)} ")
    assert path.get("d").endswith(f"552 {250+67*(b-1)}")


def check_excerpts(paths):
    # 只折叠本段实际用到的异体。鉴、监及持、时保留差别。
    to_simplified = str.maketrans("兩則動參單學專從戶據時東業極氣為無當簡紋細羈舉術詞詳論貴賤質轉鑑長門靈靜風體",
                                 "两则动参单学专从户据时东业极气为无当简纹细羁举术词详论贵贱质转鉴长门灵静风体")
    seq = []
    for j, path in enumerate(paths):
        raw = "".join(Path(path).read_text(encoding="utf-8-sig").split())
        assert raw.startswith("1." if j == 1 else "一．")
        body = re.sub(r"[。．，；;、,.]", "", raw[2:]).translate(to_simplified)
        assert len(body) == 188 and body.endswith("是为当时要法也")
        assert body.split("专门之法立矣如")[1].split("多从")[0] == "".join(t+"相法" for t in left)
        assert body.split("其用神则以其")[1].split("是为当时")[0] == "".join(
            x+"如何而知其"+y for x,y in zip(right, ends))
        seq.append(body)
    runs = [[(i, a, b) for i,(a,b) in enumerate(zip(seq[0],s),1) if a != b] for s in seq[1:]]
    assert runs == [[(3, "持", "时")], [(10, "鉴", "监")], []], runs
    print("每份188字。S-187第3字时，S-559第10字监，S-235按表转简后相合。")


if len(sys.argv) == 5:
    check_excerpts(sys.argv[1:])
elif len(sys.argv) != 1:
    sys.exit("用法：verify_gongdu_zhou_lists.py [S194 S187 S559 S235]")
print("两列十项与图一致，逐位零同，移位三同。")
