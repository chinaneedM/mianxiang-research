"""Audit textual coverage in Gongdu vol. 10. No individual or diagnostic inputs."""
from collections import Counter
from csv import DictReader
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parent
ELEMENTS = "木火土金水"
GENERATES = dict(zip(ELEMENTS, "火土金水木"))
CONTROLS = dict(zip(ELEMENTS, "土金水木火"))
SEASONS = dict(zip("春夏秋冬", "木火金水"))


def read(stem):
    with (BASE / (stem + "-R1.csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def compare(color, target):
    if color == target:
        return "同"
    if CONTROLS[color] == target:
        return "克"
    if CONTROLS[target] == color:
        return "受克"
    if GENERATES[color] == target:
        return "生"
    assert GENERATES[target] == color
    return "受生"


def coverage():
    # Ordered by location, then season. Abstract elements, not calendar dates.
    pairs = Counter((compare(c, p), compare(c, t))
                    for c, p, t in product(ELEMENTS, repeat=3))
    assert len(pairs) == 25 and set(pairs.values()) == {5}
    types = Counter()
    for (place, season), n in pairs.items():
        types[place == "克", season == "克"] += n
    assert types == {(True, True): 5, (True, False): 20,
                     (False, True): 20, (False, False): 80}
    for allowed, expected in [({"同", "生", "受生"}, 45),
                              ({"同", "生"}, 20), ({"同", "受生"}, 20)]:
        assert sum(n for key, n in pairs.items() if set(key) <= allowed) == expected
    return types


def check(rows):
    assert len(rows) == 7 and all(r["口角"] == "水" for r in rows)
    assert {r["检验组"] for r in rows} == set("明枯黯惨")
    seen = {}
    for r in rows:
        group = r["检验组"]
        word, page, section = {
            "明": ("黄明", "237–238", "廿二"), "枯": ("黄气浮枯", "237–238", "廿二"),
            "黯": ("黄黯不润", "245", "九"), "惨": ("黑惨", "245", "九")
        }[group]
        assert (r["原词"], r["底本页"], r["条目"]) == (word, page, section)
        if group == "明":
            assert (r["时令"], r["季称"], r["原文限定"]) == ("未分", "未分时", "不吉")
            continue
        for s in r["时令"]:
            assert (group, s) not in seen
            seen[group, s] = (r["季称"], r["原文限定"])
    assert len(seen) == 12
    assert seen["枯", "冬"] == ("冬令", "必死亡")
    assert seen["黯", "冬"] == ("冬之水令", "可至死")
    for s in "春夏秋":
        assert seen["枯", s] == ("三时", "虽病不危")
        assert seen["黯", s] == ("二时", "亦无危险")  # retain the print reading
    for s in "春夏秋冬":
        assert seen["惨", s] == ("二令", "可危亡不治" if s in "春夏" else "可救")
    assert compare("土", "水") == "克"
    assert [compare("土", t) for t in SEASONS.values()] == ["受克", "受生", "生", "克"]
    water = {s: compare("水", t) for s, t in SEASONS.items()}
    assert water == {"春": "生", "夏": "克", "秋": "受生", "冬": "同"}
    # Compare the set outside each hypothetical same/generation clause.
    marked = {s for s in SEASONS if seen["惨", s][1] == "可危亡不治"}
    for permitted, exceptions in [({"同", "生", "受生"}, {"春"}),
                                  ({"同", "生"}, {"春"}), ({"同", "受生"}, set())]:
        assert {s for s in marked if water[s] in permitted} == exceptions


def lips(rows):
    assert len(rows) == len({tuple(r.values()) for r in rows}) == 22
    assert {r["物页"] for r in rows} == set("223 226 237 239 241 249 250".split())
    for page, ids in [("239", ("M09", "M10")), ("241", ("M08", "M09"))]:
        got = [(r["定位"], r["对象"], r["名称或所指"]) for r in rows if r["物页"] == page]
        assert got == [(ids[0], "上唇", "气海"), (ids[1], "下唇", "血海")]
    assert [(r["定位"], r["名称或所指"]) for r in rows if r["原文关系或图读"] == "内属正系"] == [
        ("C21", "丹田"), ("L9", "丹田"), ("L10", "关元")]
    assert [r["名称或所指"] for r in rows if r["原文关系或图读"] == "连带"] == ["胃", "肾"]


if __name__ == "__main__":
    lips(read("GONGDU-V10-LIP-RELATIONS"))
    check(read("GONGDU-V10-MOUTH-CORNER-READINGS"))
    print("PASS: 22 lip records, 7 clauses, 125 combinations", coverage())
