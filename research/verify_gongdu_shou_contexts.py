"""Check named textual contrasts. Only spacing and punctuation are ignored."""
import csv
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent


def verify(rows):
    assert [r["id"] for r in rows] == list("ABCDEFGHIJKL")
    assert [r["page"] for r in rows] == "183 185 256 257 257 259 262 289 289 292 292 292".split()
    pairs = {r["id"]: (r["phrase194"], r["phrase824"]) for r in rows}
    assert {k for k, (a, b) in pairs.items() if a != b} == {"B","C","H"}
    for k, middle in (("B", "傍受"), ("C", "应受")):
        assert pairs[k] == ("正受"+middle+"连带受", "正受连带受")
    assert pairs["H"][0].replace("傍", "倍") == pairs["H"][1]
    assert pairs["I"][0] == "附带之傍受运"
    assert pairs["F"][0].endswith("两种") and pairs["J"][0].endswith("两种")
    assert pairs["K"][0].endswith("傍受")
    assert pairs["L"][0].index("傍厄") < pairs["L"][0].index("应受")


def collate(rows, stream):
    source = {}
    for line in stream:
        key, number, text = line.rstrip("\r\n").split("\t", 2)
        index = key, int(number)
        assert index not in source
        source[index] = text
    used = set()
    for r in rows:
        for key in ("194", "824"):
            ids = [(key,n) for n in range(int(r["first"+key]), int(r["last"+key])+1)]
            used.update(ids)
            passage = "".join(source[i] for i in ids)
            normalized = "".join(c for c in passage if not c.isspace() and
                                 not unicodedata.category(c).startswith("P"))
            assert normalized.count(r["phrase"+key]) == 1, (key, r["id"])
    assert set(source) == used


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    with (HERE / "GONGDU-SHOU-CONTEXTS-R1.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    verify(rows)
    if sys.argv[1:] == ["--stdin"]:
        collate(rows, sys.stdin)
    elif sys.argv[1:]:
        raise SystemExit("expected --stdin or no arguments")
    print("PASS: 12 pairs. Input checked:", bool(sys.argv[1:]))
