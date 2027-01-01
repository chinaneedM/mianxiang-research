"""Audit four exact strings in the 27 clauses. No normalization of character order."""
import csv
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
TERMS = ("黑黯枯滞", "黑惨枯滞", "黑黯惨滞", "黑惨黯滞")
EXPECTED = (["D1", "D1", "D3"], ["D3", "L7"], ["D2", "D2", "T1"], ["D4", "L2"])


def rows(name):
    with (ROOT / f"GONGDU-V10-{name}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(hits, spans, lines=None):
    assert len(spans) == 27 and len(hits) == 10
    assert [r["entry"] for r in hits if r["ordinal"] == "1"] == [
        "D1", "D2", "D3", "D4", "L2", "L7", "T1"]
    assert len({r["entry"] for r in hits}) == 7
    for term, entries in zip(TERMS, EXPECTED):
        assert [r["entry"] for r in hits if r["phrase"] == term] == entries
    assert [r["phrase"] for r in hits if r["entry"] == "D3"] == list(TERMS[:2])
    for s in spans:
        part = [r for r in hits if r["entry"] == s["entry"]]
        previous = 0
        for n, r in enumerate(part, 1):
            assert (r["article"], r["entry_pages"]) == (s["article"], s["page"])
            assert int(r["ordinal"]) == n and int(r["offset1"]) > previous
            previous = int(r["offset1"])
            assert r["context"].strip()
        if lines is not None:
            body = "".join(lines[i] for i in range(int(s["first_line"]), int(s["last_line"]) + 1))
            actual = [(m.start() + 1, m.group()) for m in re.finditer("|".join(TERMS), body)]
            assert actual == [(int(r["offset1"]), r["phrase"]) for r in part], s["entry"]


if __name__ == "__main__":
    lines = None
    if sys.argv[1:] == ["--stdin"]:
        lines = {}
        for line in sys.stdin:
            key, value = line.rstrip("\r\n").split("\t", 1)
            assert int(key) not in lines
            lines[int(key)] = value
    elif sys.argv[1:]:
        raise SystemExit("usage: verify_gongdu_v10_black_phrases.py [--stdin]")
    check(rows("BLACK-PHRASES"), rows("SIX-FU-SEASON"), lines)
    print("PASS 4 phrases / 10 matches / 7 clauses. Source checked:", lines is not None)
