"""Check the two textual transcriptions. No page images are inferred from character data."""
import argparse
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    with (HERE / f"GONGDU-{name}-R1.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(rows):
    base = load("V10-SIX-FU-SEASON")
    assert len(rows) == len(base) == 27
    for a, b in zip(rows, base):
        key = b["entry"]
        assert a["entry"] == key and a["pdf_line"] == b["first_line"]
        assert int(a["pdf_stop_count"]) > 0
        assert a["other_number"] == key[1:]
        assert a["other_mark"] == {"D3": "、", "D6": "、", "L3": "·"}.get(key, ".")
    assert [sum(int(r["pdf_stop_count"]) for r in rows if r["entry"][0] == group)
            for group in "DLT"] == [400, 471, 107]
    nums = [int(r["other_line"]) for r in rows]
    assert nums == sorted(set(nums)) and nums[0] == 2105 and nums[-1] == 2374


def check_stream(rows, layer):
    # Each line consists of one extraction line number, a tab, and the original body.
    source = {}
    for line in sys.stdin:
        ident, value = line.rstrip("\r\n").split("\t", 1)
        n = int(ident)
        assert n not in source
        source[n] = value
    if layer == "194":
        valid = set(range(5726, 5960)) - {5822, 5932}
        assert valid <= source.keys() <= set(range(5726, 5960))
        for row, base in zip(rows, load("V10-SIX-FU-SEASON")):
            body = "".join(source[n] for n in range(int(base["first_line"]), int(base["last_line"]) + 1))
            assert re.fullmatch(r"[一二三四五六七八九十]+．[\u3400-\u9fff。\s]+", body), row["entry"]
            assert body.count("。") == int(row["pdf_stop_count"]), row["entry"]
    else:
        assert set(source) == set(range(2105, 2382))
        hits = [(str(n), m[1], m[2]) for n in sorted(source)
                for m in re.finditer(r"(\d+)([.、·])", source[n])]
        assert hits == [(r["other_line"], r["other_number"], r["other_mark"]) for r in rows]
        assert not any(re.search(r"[?？○◎●※△☆]", text) for text in source.values())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--stdin", choices=["194", "824"], help="UTF-8 extraction lines as number TAB text")
    args = cli.parse_args()
    table = load("V10-ENTRY-MARKS")
    check(table)
    if args.stdin:
        check_stream(table, args.stdin)
    print("PASS: 27 entry headings. Private extraction checked:", args.stdin or "none")
