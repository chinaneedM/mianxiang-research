"""Spot collation of two digital texts, with optional transient source lines."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def table(stem):
    with (HERE / f"GONGDU-V10-{stem}-R1.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def verify(rows):
    keys = [r["key"] for r in rows]
    assert len(set(keys)) == len(keys)
    pairs = {r["key"]: (r["literal"], r["parallel"]) for r in rows}
    lips = [r for r in table("LIP-RELATIONS") if r["原文关系或图读"] == "即"]
    assert [(r["定位"], r["物页"], r["名称或所指"]) for r in lips] == [
        ("L9", "249", "上唇"), ("L10", "250", "下唇")]
    assert keys[:14] == ["L9"+k for k in "abcdef"] + ["L10"+k for k in "abcdefgh"]
    assert pairs["L9b"] == ("命根", "命根") and pairs["L10b"] == ("命恨", "命根")
    assert pairs["L9e"] == ("看火相火", "君火相火")
    assert pairs["L9f"] == ("唇焦皮破", "唇焦不皮破")
    assert pairs["L9c"] == pairs["L10c"] == ("凡男女", "凡男女")
    assert [k for k in keys[:14] if all(v.startswith("两唇") for v in pairs[k])] == ["L10d", "L10f"]
    assert [k for k in keys[:14] if "捞" in pairs[k][0] and "劳" in pairs[k][1]] == ["L9d", "L10e"]
    assert [r["page"] for r in rows[:14]] == ["249"]*5 + ["250"]*9
    assert keys[14:32] == [part+k for part in ("L11", "L12") for k in "abcdefghi"]
    for k in ("L11b", "L11d"):
        assert pairs[k][0].replace("痣", "痔") == pairs[k][1]
    assert pairs["L11e"] == ("鸡冠牛奶",)*2
    assert pairs["L11g"] == ("久滞而不敬", "久滞而不散")
    assert pairs["L12b"] == ("谷道阑门", "谷道闸门")
    assert [pairs["L12"+k][0] for k in "cdefghi"] == [
        "红赤之燥色", "黯滞黑惨", "牛马六畜", "奴仆下人拐骗私逃", "因之感受气郁", "半身不遂", "青红黑黯之杂花"]
    assert all(left == right for left, right in (pairs["L12"+k] for k in "cdefgi"))
    # L5910 spans two PDF pages. Line counts include headings, from 1 on each page.
    for r in rows[:32]:
        n = int(r["web_line"])
        assert int(r["page"]) == (249 if n < 5910 or r["key"] == "L9e" else 250)
        assert int(r["s001_row"]) == n - (5884 if r["page"] == "249" else 5909)


def collate(rows, stream):
    source = {}
    for line in stream:
        layer, n, body = line.rstrip("\n").split("\t", 2)
        assert (layer, n) not in source
        source[layer, n] = body
    needed = {("194", r["web_line"]) for r in rows} | {("824", r["parallel_line"]) for r in rows}
    assert set(source) == needed
    for r in rows:
        assert r["literal"] and r["literal"] in source["194", r["web_line"]], r["key"]
        assert r["parallel"] and r["parallel"] in source["824", r["parallel_line"]], r["key"]


if __name__ == "__main__":
    rows = table("DETAIL-READINGS")
    verify(rows)
    if sys.argv[1:] == ["--stdin"]:
        collate(rows, sys.stdin)
    elif sys.argv[1:]:
        raise SystemExit("expected --stdin or no arguments")
    print("PASS", len(rows), "paired loci. Source lines checked:", bool(sys.argv[1:]))
