"""Compare the printed claims with two historical diagrams and narrow test readings."""
from collections import Counter
import csv
from itertools import permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LINES = dict(zip("乾兑离震巽坎艮坤", ("111", "110", "101", "100", "011", "010", "001", "000")))


def read(suffix):
    with (ROOT / f"GONGDU-{suffix}-R1.csv").open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def diagrams():
    ring = read("EIGHT-DIRECTIONS-AND-OVERLAY")
    assert [r["方"] for r in ring] == "北 东北 东 东南 南 西南 西 西北".split()
    assert "".join(r["先天"] for r in ring) == "坤震离兑乾巽坎艮"
    assert "".join(r["后天"] for r in ring) == "坎艮震巽离坤兑乾"
    nums = [int(r["洛书"]) for r in ring]
    assert nums == [1, 8, 3, 4, 9, 2, 7, 6]
    assert all(x+y == 10 for x, y in zip(nums[:4], nums[4:]))
    for i, r in enumerate(ring):
        a, b = r["先爻自下"], r["后爻自下"]
        assert a == LINES[r["先天"]] and b == LINES[r["后天"]]
        changes = "".join(s for s, x, y in zip("初中上", a, b) if x != y)
        assert changes == r["异画"] and len(changes) == 1 + i % 2
        assert bool(r["卷七临位序"]) == bool(r["所称化数"]) == bool(r["随文名"])
    table = {layer: {r[layer+"天"]: n for r, n in zip(ring, nums)} for layer in "先后"}
    assert [table["先"][t] for t in "乾震坎艮坤巽离兑"] == [9, 8, 7, 6, 1, 2, 3, 4]
    clauses = read("NUMBERED-TRIGRAM-CLAUSES")
    assert Counter(c["关系"] for c in clauses) == {"明说": 8, "承本条": 2, "重述": 2, "移幅": 2}
    for c in clauses:
        t = c["字面"].replace("干", "乾")
        layer = c["图层"]
        if layer == "未明":
            assert c["关系"] == "移幅"
            layer = "后"  # Compatible with this diagram, not an attribution in the text.
        assert table[layer][t] == int(c["数"])
    selected = sorted((r for r in ring if r["卷七临位序"]), key=lambda r: int(r["卷七临位序"]))
    assert [r["卷七临位序"] for r in selected] == list("1234")
    assert [r["先天"]+r["后天"] for r in selected] == ["震艮", "巽坤", "乾离", "离震"]
    return nums, selected


def check_models(nums, rows):
    actual = [int(r["洛书"]) for r in rows]
    wanted = [int(r["所称化数"]) for r in rows]
    assert actual == [8, 2, 9, 3] and wanted == [9, 7, 8, 6]
    scores = []
    for sign, offset in product((1, -1), range(8)):
        projected = [nums[(sign*nums.index(n) + offset) % 8] for n in actual]
        scores.append(sum(x == y for x, y in zip(projected, wanted)))
    assert scores[0] == 0 and Counter(scores) == {0: 10, 1: 4, 2: 2}
    # Diagnostic only. All possible assignments are tested, including nontraditional ones.
    pairs = ("00", "01", "10", "11")
    successes = []
    for i, j in product(range(3), repeat=2):
        sig = [r["先爻自下"][i]+r["后爻自下"][j] for r in rows]
        if i == j:
            assert len(set(sig)) < 4
        for values in permutations((6, 7, 8, 9)):
            rule = dict(zip(pairs, values))
            if [rule[k] for k in sig] == wanted:
                successes.append((i+1, j+1, values))
    assert successes == [(2, 1, (9, 6, 7, 8)), (2, 3, (6, 9, 7, 8))]
    other = {}
    for r in read("EIGHT-DIRECTIONS-AND-OVERLAY"):
        if not r["卷七临位序"]:
            other[r["方"]] = tuple(vals[int(r["先爻自下"][i-1] + r["后爻自下"][j-1], 2)]
                                  for i, j, vals in successes)
    assert other == {"北": (9, 6), "东南": (7, 8), "西": (8, 7), "西北": (6, 9)}
    print("Rigid alignment scores:", sorted(Counter(scores).items()))
    print("Fits among 216 post-hoc models:", successes)


if __name__ == "__main__":
    check_models(*diagrams())
