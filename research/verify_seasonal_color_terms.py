"""Verify seasonal text alignments in note 177 without assigning scores to people."""
import csv
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "FOUR-SEASONS-TWENTY-COLOR-READINGS-R1.csv"
SPLIT = ROOT / "GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv"
FIG = ROOT.parent / "assets/research/seasonal-color-terms-in-three-texts-r1.svg"
SEASONS = "春夏秋冬"
COLORS = "青赤白黄黑"
CYCLE = "木火土金水"
REL = ["同", "令生色", "令克色", "色克令", "色生令"]


def best(source, target):
    """Upper bound for a single replacement per source character, ties allowed."""
    bins = defaultdict(Counter)
    for a, b in zip(source, target):
        bins[a][b] += 1
    return sum(max(counts.values()) for counts in bins.values())


def verify(data=DATA, split=SPLIT, fig=FIG):
    with data.open(encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        assert next(r) == "时令 旧表色目 照胆经卷上 相理衡真 卷十三依总说推读 卷十三第二字依木火金水土五形列 比较关系".split()
        records = list(r)
    assert len(records) == 20
    index = {}
    with split.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            season = row["时令原字"]
            if season not in SEASONS:
                continue
            title = row["色题原字"]
            color, = [color for color in COLORS if color in title.replace("红", "赤")]
            key = (season, color, title[0])
            assert key not in index
            index[key] = row["分释时"].removeprefix("又")[0]
    assert len(index) == 100
    by_rel = defaultdict(list)
    exceptional = []
    for i, (s, c, z, h, g, five, label) in enumerate(records):
        j, k = divmod(i, 5)
        assert (s, c) == (SEASONS[j], COLORS[k])
        assert z == ("旺相囚死死", "死旺相相囚", "囚死旺囚相", "相囚死囚旺")[j][k]
        assert h == ("旺相囚死休", "休旺死相囚", "死囚旺休相", "相死休囚旺")[j][k]
        offset = (CYCLE.index("木火金土水"[k]) - CYCLE.index("木火金水"[j])) % 5
        assert label == REL[offset] and g == "相旺废囚死"[offset]
        by_rel[label].append((z, h, g))
        assert five == "".join(index[s, c, form] for form in "木火金水土")
        for f, t in zip("木火金水土", five):
            if t != g:
                exceptional.append((s, c, f))
    assert exceptional == [("春", "白", "木"), ("春", "白", "火"), ("夏", "白", "木"), ("夏", "白", "火")]
    z, h, g = [list(col) for col in list(zip(*records))[2:5]]
    assert [sum(a == b for a, b in zip(x, y)) for x, y in [(z,h), (z,g), (h,g)]] == [12, 6, 4]
    assert best(z, g) == 14 and best(g, z) == 16
    assert all(z[i] == h[i] for i in range(20) if g[i] in "相旺")
    # Construct a dictionary on each single season and check only the three omitted seasons.
    for a in range(4):
        training = range(5*a, 5*a+5)
        mapping = {h[i]: g[i] for i in training}
        assert mapping == dict(zip("旺相死囚休", "相旺废囚死"))
        assert sum(mapping[h[i]] == g[i] for i in range(20) if i not in training) == 15
    # In the parallel readings as printed, count matching words, not outcomes.
    options = Counter()
    for seq in permutations("相旺废囚死"):
        cv = dict(zip("旺相死囚休", seq))
        options[sum(record[5].count(cv[record[3]]) for record in records)] += 1
    assert max(options) == 96 and options[96] == 1
    expected = {}
    for i, label in enumerate(REL):
        z1, h1, g1 = ["".join(col) for col in zip(*by_rel[label])]
        assert len(set(h1)) == len(set(g1)) == 1
        expected[f"relation-{i}"] = label
        expected[f"z-{i}"] = "  ".join(z1)
        expected[f"h-{i}"] = h1[0]
        expected[f"g-{i}"] = g1[0]
    fields = [t for t in ET.parse(fig).iter("{http://www.w3.org/2000/svg}text") if t.get("id")]
    assert len(fields) == len(expected)
    assert {t.get("id"): t.text for t in fields} == expected
    return records


if __name__ == "__main__":
    print(f"PASS: {len(verify())} common season/color pairs, four held-out seasons and 120 mappings.")
