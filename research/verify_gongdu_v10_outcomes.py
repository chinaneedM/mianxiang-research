"""Audit lexical counts separately from the editorial classification of clause subjects."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TERMS = ["死", "亡", "危", "不治", "致命", "绝"]


def read(key):
    with (HERE / f"GONGDU-V10-{key}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(rows, spans, texts=None):
    assert len(rows) == len(spans) == 27
    for r, s in zip(rows, spans):
        assert all(r[k] == s[k] for k in ("entry", "article", "page"))
        assert r["绝"] == s["jue_count"]
        assert all(int(r[t]) >= 0 for t in TERMS)
        if texts is not None:
            body = "".join(texts[n] for n in range(int(s["first_line"]), int(s["last_line"]) + 1))
            assert all(body.count(t) == int(r[t]) for t in TERMS), r["entry"]
    expected = {
        "D": ([34, 14, 14, 10, 0, 4], [10, 5, 10, 7, 0, 4]),
        "L": ([9, 5, 3, 0, 1, 1], [4, 4, 2, 0, 1, 1]),
        "T": ([0, 0, 2, 0, 0, 0], [0, 0, 2, 0, 0, 0]),
    }
    for key, (freq, entries) in expected.items():
        group = [r for r in rows if r["entry"].startswith(key)]
        assert [sum(int(r[t]) for r in group) for t in TERMS] == freq
        assert [sum(int(r[t]) > 0 for r in group) for t in TERMS] == entries
    # Manually adjudicated codes. The text search cannot assign them.
    special = {"D7": "危而不治", "L2": "限制", "L5": "亲属", "L11": "致命症"}
    person = {f"D{i}" for i in range(1, 12) if i != 7} | {"L8", "L10"}
    for r in rows:
        key = r["entry"]
        assert r["终点读法"] == special.get(key, "本人" if key in person else "未直书")
    assert {r["entry"] for r in rows if int(r["死"])} == person | {"L2", "L5"}


if __name__ == "__main__":
    data = None
    if sys.argv[1:] == ["--stdin"]:
        data = {}
        for line in sys.stdin:
            n, body = line.rstrip("\r\n").split("\t", 1)
            assert int(n) not in data
            data[int(n)] = body
        assert set(range(5726, 5960)) - {5822, 5932} <= data.keys() <= set(range(5726, 5960))
    elif sys.argv[1:]:
        raise SystemExit("usage: verify_gongdu_v10_outcomes.py [--stdin]")
    check(read("OUTCOME-TERMS"), read("SIX-FU-SEASON"), data)
    print("PASS 27 entries / 6 terms / 14 death character hits by entry / 12 subject readings. Text checked:", data is not None)
