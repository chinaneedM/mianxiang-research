"""Check recorded numbers and alternate readings only. No personal inputs."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORDER = "水火金木土"


def rows(name):
    with (ROOT / ("GONGDU-" + name + "-R1.csv")).open(encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    assert all(None not in r and None not in r.values() for r in data)
    return data


def age_checks():
    db = rows("AGE-BASES-AND-ENDPOINTS")
    names = [f"{s}{i}" for s, count in [("M", 11), ("F", 12)] for i in range(1, count + 1)]
    assert [r["条"] for r in db] == names
    base = {}
    matches = Counter()
    for j, row in enumerate(db, 1):
        ident = row["条"]
        assert int(row["卷十三序"]) == j
        n = base[ident] = int(row["七基数"])
        assert n == int(row["十三基数"])
        shift = 3 if ident[0] == "M" else 2
        for col, sign in [("提前", -1), ("提后", 1)]:
            x, y = row["七"+col], int(row["十三"+col])
            assert y == n + sign * shift
            if int(ident[1:]) <= 7:
                assert int(x) == n + sign * 2
                matches[ident[0], int(x) == y] += 1
            else:
                assert not x
    assert matches == {("M", False): 14, ("F", True): 14}
    for s, first, gaps in [("M", 9, [9]*3+[6, 7]+[9]*5), ("F", 8, [8]*4+[6, 6]+[8]*5)]:
        seq = [n for k, n in base.items() if k.startswith(s)]
        assert seq[0] == first and [b-a for a, b in zip(seq, seq[1:])] == gaps
    assert db[3]["十三提后"] == db[4]["十三提前"] == "39"
    return base


def singles(base):
    a = rows("V7-SINGLE-FORM-NUMBERS")
    assert [r["条"] for r in a] == [k for k in base if int(k[1:]) <= 7]
    checks = [("一后", 1, 2), ("二前重", 2, -2), ("二后", 2, 2), ("三前", 3, -2),
              ("三后", 3, 2), ("四前", 4, -2), ("五后", 5, 2)]
    count = 0
    for r in a:
        k = r["条"]
        assert r["一至五原形序"] == ("木火金木土" if k == "M6" else ORDER)
        items = [int(r["加" + digit]) for digit in "一二三四五"]
        assert items == list(range(base[k]+1, base[k]+6))
        if k[0] == "F":
            assert r["分述"] == ("只言薄厚" if k == "F5" else "按形分述")
        else:
            assert r["分述"] == ("二只后" if k in ("M1", "M2") else "二分薄厚")
        for col, i, delta in checks:
            if k[0] == "F" or (col == "二前重" and k in ("M1", "M2")):
                assert not r[col]
                continue
            assert int(r[col]) == items[i-1] + delta
            count += 1
    assert count == 47


def solve(cycle, totals):
    # Alternating sum of five adjacent sums equals twice the first variable.
    s = [totals[frozenset((a, b))] for a, b in zip(cycle, cycle[1:]+cycle[:1])]
    first = Fraction(sum(s[::2])-sum(s[1::2]), 2)
    vals = [first]
    for total in s[:-1]:
        vals.append(total-vals[-1])
    assert vals[-1] + first == s[-1]
    numbers = dict(zip(cycle, vals))
    return tuple(numbers[k] for k in ORDER)


def pairs():
    data = rows("V7-PAIRED-FORM-NUMBERS")
    pattern = [("M"+str(i), 4) for i in range(1, 7)] + [("F1", 2), ("F2", 4), ("F3", 4), ("F4", 4)]
    assert [(r["条"], int(r["条内次序"])) for r in data] == [
        (ident, i) for ident, cnt in pattern for i in range(1, cnt+1)]
    totals = defaultdict(dict)
    count = Counter()
    cases = []
    for r in data:
        p, kind, word = r["字面"], r["所隶"], r["数词"].replace("两", "二")
        assert kind == ("生" if int(r["条内次序"]) <= 2 else "克")
        amount = int(r["加数两倍"])
        assert word[1:] in ("岁", "岁半") and amount == 2*"〇一二三四五六七八".index(word[0]) + word.endswith("半")
        if p == "士金":
            assert (r["条"], r["条内次序"], kind, amount) == ("M1", "2", "生", 16)
            continue
        key = frozenset(p)
        total = Fraction(amount, 2 if kind == "生" else 1)
        assert totals[kind].setdefault(key, total) == total
        count[key] += 1
        cases.append((p, total))
    assert len(cases) == 37 and set(count) == set(map(frozenset, combinations(ORDER, 2)))
    assert len(totals["生"]) == len(totals["克"]) == 5
    v = solve("水木火土金", totals["生"])
    assert v == solve("水火金木土", totals["克"]) == (1, 2, 3, 4, 5)
    assert totals["生"][frozenset("土金")] == 8
    earlier = rows("MIXED-FORM-NUMERICAL-CHECKS")
    assert len(earlier) == 8
    for r in earlier:
        key = frozenset(r["两形"])
        kind = {"加": "生", "和半": "克"}[r["试算"]]
        doubled = totals[kind][key] * (2 if kind == "生" else 1)
        lo, hi = int(r["下端两倍"]), int(r["上端两倍"])
        assert (lo == hi == doubled) if r["端点"] == "等值" else (lo < doubled < hi)
    assert set(count) - {frozenset(r["两形"]) for r in earlier} == set(map(frozenset, ("金土", "水土")))
    print("Pair counts, doubtful character excluded:", {"".join(k):count[frozenset(k)] for k in combinations(ORDER, 2)})
    for values, bad_n, types in [(v, 0, 0), ((1, 2, 2, 4, 5), 14, 4), ((2, 1, 2, 3, 6), 17, 4)]:
        d = dict(zip(ORDER, values))
        bad = [p for p, t in cases if sum(d[c] for c in p) != t]
        print(tuple(map(int, values)), "mismatches", len(bad), "cases,", len(set(map(frozenset, bad))), "types")
        assert (len(bad), len(set(map(frozenset, bad)))) == (bad_n, types)


if __name__ == "__main__":
    singles(age_checks())
    pairs()
    print("Checked 23 bases, 28 + 46 primary endpoints, 70 additions, 47 secondary endpoints and 38 paired rows.")
