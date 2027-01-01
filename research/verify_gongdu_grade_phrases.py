"""Check the concordance independently of row order. Optional input is a local text excerpt."""
from collections import Counter, defaultdict
import argparse
import csv
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
FIGURE = ROOT.parent / "assets/research/gongdu-v12-grade-phrases-r1.svg"


def read(name):
    with (ROOT / f"GONGDU-{name}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def extract(text):
    # Physical line and page wraps are not sentence boundaries.
    text = "".join(text.split())
    a, b = text.split("测量活法详解第三")
    assert a.startswith("三．凡人之测量合并。得一百分者。")
    assert b.endswith("故列为第十二也。")
    grades = re.findall(r".*?(?:品。|品之一也。|品之二也。)", a)
    clauses = re.findall(r".*?故列为第[一二三四五六七八九十]+也。", b)
    assert (len(grades), len(clauses)) == (14, 12)
    assert "".join(grades) == a and "".join(clauses) == b
    # Index four-character starts. Extend each hit right unless it can
    # already extend left. Equal strings in one cell count only once.
    def words(parts):
        result = defaultdict(list)
        for n, part in enumerate(parts, 1):
            for segment in re.split("[。．]", part):
                for i in range(len(segment) - 3):
                    result[segment[i:i+4]].append((n, segment, i))
        return result
    left, right = words(grades), words(clauses)
    found = set()
    for key in left.keys() & right.keys():
        for i, s, x in left[key]:
            for j, t, y in right[key]:
                if x and y and s[x-1] == t[y-1]:
                    continue
                k = 4
                while x+k < len(s) and y+k < len(t) and s[x+k] == t[y+k]:
                    k += 1
                found.add((i, j, s[x:x+k]))
    return found


def check(rows):
    index = {(int(r["第二序"]), int(r["第三条"]), r["同文"]): r["类别"] for r in rows}
    assert len(rows) == len(index) == 49
    assert all(1 <= i <= 14 and 1 <= j <= 12 and len(w) >= 4 for i,j,w in index)
    assert len({w for i,j,w in index}) == 34
    assert Counter(index.values()) == {"数词":14, "算法用语":8, "残句":4, "评语":23}
    cells = defaultdict(set)
    for (i,j,w), tag in index.items():
        if re.fullmatch("得.十分|.十分者", w):
            assert tag == "数词"
        elif w in {"两相抵折", "而欠分数", "分数之多"}:
            assert tag == "算法用语"
        elif w in {"或为弟兄", "或为族戚", "此为中等"}:
            assert tag == "残句"
        else:
            assert tag == "评语"
        cells[i,j].add(tag)
    grid = {key for key, tags in cells.items() if "评语" in tags}
    assert len(cells) == 33 and len(grid) == 13
    assert Counter(i-j for i,j in grid) == {0:2, 1:8, 2:2, 3:1}
    assert {j for i,j in grid if i == 8} == {5,6,7}
    assert {i for i,j in grid if j == 5} == {6,7,8}
    assert {(i,j) for i,j,w in index if len(w) >= 5} == {(4,3),(5,4),(7,5),(9,8),(10,9)}
    assert {(i,j) for i,j,w in index if w == "丰衣足食"} == {(10,9),(10,10)}
    return index, cells


def shifts(cells, strict=False):
    """Test additive offsets only for shared descriptors with explicit totals."""
    grades = read("V12-GRADE-WORDING")
    clauses = read("METHOD3-CLAUSE-AUDIT")
    tens = dict(zip("一二三四五六七八九", range(10, 100, 10)))
    tens[""] = 10
    tens["一百"] = 100
    tests = {}
    for (i,j), tags in cells.items():
        if "评语" not in tags:
            continue
        original = grades[i-1]["原文分数短语"].split("得")[-1].removesuffix("分")
        value = tens[original.removesuffix("十")]
        condition = clauses[j-1]["原文明列总分条件"]
        if not condition:
            continue
        # Entries 9 and 10 also discuss individual components. We only test
        # their four-way combined alternatives here. Never fill an omitted item.
        lo, hi = [int(n)-value for n in re.split("[–或]", condition)]
        tests[i,j] = (lo, hi, "或" in condition)
    assert set(tests) == {(4,3),(5,4),(6,5),(7,5),(8,5),(8,7),(10,9),(10,10)}
    if not strict:
        note = (ROOT / "GONGDU-V12-GRADE-PHRASES-R1.md").read_text(encoding="utf-8")
        rows = [line.split("|")[1:-1] for line in note.splitlines() if re.match(r"^\| [0-9]", line)]
        assert len(rows) == len(tests)
        for row, ((i,j),(a,b,pair)) in zip(rows, sorted(tests.items())):
            base, clause, phrase, values, differences, verdict = [x.strip() for x in row]
            assert "一二三四五六七八九十".index(clause) + 1 == j
            assert int(base) == 110 - 10*i and phrase
            sep = " 或 " if pair else " 至 "
            # Clause 10 lists 15 before 10 in the scan. The source CSV sorts them.
            declared = tuple(int(x) for x in values.split(sep))
            deltas = tuple(int(x) for x in differences.split(sep))
            assert tuple(x - int(base) for x in declared) == deltas
            assert (tuple(sorted(deltas)) if pair else deltas) == (a, b)
            assert (verdict == "合") == (10 in (a,b) if pair else a <= 10 <= b)
            assert verdict in {"合","不合"}

    def support(x):
        return {ij for ij,(a,b,pair) in tests.items()
                if (x in (a,b) if pair else (a < x <= b or (not strict and a == x)))}
    # With integer endpoints, membership is constant on each open interval.
    endpoints = sorted({n for a,b,_ in tests.values() for n in (a,b)})
    probes = endpoints + [(a+b)/2 for a,b in zip(endpoints, endpoints[1:])]
    peak = max(len(support(x)) for x in probes)
    assert [x for x in probes if len(support(x)) == peak] == [10]
    missed = {(8,5),(10,10)}
    if strict:
        missed.add((7,5))
    assert set(tests) - support(10) == missed
    assert len(support(0)) == (1 if strict else 4)
    return peak


def check_figure(cells):
    grades = read("V12-GRADE-WORDING")
    clauses = read("METHOD3-CLAUSE-AUDIT")
    assert len(grades) == 14 and len(clauses) == 12
    assert clauses[4]["原文明列总分条件"] == "50–60"
    assert clauses[8]["原文明列总分条件"] == "20或25"
    assert clauses[9]["原文明列总分条件"] == "10或15"
    root = ET.parse(FIGURE)
    labels = [g["等"]+g["品末"] for g in grades]
    assert [root.find(f".//*[@id='grade-{i}']").text for i in range(1,15)] == labels
    assert [root.find(f".//*[@id='value-{i}']").text for i in range(1,15)] == [
        g["原文分数短语"] for g in grades]
    marks = [e for e in root.iter() if e.get("id", "").startswith("cell-")]
    assert len(marks) == len(cells)
    for (i,j), tags in cells.items():
        el = root.find(f".//*[@id='cell-{i}-{j}']")
        assert el is not None
        assert el.tag.endswith("}rect" if "评语" in tags else "}circle")
        assert int(el.get("x" if "评语" in tags else "cx")) == 351+47*(j-1)-(14 if "评语" in tags else 0)
        assert int(el.get("y" if "评语" in tags else "cy")) == 202+39*(i-1)-(12 if "评语" in tags else 0)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("excerpts", nargs="*", type=Path)
    args = p.parse_args()
    index, cells = check(read("V12-SHARED-PHRASES"))
    check_figure(cells)
    assert (shifts(cells), shifts(cells, strict=True)) == (6, 5)
    for file in args.excerpts:
        observed = extract(file.read_text(encoding="utf-8-sig"))
        assert observed == set(index), (file.name, len(observed - set(index)), len(set(index) - observed))
    print(f"14 x 12: 49 hits, 33 cells, 13 with descriptors. Source excerpts compared: {len(args.excerpts)}")
