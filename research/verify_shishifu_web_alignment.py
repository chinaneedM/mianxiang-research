"""Verify stored intervals or replay a local collation of the five plain-text extracts.

Use --texts SQ_SINGLE NW_SINGLE SQ_COMMENTED NW_COMMENTED CONTROL for an independent replay.
Each input must preserve the nonblank extracted display lines in note 297.
No fetching is performed. Offsets are Unicode code points, zero-based, end-exclusive.
"""
import argparse
import csv
import unicodedata
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "SHISHIFU-WEB-ALIGNMENT-R1.csv"
KEYS = ("unit", "short_start", "length", "sq_start", "sq_gap", "nw_start", "nw_gap")
SHORT = "3b2b21767038921a21d4f22712746a9f9e697e8984b495acfb708ffc53c39a68"
HASHES = (SHORT, SHORT, "88b4c1beb2eba6072db428b744817435ae14f33d1113297bff89b2c203b3b164",
          "0a95e58c47b0a0e87acefc2b4172c474e943bfa7d34a30ae70517d41837f712f",
          "2803a8b12deedf12f74a788ae6ae64132da1dea2e1a35da1e68f123e4fef8893")


def lines(file):
    return [s.strip() for s in Path(file).read_text(encoding="utf-8").splitlines() if s.strip()]


def positions(chunks, book):
    end = 0
    for i, chunk in enumerate(chunks, 1):
        start = book.find(chunk)
        if start < end or book.find(chunk, start + 1) != -1:
            raise ValueError(f"Unit {i}: no unique, ordered literal match")
        yield start, start - end
        end = start + len(chunk)
    if end != len(book):
        raise ValueError("Commented range extends beyond the closing unit")


def align(chunks, sq, nw):
    offset = 0
    left, right = (list(positions(chunks, s)) for s in (sq, nw))
    for i, (text, a, b) in enumerate(zip(chunks, left, right), 1):
        yield i, offset, len(text), *a, *b
        offset += len(text)


def unpunctuated(text):
    return "".join(c for c in text if not c.isspace() and not unicodedata.category(c).startswith("P"))


def compare_control(chunks, other):
    assert not any(unit in other for unit in chunks)
    plain = unpunctuated(other)
    assert (len(unpunctuated("".join(chunks))), len(plain)) == (3010, 3990)
    matches = [i for i, unit in enumerate(chunks, 1) if unpunctuated(unit) in plain]
    assert matches == [46, 73, 76, 100, 143]


def reproduce(paths):
    data = [lines(p) for p in paths]
    assert list(map(len, data)) == [162, 162, 275, 275, 253]
    strings = ["".join(v) for v in data]
    if tuple(sha256(s.encode("utf-8")).hexdigest() for s in strings) != HASHES:
        raise ValueError("At least one source differs from the recorded transcription")
    a, b, sq, nw, control = strings
    compare_control(data[0], control)
    assert a == b
    assert sum(x != y for x, y in zip(*data[:2])) == 2
    assert nw[8679] == "其" and nw[:8679] + nw[8680:] == sq
    result = list(align(data[0], sq, nw))
    # The second web edition has one full stop at a different line break.
    for book, offset in [(sq, 3), (nw, 5)]:
        assert sum(g > 0 for _, g in positions(data[1], book)) == 137
        assert "".join(book[r[offset]:r[offset] + r[2]] for r in result) == a
    return result


def verify(rows):
    assert len(rows) == 162
    base = sq_end = nw_end = 0
    changes = []
    for j, (i, short, size, s, g, n, h) in enumerate(rows, 1):
        assert i == j and size > 0 and short == base
        assert g >= 0 and h >= 0 and s == sq_end + g and n == nw_end + h
        if h != g:
            changes.append((j - 1, h - g))
            assert sq_end <= 8679 < s and nw_end <= 8679 < n
        base += size
        sq_end = s + size
        nw_end = n + size
    assert (base, sq_end, nw_end) == (3651, 12291, 12292)
    assert rows[0][3:] == (0, 0, 0, 0)
    assert changes == [(106, 1)]
    assert all(sum(row[c] > 0 for row in rows) == 137 for c in (4, 6))
    print("162 ordered intervals, 137 internal gaps. One extra character after unit", changes[0][0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--texts", nargs=5, type=Path)
    opts = parser.parse_args()
    with TABLE.open(encoding="utf8", newline="") as handle:
        reader = csv.reader(handle)
        assert tuple(next(reader)) == KEYS
        rows = [tuple(map(int, line)) for line in reader]
    verify(rows)
    if opts.texts:
        assert reproduce(opts.texts) == rows
        print("Replayed all four text pairs from local files and verified their digests. Control: 0 raw and 5 unpunctuated matches.")


if __name__ == "__main__":
    main()
