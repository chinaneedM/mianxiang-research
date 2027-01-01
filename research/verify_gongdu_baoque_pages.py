"""Check text alignment only. No individual scores or estimated effects."""
import csv
import itertools
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def table(stem):
    with (HERE / f"GONGDU-{stem}-R1.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def verify(rows):
    old = table("BAOQUE-TERM-WITNESSES")
    assert len(rows) == 8 and len(old) == 4
    for r, ref in zip(rows, old):
        assert (r["key"], r["page"], r["literal"]) == (ref["编号"], ref["物理页"], ref["词形"])
        assert r["literal"] == r["parallel"]
        assert ref["证据层"] == "公开PDF文字层"
    assert [r["key"] for r in rows[4:]] == ["R", "C", "F3", "F5"]
    assert [(r["literal"], r["parallel"]) for r in rows[4:]] == [
        ("两倍童之", "而倍重之"), ("两倍重之", "而借重之"),
        ("红中代黑", "红中代黑"), ("夙恕", "夙怨")]


def orders(groups):
    return {"".join("".join(part) for part in order)
            for order in itertools.product(*(itertools.permutations(g) for g in groups))}


def compare():
    options = orders(["金土", "水", "木火"])
    assert len(options) == 4
    unresolved = [(a, b) for a, b in itertools.combinations("金土水木火", 2)
                  if len({s.index(a) < s.index(b) for s in options}) == 2]
    assert unresolved == [("金", "土"), ("木", "火")]
    # Conditional exercise: choose a direction for both local sequences on p.314.
    assert {s for s in options if s.index("金") < s.index("土") and
            s.index("木") < s.index("火")} == {"金土水木火"}


if __name__ == "__main__":
    rows = table("BAOQUE-PAGE-COLLATION")
    verify(rows)
    compare()
    if sys.argv[1:] == ["--stdin"]:
        source = {}
        for line in sys.stdin:
            layer, n, body = line.rstrip("\n").split("\t", 2)
            assert (layer, n) not in source
            source[layer, n] = body
        assert len(source) == 16
        for r in rows:
            assert r["literal"] in source["194", r["web_line"]]
            assert r["parallel"] in source["824", r["parallel_line"]]
    elif sys.argv[1:]:
        raise SystemExit("expected --stdin or no arguments")
    print("PASS 8 loci, 4 archived records, 4 possible group refinements. Text checked:", bool(sys.argv[1:]))
