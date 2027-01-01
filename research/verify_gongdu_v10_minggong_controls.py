"""Check words across 27 entries. No personal inference. Optional text via number TAB text."""
import csv
from collections import Counter
from itertools import permutations
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / f"GONGDU-V10-{name}-R1.csv").open(encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


spans = read("SIX-FU-SEASON")
rows = read("MINGGONG-CONTROLS")
owner = {n: s["entry"] for s in spans
         for n in range(int(s["first_line"]), int(s["last_line"]) + 1)}
assert len(spans) == 27 and len(owner) == 232
assert all(owner[int(r["line"])] == r["entry"] and r["context"] for r in rows)
assert Counter(r["word"] for r in rows) == {
    "小儿": 1, "成年": 1, "年壮": 1, "岁": 5, "末病": 2, "遗留": 2, "遗传": 1,
    "命宫": 4, "青筋": 6, "青浮滑腻": 6, "青腻浮滑": 1, "青滑浮腻": 1}
assert [r["entry"] for r in rows if r["word"] == "岁"] == ["D6", "D6", "D11", "D11", "L2"]
assert [r["entry"] for r in rows if r["word"] == "青筋"] == ["D11", "L5", "L5", "L6", "L6", "T2"]
assert all(r["entry"] == "D11" for r in rows if r["word"] == "命宫")
assert "末病" in next(r["上下文"] for r in read("OUTCOME-TERMS") if r["entry"] == "D10")

if sys.argv[1:] == ["--stdin"]:
    lines = {}
    for line in sys.stdin:
        k, v = line.rstrip("\n").split("\t", 1)
        assert int(k) not in lines
        lines[int(k)] = "".join(v.split())
    assert owner.keys() <= lines.keys() <= set(range(5726, 5960))
    terms = "小儿 成年 年壮 岁 末病 未病 遗留 遗传 命宫 命官 青筋".split()
    terms.extend("".join(t) for t in permutations("青浮滑腻"))
    pattern = re.compile("(?=(" + "|".join(terms) + "))")
    got = []
    for s in spans:
        numbers = range(int(s["first_line"]), int(s["last_line"]) + 1)
        locations = [n for n in numbers for _ in lines[n]]
        for m in pattern.finditer("".join(lines[n] for n in numbers)):
            got.append((s["entry"], locations[m.start()], m[1]))
    assert got == [(r["entry"], int(r["line"]), r["word"]) for r in rows], "text order or reading"
elif sys.argv[1:]:
    raise SystemExit("expected --stdin or no arguments")
print("PASS 27 entries, 31 occurrences including 8 four-character sequences. Text checked:", bool(sys.argv[1:]))
