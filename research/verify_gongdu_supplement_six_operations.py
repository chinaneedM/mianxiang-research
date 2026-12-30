"""Cross-check the appendix's printed terms against the operations it describes."""
from collections import Counter
from csv import DictReader
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / ("GONGDU-" + name + "-R1.csv")).open(encoding="utf8", newline="") as f:
        return list(DictReader(f))


def main():
    old = rows("SUPPLEMENT-SIX-CLAUSE-SEQUENCES")
    new = rows("SUPPLEMENT-SIX-OPERATIONS")
    assert len(old) == len(new) == 12
    term_counts, actions, choices = Counter(), Counter(), Counter()
    short = {"正": "正", "正受": "正", "堕谊": "疑", "证": "证", "傍": "傍"}
    for i, (r, s) in enumerate(zip(new, old), 1):
        assert int(r["条"]) == int(s["条"]) == i
        assert r["公开本页"] == s["S001_PDF页"]
        assert r["栏据"] == ("条件" if i <= 6 else "厄次")
        assert r["所举序"] == s["序字"] == ("" if i <= 6 else ("一三三" if i == 10 else "一二三"))
        names, m, f = (r[col].split("|") for col in ("名目", "男九", "女八"))
        assert len(names) == len(m) == len(f) == 3
        assert "".join(short[x] for x in names) == s["主类简记_依文序"]
        dirs = []
        for name, a, b in zip(names, m, f):
            term_counts[name] += 1
            if a in ("本", "加形"):
                assert a == b
                assert name in (("正", "正受") if a == "本" else ("傍",))
                actions[a] += 1
            else:
                assert name in ("堕谊", "证")
                if "或" in a:
                    assert (i, a, b) == (9, "前3或后3", "后2或前2")
                else:
                    assert (a, b) in (("前3", "前2"), ("后3", "后2"))
                direction = a.replace("3", "")
                dirs.append(direction)
                actions[direction] += 1
                choices.update(direction.split("或"))
        assert "|".join(dirs) == s["时向_只记应证及疑字处"]
    assert term_counts == {"正受": 10, "正": 1, "傍": 12, "证": 12, "堕谊": 1}
    assert actions == {"本": 11, "加形": 12, "前": 6, "后": 6, "前或后": 1}
    assert choices == {"前": 7, "后": 7}
    # Only compare the two expressly named reference numbers. No later extrapolation.
    bases = {r["条"]: r for r in rows("AGE-BASES-AND-ENDPOINTS")}
    singles = {r["条"]: r for r in rows("V7-SINGLE-FORM-NUMBERS")}
    for key, base, d, overlap in (("M1", 9, 3, "加三"), ("F1", 8, 2, "加二")):
        r = bases[key]
        assert int(r["十三基数"]) == base
        shifted = {base-d, base+d}
        assert shifted == {int(r["十三提前"]), int(r["十三提后"])}
        assert (shifted == {int(r["七提前"]), int(r["七提后"])}) == (key == "F1")
        added = {base+i for i in range(1, 6)}
        assert added & shifted == {int(singles[key][overlap])} == {base+d}
        assert len(added | shifted | {base}) == 7
    print("Checked 12 sections, 36 places, 13 shifted places, 14 directional options and 2 collisions.")


if __name__ == "__main__":
    main()
