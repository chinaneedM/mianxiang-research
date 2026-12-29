"""Reproduce text audits 167–168. Inputs are transcription rows, never people."""
import csv
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv"
FIG = BASE.parent / "assets/research/gongdu-two-steps-white-color-r1.svg"
CYCLE = "木火土金水"
TERMS = "相旺废囚死"
TITLE = (
    "木形以青润浮腻气为本质 木形以紫红色 木形得白莹色 木形得黑暗色 木形得黄滞色 "
    "火形得红紫色 火形得白莹色 火形得黄暗色 火形得黑润色 火形得青腻色 "
    "金形得白莹色 金形得黑润色 金形得黄黯色 金形得红燥色 金形得青腻色 "
    "水形得黑暗色 水形得黄明之色 水形得青腻色 水形得红燥色 水形得白莹色 "
    "土形得黄润色 土形得青腻色 土形得红燥色 土形得白莹色 土形得黑黯色"
).split()
NUM = ("一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 "
       "廿一 廿二 廿三 廿四 廿五").split()
SEASONS = ("春夏秋冬三", "夏春秋冬三", "秋春夏冬三", "冬春夏秋三", "三春夏秋冬")
BREAKS = [0, 13, 25, 38, 50, 63, 74, 85, 97, 107, 118]
# Diplomatic order, transcribed independently of the proposed rules.
MARKS = """
相相 旺死 囚废 死旺 废囚
相旺 旺相 囚囚 死废 废死
相废 旺囚 废旺 囚相 死死
相死 旺囚 囚旺 死相 废废
相废 旺旺 囚死 死囚 废相
相相 死旺 废囚 囚废 旺死
相囚 死废 废相 囚死 旺旺
相旺 死废 废死 囚囚 旺相
相囚 死死 废旺 囚相 旺废
相死 死相 废废 囚旺 旺囚
相相 废囚 囚废 旺死 死旺
相旺 废死 囚囚 旺相 死废
相死 废废 囚旺 旺囚 死相
相囚 废旺 囚相 旺废 死死
相废 废相 囚死 旺旺 死囚
相相 旺死 废囚 死旺 囚废
相囚 旺废 废旺 死死 囚相
相旺 旺相 废死 死废 囚囚
相废 旺旺 废相 死囚 囚死
相死 旺囚 废废 死相 囚旺
相相 囚废 死旺 旺死 废囚
相囚 囚相 死死 旺废 废旺
相死 囚旺 死相 旺囚 废废
相旺 囚囚 死废 旺相 废死
相废 囚死 死囚 旺旺 废相
""".split()


def relation(first, second):
    return TERMS[(CYCLE.index(second) - CYCLE.index(first)) % 5]


ORDERS = BASE / "GONGDU-SEASONAL-ORDERS-R1.csv"


def verify_orders(index, orders):
    """Compare the two stated seasons without guessing a combined rank."""
    with orders.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == "卷八条 页 形 本色 前色 最忌令 次忌令 卷十三条 卷十三色词 同词 最忌令段页 次忌令段页".split()
        records = list(reader)
    assert len(records) == 5
    for i, row in enumerate(records):
        num, page, f, own, opposite, early, late, target, color, same, p, q = row
        assert num == NUM[i] and page == ["190", "190", "190–191", "191", "191"][i]
        assert f == "木火金水土"[i]
        assert own == "青润 红活 白莹 黑润 黄润".split()[i]
        assert opposite == "白滑 黑枯 红赤 黄暗而滞 青腻".split()[i]
        assert (early, late) == [("秋", "冬"), ("冬", "春"), ("夏", "三六九全月之土令"),
                                 ("三六九全月", "秋"), ("春", "夏")][i]
        assert target == "三 九 十四 十七 廿二".split()[i]
        assert (color == opposite) == (same == "是") == (i == 4)
        assert color[0] == opposite[0] and same in ("是", "否")
        assert color == "白莹 黑润 红燥 黄明 青腻".split()[i]
        for season, pair, where in [(early, "囚相", p), (late, "死死", q)]:
            t = CYCLE["春夏三秋冬".index(season[0])]
            c = CYCLE["青红黄白黑".index(color[0])]
            assert relation(f, c) == "囚"
            assert relation(f, t) + relation(t, c) == pair
            assert index[f, t, c] == (target, color, pair, where)


def verify(data=DATA, fig=FIG, orders=ORDERS):
    with data.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == "形序 色题原字 时令原字 段页 配对字面 分释形 分释时 校记".split()
        rows = list(reader)
    assert len(rows) == len(MARKS) == 125
    by_key = {}
    order, anomalies, white, triples = Counter(), [], {}, set()
    counts = Counter()
    by_step = defaultdict(Counter)
    disagreements, swapped, ambiguous = [], [], []
    readings = list(permutations("FTC", 2))
    scores = Counter()
    for i, row in enumerate(rows):
        num, title, season, pages, words, first, second, note = row
        a, b = divmod(i, 5)
        assert (num, title) == (NUM[a], TITLE[a])
        expected = ("春夏三秋冬" if a == 2 else SEASONS[a//5])[b]
        if expected == "三":
            expected = "三六九全月" + ("" if i == 115 else "之土令")
        assert season == expected
        page = 326 + sum(z < i for z in BREAKS)
        assert pages == (f"{page}–{page+1}" if i in BREAKS else str(page))
        x, y = MARKS[i]
        assert first == ("死者形质暗害而也" if i == 41 else x + "者形质也")
        tail = "又" + y + "时令也" if x == y else y + "者时令也"
        assert second == {37: "死者令时也", 43: "相者时", 67: "相差时令也"}.get(i, tail)
        if i in (37, 41, 43, 67):
            ambiguous.append((num, season))
        if i == 0:
            assert words == "得木之相气"
            order["single"] += 1
        elif i == 40:
            assert words == "一相一因"
            order["other"] += 1
        else:
            assert len(words) == 4 and words[0] == "一"
            assert words[2] == ("再" if x == y else "一")
            literal = words[1] + words[3]
            if literal == x + y:
                order["same"] += 1
            else:
                assert literal == y + x
                order["reversed"] += 1
                swapped.append((num, season))
        if i in (0, 2, 37, 40, 41, 43, 58, 63, 67, 115):
            assert note
        F = title[0]
        T = CYCLE["春夏三秋冬".index(season[0])]
        C, = [e for c, e in zip("青红黄白黑", CYCLE) if c in title]
        triples.add((F, T, C))
        by_key[F, T, C] = (num, title[3:5], x+y, pages)
        left, right = relation(F, T), relation(T, C)
        assert x == left
        if y != right:
            anomalies.append((num, season, y, right))
        if C == "金" and season in ("春", "夏"):
            white[F, season] = y
        # Check what is lost if only the aggregate distribution is read.
        counts[x+y] += 1
        by_step[T, C][y] += 1
        combined = TERMS[(TERMS.index(x)+TERMS.index(y)) % 5]
        if combined != relation(F, C):
            disagreements.append((num, season))
        key = dict(F=F, T=T, C=C)
        predicted = {pair: relation(key[pair[0]], key[pair[1]]) for pair in readings}
        for l, r in product(readings, repeat=2):
            scores["".join(l), "".join(r)] += (predicted[l], predicted[r]) == (x, y)
    assert triples == set(product(CYCLE, repeat=3))
    verify_orders(by_key, orders)
    assert swapped == [("一", "秋"), ("十二", "冬"), ("十三", "冬")]
    assert order == {"single": 1, "other": 1, "same": 120, "reversed": 3}
    assert anomalies == [("三", "春", "废", "囚"), ("三", "夏", "囚", "废"),
                         ("七", "夏", "囚", "废"), ("七", "春", "废", "囚")]
    assert disagreements == [a[:2] for a in anomalies]
    assert not set(disagreements).intersection(ambiguous + swapped)
    assert len(ambiguous) == 4 and len(scores) == 36
    assert scores["FT", "TC"] == 121 and max(v for k, v in scores.items() if k != ("FT", "TC")) == 29
    assert scores["FT", "CT"] == 29 and scores["FT", "FC"] == 25
    assert scores["TF", "CT"] == 7
    assert sum(max(c.values()) for c in by_step.values()) == 121
    assert {k: dict(v) for k, v in by_step.items() if len(v) > 1} == {
        ("木", "金"): {"废": 2, "囚": 3}, ("火", "金"): {"囚": 2, "废": 3}}
    for j in (0, 1):
        assert Counter(p[j] for p in MARKS) == {v: 25 for v in TERMS}
    assert len(counts) == 25
    assert {k: v for k, v in counts.items() if v != 5} == {"死废": 6, "旺囚": 6, "死囚": 4, "旺废": 4}
    tags = [t for t in ET.parse(fig).iter("{http://www.w3.org/2000/svg}text") if t.get("id")]
    index = {t.get("id"): t.text for t in tags}
    expected = {"cell-" + f + s: m for (f, s), m in white.items()}
    expected.update({"rule-春": "囚", "rule-夏": "废", "count": "121 / 125"})
    assert len(tags) == len(index) and index == expected
    return rows


if __name__ == "__main__":
    print(f"PASS: {len(verify())} readings, three reversals, four exceptions, 36 directed comparisons and SVG.")
