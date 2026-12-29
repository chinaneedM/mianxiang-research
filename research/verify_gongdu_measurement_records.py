"""Verify historical text transcription and arithmetic, not personal scoring."""
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
P = Path(__file__).parent

def read(name):
    with (P / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def main():
    weights = read("GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv")
    expected = {"F1": (4, 100), "F2": (4, 100), "F4A": (2, 100),
                "F4H": (12, 70), "F4B": (18, 30), "F5": (15, 100)}
    # Each sequence follows its own table. A balanced swap would evade a sum-only check.
    transcriptions = {
        "F1": "形质25 精神25 气色25 声音25",
        "F2": "形质30 精神25 气色30 声音15",
        "F4A": "头面至颈项70 颈项下全身30",
        "F4H": ("两目24 印堂7 上停全额10 两眉6 中岳6 两颧6 水星4 两耳2 人中2 "
                "牙齿1 发鬓1 法令两腮合项1"),
        "F4B": ("两手3 两足2 股肱2 两乳2 脐腹2 亶中2 颈项2 玉茎3 谷道1 腰臀2 背脊2 "
                "腋毛1 少胁1 两膝1 两肩1 螺骨1 肘骨1 足踵1"),
        "F5": ("两目35 印堂10 中岳8 两眉8 两颧8 人中4 天仓4 地库4 水星4 牙齿3 "
               "两耳4 泪堂3 发鬓2 法令2 两腮1"),
    }
    groups = defaultdict(list)
    for r in weights:
        groups[r["scheme"]].append(r)
    assert set(groups) == set(expected)
    for key, (n, total) in expected.items():
        g = groups[key]
        assert len(g) == n
        assert " ".join(r["label"] + r["points"] for r in g) == transcriptions[key], key
        assert [int(r["index"]) for r in g] == list(range(1, n+1))
        assert {int(r["declared_total"]) for r in g} == {total}
        assert sum(int(r["points"]) for r in g) == total
        assert len({r["label"] for r in g}) == n
        page = {"F1": "283", "F2": "283", "F4A": "286", "F4H": "286",
                "F4B": "286", "F5": "287"}[key]
        assert {r["S001_PDF页"] for r in g} == {page}
    fifth = {r["label"]: int(r["points"]) for r in groups["F5"]}
    assert fifth["两颧"] == 8 and fifth["发鬓"] == 2 and "两额" not in fifth
    fourth = {r["label"]: int(r["points"]) for r in groups["F4H"]}
    assert fourth["发鬓"] == 1 and fourth["法令两腮合项"] == 1
    assert fourth["两颧"] == 6 and fourth["两目"] == 24 and fifth["两目"] == 35
    assert fourth["两目"] * 100 != fifth["两目"] * 70
    assert fourth["印堂"] * 100 == fifth["印堂"] * 70
    rel = read("GONGDU-SIX-CHANNELS-RELATION-CLAUSES-R1.csv")
    assert [r["entry"] for r in rel] == [f"Q{i:02d}" for i in range(1, 7)]
    assert Counter(r["末句组合型"] for r in rel) == {"A": 4, "B": 2}
    assert [r["S001_末句页"] for r in rel] == ["221", "221", "222", "222", "222", "223"]
    for r in rel:
        a = r["末句组合型"] == "A"
        assert r["末句手侧关系"] == ("正系|通过系" if a else "正系|连带系")
        assert r["末句足侧关系"] == ("应系|连带系" if a else "应系|通过系")
    c24 = read("GONGDU-C24-RELATION-WORD-INDEX-R1.csv")
    assert [r["entry"] for r in c24] == [f"C{i:02d}" for i in range(1, 25)]
    assert sum(len(set(r["opening_relation_words"].split("|"))) for r in c24) == 38
    assert sum("|" in r["opening_relation_words"] for r in c24) == 10
    assert [int(r["S001_条首页"]) for r in c24] == [
        227, 227, 227, 228, 228, 229, 229, 230, 230, 231, 231, 232,
        232, 233, 234, 234, 235, 235, 236, 236, 237, 237, 238, 238]
    assert c24[16]["opening_relation_words"] == "连带系"
    # An explicitly hypothetical independent combination reading of paragraph 5.
    sums = Counter(map(sum, product([15, 20], [15, 20], [15, 20], [5, 10])))
    assert sums == {50: 1, 55: 4, 60: 6, 65: 4, 70: 1}
    clauses = read("GONGDU-METHOD3-CLAUSE-AUDIT-R1.csv")
    assert [r["entry"] for r in clauses] == [f"M3-{i:02d}" for i in range(1, 13)]
    assert Counter(r["算术类型"] for r in clauses) == {
        "完整列项": 5, "合并分值": 1, "部分小计": 2, "直接总值": 3, "符号约束": 1}
    # Read in paragraph order. "|" selects an alternative within a term.
    # The last two rows represent partial sums; the pair counts are not multipliers.
    assert [r["S001_PDF页"] for r in clauses] == (
        ["284"] * 3 + ["284–285"] + ["285"] * 5 + ["285–286", "286", "286"])
    assert [r["配对数_择一"] for r in clauses] == [""] * 6 + ["2", "3"] + [""] * 4
    assert [r["原文明列总分条件"] for r in clauses] == [
        "", "", "70–80", "60–70", "50–60", "", "35–45", "", "20或25", "10或15", "0", "负值未定"]
    terms = [
        "30+25+15+30|25|20", "30+25+15+20|10", "25|20+20|15+15+20",
        "25|20+20+20+10", "20|15+20|15+20|15+10|5", "25|20+25|20", "20|15+25", "15|10+20",
    ]
    assert [r["明列分量_按文序"] for r in clauses] == terms + [""] * 4
    column = "列项可见值或小计或直接总值"
    assert [r[column] for r in clauses[8:]] == ["20|25", "10|15", "0", ""]
    for i, row in enumerate(clauses):
        if i < 8:
            choices = [list(map(int, a.split("|"))) for a in row["明列分量_按文序"].split("+")]
            vals = list(map(sum, product(*choices)))
            assert row[column] == "|".join(map(str, sorted(set(vals))))
            if i == 4:
                assert Counter(vals) == sums
        if i < 6:
            assert int(row["独立组合次数_仅明列列项"]) == len(vals)
        else:
            assert not row["独立组合次数_仅明列列项"]
        if i in (2, 3, 4):
            low, high = map(int, row["原文明列总分条件"].split("–"))
            assert sum(not low <= v <= high for v in vals) == int(row["超明列区间次数_假设检验"])
        else:
            assert not row["超明列区间次数_假设检验"]
    assert [r[column] for r in clauses[6:8]] == ["40|45", "30|35"]
    assert all(r["算术类型"] == "部分小计" for r in clauses[6:8])
    # Check only abstract historical labels and completeness, not ages or predictions.
    era_group = read("GONGDU-ERA-GROUP-CLAUSES-R1.csv")
    assert [r["entry"] for r in era_group] == [f"R{i:02d}" for i in range(1, 10)]
    assert Counter(r["乱时文字层"] for r in era_group) == {
        "明列一三互换": 3, "泛述反用": 3, "援引前法": 3}
    assert [r["entry"] for r in era_group if r["过渡明示置换"]] == ["R02"]
    assert [r["entry"] for r in era_group if r["乱时明示置换"]] == ["R02", "R03", "R04"]
    assert {r["乱时明示置换"] for r in era_group if r["乱时明示置换"]} == {"3|2|1"}
    assert [r["S001_PDF页"] for r in era_group] == [
        "295–296", "296", "296", "296–297", "297", "297", "297–298", "298", "298"]
    assert [r["过渡新一至三所对应旧组"] for r in era_group] == ["", "3|1|2"] + [""] * 7
    # The only explicit transitional permutation.
    assert era_group[1]["过渡明示置换"] == "2|3|1"
    def compose(a, b):
        return tuple(a[x - 1] for x in b)
    identity = (1, 2, 3)
    reverse, cycle = (3, 2, 1), (2, 3, 1)
    inverse = tuple(map(int, era_group[1]["过渡新一至三所对应旧组"].split("|")))
    assert compose(cycle, inverse) == compose(inverse, cycle) == identity
    assert compose(reverse, reverse) == identity
    assert compose(cycle, compose(cycle, cycle)) == identity
    assert compose(cycle, cycle) != reverse
    era = read("GONGDU-FIVE-ERA-TERMS-R1.csv")
    assert [r["entry"] for r in era] == [f"E{i:02d}" for i in range(1, 6)]
    assert [r["时代原称"] for r in era] == ["极盛", "次盛", "一治一乱", "极乱", "次乱"]
    assert all(len(r["尤多项"].split("|")) == 3 and len(r["次之项"].split("|")) == 2 for r in era)
    assert "形格" in era[1]["尤多项"].split("|")
    assert "形格之眉目" in era[3]["尤多项"].split("|")
    assert "精神" in era[4]["尤多项"].split("|")
    assert [r["S001_PDF页"] for r in era] == ["303", "303–304"] + ["304"] * 3
    assert [r["列举后应年数"] for r in era] == ["15|10|8", "10|8|5", "2|3", "", ""]
    assert [r["列举提前年数"] for r in era] == ["", "", "2|3", "12|10|8", "8|5|3"]
    assert [r["运限措辞"] for r in era] == ["多提后", "虽提后", "多正受", "多提前", "多提前"]
    check_supplement()
    if __package__:
        from .verify_tieguandao_order import verify as verify_chapter_order
    else:
        from verify_tieguandao_order import verify as verify_chapter_order
    print(f"PASS: {len(verify_chapter_order())} Tieguandao headings.")
    if __package__:
        from .verify_distance_readings import verify as verify_distances
    else:
        from verify_distance_readings import verify as verify_distances
    print(f"PASS: {len(verify_distances())} distance readings and SVG.")
    # Recheck the companion CSV, its links to method 3 and the rendered concordance.
    if __package__:
        from .verify_seasonal_color_terms import verify as verify_terms_by_season
    else:
        from verify_seasonal_color_terms import verify as verify_terms_by_season
    print(f"PASS: {len(verify_terms_by_season())} season/color pairs and 120 mappings.")
    if __package__:
        from .verify_zhaodan_voice_links import verify as verify_voice_links
    else:
        from verify_zhaodan_voice_links import verify as verify_voice_links
    print(f"PASS: {len(verify_voice_links())} Zhaodan passages linked to 50 Gongdu clauses.")
    if __package__:
        from .verify_gongdu_seasonal_clauses import verify as verify_seasons
    else:
        from verify_gongdu_seasonal_clauses import verify as verify_seasons
    print(f"PASS: {len(verify_seasons())} seasonal clauses, four exceptions and SVG.")
    if __package__:
        from .verify_gongdu_voice_forms import verify as verify_voice
    else:
        from verify_gongdu_voice_forms import verify as verify_voice
    print(f"PASS: {len(verify_voice())} voice/form closings, rival readings and SVG.")
    if __package__:
        from .verify_gongdu_factor_pairs import verify as verify_pairs
    else:
        from verify_gongdu_factor_pairs import verify as verify_pairs
    verify_pairs()
    if __package__:
        from .verify_historical_terms import verify as verify_terms
    else:
        from verify_historical_terms import verify as verify_terms
    terms = verify_terms()
    print(f'PASS: {len(terms)} historical term contexts and source references.')
    if __package__:
        from .verify_gongdu_liuzhuang import verify as verify_liuzhuang
    else:
        from verify_gongdu_liuzhuang import verify as verify_liuzhuang
    print(f"PASS: {len(verify_liuzhuang())} Liuzhuang textual groups and page spans.")
    print("PASS: historical measurement records, relation clauses and bounded era label checks.")

def check_supplement():
    """Text order and competing readings only. No age, person or outcome inputs."""
    rows = read("GONGDU-SUPPLEMENT-SIX-CLAUSE-SEQUENCES-R1.csv")
    assert [r["条"] for r in rows] == list(map(str, range(1, 13)))
    assert [r["S001_PDF页"] for r in rows] == [
        "315", "315", "315", "315–316", "316", "316", "316", "316–317", "317", "317", "317", "317–318"]
    assert [r["栏义"] for r in rows] == ["条件"] * 6 + ["次序"] * 6
    assert [r["序字"] for r in rows] == [""] * 6 + ["一二三"] * 3 + ["一三三"] + ["一二三"] * 2
    assert [r["时向_只记应证及疑字处"] for r in rows] == (
        ["前"] * 3 + ["后"] * 3 + ["前", "后", "前或后", "前|后", "后", "前"])
    seq = [r["主类简记_依文序"] for r in rows]
    assert seq == ["证傍正", "正证傍", "傍正证", "疑正傍", "傍证正", "正傍证",
                   "正傍证", "傍正证", "证傍正", "傍证证", "正证傍", "证傍正"]
    def balanced(block):
        return all(set(t) == set("正傍证") for t in [*block, *zip(*block)])
    assert balanced(seq[:3])
    assert [x for x in "正傍证" if balanced([x + seq[3][1:], *seq[4:6]])] == ["证"]
    assert not balanced(seq[6:9]) and not balanced(seq[9:12])
    assert [len(set(t)) for t in zip(*seq[6:9])] == [3, 2, 2]
    assert [len(set(t)) for t in zip(*seq[9:12])] == [3, 2, 3]


if __name__ == "__main__":
    main()
