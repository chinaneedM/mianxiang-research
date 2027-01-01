"""Check historical spellings. Optional stdin: one complete section per line, S-194 then S-824."""
import csv
import re
import sys
from pathlib import Path

path = Path(__file__).with_name("GONGDU-V11-ZHU-R1.csv")
with path.open(encoding="utf8") as f:
    rows = list(csv.DictReader(f))
items = ["神脱", "神退", "神定", "神变", "贯瞳"]
assert [(r["item"], int(r["occurrence"])) for r in rows] == [
    (k, i+1) for k, n in zip(items, [2, 5, 1, 5, 4]) for i in range(n)]
assert [(r["baseline"],r["change"]) for r in rows if r["baseline"] or r["change"]] == [
    ("黑润","地灰之惨淡"), ("黄明","模糊之呆滞"), ("清丽","黯滞之无光"),
    ("慈和","锐露之带煞"), ("平收","圆露而凸起")]
assert sum(r["S001_S194"] != r["S824"] for r in rows) == 12
for col, pattern, line in [("S001_S194","乌"*8+"鸟乌鸟乌鸟"+"乌鸟乌乌","S194_line"),
                           ("S824","鸟"*13+"乌鸟鸟鸟","S824_line")]:
    assert "".join(r[col] for r in rows) == pattern
    nums = [int(r[line].split("-")[0]) for r in rows]
    assert nums == sorted(nums)

def check(s, col, enter, final):
    s = re.sub(r"\W", "", s)
    assert s.count("鸟之将死") == 1
    cuts = [s.index(k+"者") for k in items]+[len(s)]
    assert cuts == sorted(cuts)
    for k, start, end in zip(items, cuts, cuts[1:]):
        section = s[start:end]
        hits = list(re.finditer("[鸟乌]珠", section))
        wanted = [r for r in rows if r["item"] == k]
        assert len(hits) == len(wanted), k
        for hit, r in zip(hits, wanted):
            assert hit[0] == r[col]+"珠"
            assert r["anchor"] in section[max(0,hit.start()-3):hit.end()+4]
            if k == "神变":
                assert section[hit.start()-5:].startswith(
                    "平日"+r["baseline"]+"之"+hit[0]+"忽变为"+r["change"])
    assert re.findall("[贯侵][入人]",section) == ["贯"+enter]+["侵"+enter]*3
    assert "或侵"+enter+wanted[-1][col]+"珠"+final+"穿瞳人" in section
    assert re.findall("由(.)而(.)",section) == list(map(tuple,["上下","下上","左右","右左"]))
    assert "皆为直贯瞳人" in section and "皆为横贯瞳人" in section

if sys.argv[1:] == ["--stdin"]:
    a, b = sys.stdin.read().splitlines()
    check(a, "S001_S194", "入", "末")
    check(b, "S824", "人", "未")
else:
    assert not sys.argv[1:]
print("PASS: 17 positions, 12 differences, 5 baseline/change pairs",sys.argv[1:])
