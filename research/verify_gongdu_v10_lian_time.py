"""Literal matches in the twelve 流连 articles, independent of the editorial context notes."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE / f"GONGDU-V10-{name}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


spans = [s for s in table("SIX-FU-SEASON") if s["entry"].startswith("L")]
rows = table("LIAN-TIME")
terms = ("一时 不易 复原 除尽 立死 痊 时发 终身 年者 临时 病根 除根 定根 久病 暂病 痼疾 "
         "渐 迁延 久滞 久远 常度病 时痊时发 临时发 流连 一岁 一主").split()
expected = [6, 3, 2, 1, 1, 8, 3, 1, 1, 1, 2, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 2, 1, 1, 1, 3]
assert len(rows) == len(spans) == 12
assert [sum(int(r[k]) for r in rows) for k in terms] == expected
assert [r["entry"] for r in rows if int(r["流连"])] == ["L8"]
assert [r["entry"] for r in rows if int(r["时痊时发"])] == ["L1", "L9"]
assert [r["entry"] for r in rows if int(r["临时发"])] == ["L11"]
assert [r["entry"] for r in rows if not any(int(r[t]) for t in terms)] == ["L4", "L5"]
lines = {}
if sys.argv[1:] == ["--stdin"]:
    for line in sys.stdin:
        n, v = line.rstrip("\n").split("\t", 1)
        assert int(n) not in lines
        lines[int(n)] = "".join(v.split())
    assert set(lines) == set(range(5823, 5932))
elif sys.argv[1:]:
    raise SystemExit("use --stdin with L5823–5931")
for s, r in zip(spans, rows):
    assert all(s[k] == r[k] for k in ("entry", "article", "page"))
    assert r["语境"] and all(int(r[t]) >= 0 for t in terms)
    assert int(r["时发"]) == int(r["时痊时发"]) + int(r["临时发"])
    if lines:
        body = "".join(lines[n] for n in range(int(s["first_line"]), int(s["last_line"]) + 1))
        for t in terms:
            assert body.count(t) == int(r[t]), (r["entry"], t)
print("PASS 12 articles, 26 probes, 3 short vs 2 recurrence matches. Text checked:", bool(lines))
