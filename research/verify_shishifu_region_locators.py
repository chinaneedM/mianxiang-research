"""Cross-check notes 302–304 against the two archived HY1392 indexes.

Optional --diagram takes the nonempty display lines from 107 through 332
inclusive, prefixed with their decimal display line and a tab. No requests.
"""
import argparse
import csv
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def table(stem):
    with (ROOT / (stem + "-R1.csv")).open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        return list(reader)


def original_lines(path):
    pairs = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.strip():
            n, content = line.split("\t", 1)
            stripped = "".join(c for c in content
                               if not (c.isspace() or unicodedata.category(c).startswith("P")))
            assert int(n) not in pairs
            pairs[int(n)] = stripped
    return pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagram", type=Path)
    opts = parser.parse_args()
    originals = original_lines(opts.diagram) if opts.diagram else {}
    lines, glyphs, joins = {}, {}, {}
    for line, length, first, last, repeat in table("SHENXIANG-HY1392-DIAGRAM-TEXT-LINE-SIZES"):
        n, width, first, last = map(int, [line, length, first, last])
        assert 2 * (last - first + 1) == width
        if opts.diagram:
            assert len(originals[n]) == width
        for j in range(first, last + 1):
            assert j not in lines
            lines[j] = n
            if opts.diagram:
                offset = 2 * (j - first)
                glyphs[j] = originals[n][offset:offset + 2]
    if opts.diagram:
        assert set(originals) == set(lines.values())
    for row, name, _, indexes, starts, *_ in table("SHENXIANG-HY1392-SONG-TO-DIAGRAM-INDEX"):
        assert len(indexes.split()) == len(starts.split())
        for slot, (j, pos) in enumerate(zip(indexes.split(), starts.split()), 1):
            assert int(j) not in joins
            joins[int(j)] = int(row), name, slot, int(pos)
    assert set(lines) == set(joins) == set(range(1, 129))
    selected, locations = {}, {}
    for j, n, term, row, name, slot, pos in table("SHISHIFU-REGION-LOCATORS"):
        j, n, row, slot, pos = map(int, [j, n, row, slot, pos])
        assert j not in selected and len(term) == 2
        assert n == lines[j] and joins[j] == (row, name, slot, pos) and pos > 0
        if opts.diagram:
            assert glyphs[j] == term
        selected[j] = term
        locations.setdefault(term, []).append((row, pos))
    assert len(selected) == 14 and len(locations) == 13
    assert sorted(locations["額角"]) == [(3, 5), (4, 5)]
    for row, terms, starts in [
        (6, ("魚尾", "奸門", "天門", "玄武"), (15, 17, 24, 26)),
        (9, ("法令", "竈上", "宮室"), (8, 10, 12)),
        (10, ("井部", "細厨"), (6, 10)),
        (11, ("委巷", "通衢"), (10, 12)),
        (12, ("道路",), (26,)),
    ]:
        for word, start in zip(terms, starts):
            assert locations[word] == [(row, start)]
    print("14 locators, 13 names, two distinct chart labels for 額角.",
          "Source glyphs replayed." if opts.diagram else "Stored indexes only.")


if __name__ == "__main__":
    main()
