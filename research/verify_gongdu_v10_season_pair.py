"""Test whether two directed relations suffice to reconstruct two textual clauses."""
from verify_gongdu_v10_mouth import compare, read, SEASONS


def check(items):
    ref = read("GONGDU-V10-MOUTH-CORNER-READINGS")
    old = {(r["原词"], season): r["原文限定"] for r in ref if r["检验组"] != "明"
           for season in r["时令"]}
    mapped = {}
    cases = {}
    for r in items:
        key = r["条号"], r["底文字词"], r["季名"]
        assert key not in cases
        cases[key] = r
        entry, word, season = key
        color = {"青": "木", "黑": "水", "黄": "土"}[word[0]]
        loc = {"D8": "土", "C22": "水", "D9": "水"}[entry]
        assert (color, loc) == (r["颜色行"], r["部位行"])
        assert (r["色对部"], r["色对令"]) == (compare(color, loc), compare(color, SEASONS[season]))
        assert r["物理页"] == ("237" if entry == "C22" else "245")
        if entry != "D8":
            assert entry == ("C22" if word == "黄气浮枯" else "D9")
            mapped[word, season] = r["原文措辞"]
            assert season in r["时令"]
        else:
            assert r["时令"] == {"春": "奉之木令", "冬": "冬之水令"}[season]
    assert len(cases) == 16 and mapped == old
    core = {k for k, r in cases.items() if r["是否核心"] == "是"}
    assert core == {("D8", "青气堵滞", "冬"), ("C22", "黄气浮枯", "夏")}
    assert {(cases[k]["色对部"], cases[k]["色对令"]) for k in core} == {("克", "受生")}
    assert {(k[0], cases[k]["原文措辞"]) for k in core} == {("D8", "则死"), ("C22", "虽病不危")}
    assert cases["C22", "黄气浮枯", "夏"]["时令"] == "春夏秋三时"
    assert cases["D9", "黄黯不润", "夏"]["时令"] == "春夏秋二时"
    assert cases["D9", "黄黯不润", "夏"]["色对令"] == "受生"
    # Neither the disputed season characters nor the count in D9 enters the core.
    assert all("奉" not in cases[k]["时令"] and "二时" not in cases[k]["时令"] for k in core)


if __name__ == "__main__":
    check(read("GONGDU-V10-SEASON-PAIR"))
    print("PASS 16 expanded readings, 12 cross-checked and 2 independent of disputed counts.")
