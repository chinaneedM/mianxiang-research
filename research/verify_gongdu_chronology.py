"""Conditional reading checks for notes 289–292. No edition dating by inference."""
import csv
from datetime import date
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"


def label(year):
    """Calendar-year labels anchored to the HKO 1922 table, not day boundaries."""
    return STEMS[(year - 1922 + STEMS.index("壬")) % 10] + BRANCHES[
        (year - 1922 + BRANCHES.index("戌")) % 12
    ]


def ordered(years, marks):
    matches = [[year for year in years if label(year) == mark] for mark in marks]
    return [(a, b, c) for a, b, c in product(*matches) if a < b < c]


def main():
    with (ROOT / "GONGDU-CHRONOLOGY-EVIDENCE-R1.csv").open(encoding="utf8") as f:
        items = list(csv.DictReader(f))
    rows = {row["key"]: row for row in items}
    assert len(rows) == len(items) == 14
    assert all(r["source"] == "S-194" and int(r["page"]) <= 338 for r in items)
    assert len({r["line"] for r in items}) == len(items)
    assert all(int(x["line"]) < int(y["line"]) for x, y in zip(items, items[1:]))
    assert int(rows["water"]["year"]) == 1911 + 12 > int(rows["preface"]["year"]) == 1911 + 11
    candidates = [r for r in items if r["qualified_as"] == "民国时段候选"]
    assert [r["key"] for r in candidates] == ["first", "review", "spring"]
    marks = [r["phrase"][:2] for r in candidates]
    assert marks == ["壬戌", "壬申", "丙子"]
    assert ordered(range(1912, 1950), marks) == [tuple(int(r["year"]) for r in candidates)] == [(1922, 1932, 1936)]
    wide = range(1852, 2010)
    assert [y for y in wide if label(y) == "丙子"] == [1876, 1936, 1996]
    bigger = ordered(wide, marks)
    assert len(bigger) == 10 and (1922, 1932, 1936) in bigger
    assert {r["key"] for r in items if r["year"]} == {
        "preface", "water", "first", "review", "reform", "spring"
    }
    # End-exclusive dates transcribed from the HKO tables, not observed visit dates.
    assert (date(1922, 11, 29) - date(1922, 11, 19)).days == 10
    spring = date(1936, 1, 24)
    spans = [(date(1936, 4, 20) - spring).days, (date(1936, 5, 20) - spring).days,
             (date(1936, 5, 6) - date(1936, 2, 5)).days]
    assert spans == [87, 117, 91]
    # All headings treated as current official names is a falsifiable premise.
    year = int(rows["reform"]["year"])
    lower = date(year, 9, 5)
    zhili_upper = date(1928, 8, 1)
    fengtian_upper = date(1929, 3, 1)
    assert zhili_upper < lower < fengtian_upper
    print(f"14 loci. Ordered year triples in wider window: {len(bigger)}. Spring spans: {spans}.")


if __name__ == "__main__":
    main()
