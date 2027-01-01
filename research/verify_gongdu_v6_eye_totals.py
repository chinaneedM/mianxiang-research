"""Textual totals only. No subject attributes or scoring interface."""
import csv
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def regroup(table, total, base):
    require(table["两目"] == base and sum(table.values()) == total, "table changed")
    target = Fraction(40,100) * total
    remaining = sorted(set(table) - {"两目"})
    hits = set()
    for size in range(len(remaining)+1):
        for subset in combinations(remaining, size):
            if base + sum(table[key] for key in subset) == target:
                hits.add(frozenset(subset))
    return target, hits


def verify():
    weights = read("GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv")
    clauses = read("GONGDU-EYE-CLAUSE-INDEX-R1.csv")
    require([int(r["条次"]) for r in clauses] == list(range(1,13)), "clause order")
    names = {r["术语候选"] for r in clauses}
    require(len(names) == 12, "duplicate name")
    for code, n, total, eye, solutions in (("F4H",12,70,24,8), ("F5",15,100,35,10)):
        selected = [r for r in weights if r["scheme"] == code]
        table = {r["label"]:int(r["points"]) for r in selected}
        require(len(selected) == len(table) == n, code)
        require({int(r["declared_total"]) for r in selected} == {total}, code)
        target, hits = regroup(table,total,eye)
        common = names & set(table)
        require(common == ({"泪堂"} if code == "F5" else set()), common)
        require(len(hits) == solutions and not any(s <= common for s in hits), code)
        require(sum("泪堂" in s for s in hits) == (2 if code == "F5" else 0), code)
        print(code, "source", Fraction(eye,total), "target", target, "replacement sum",
              total-eye+target, "numeric matches", len(hits), "exact-label matches", 0)
        for row in sorted(tuple(sorted(s)) for s in hits):
            print("  +", " / ".join(row))
    require(Fraction(5,10)-Fraction(40,100) == Fraction(1,10), "vol. 6")
    require(Fraction(24,70) != Fraction(35,100), "vol. 12")



def verify_order():
    rows = read("GONGDU-V6-EYE-LIST-AND-GLOSS-ORDERS-R1.csv")
    require(len(rows) == 14, "list size")
    for clause, order in (("1",[1,2,5,6,3,4,7,8]), ("2",[1,2,5,3,4,6])):
        group = [r for r in rows if r["clause"] == clause]
        require([int(r["list_order"]) for r in group] == list(range(1,len(order)+1)), clause)
        require(sorted(int(r["gloss_order"]) for r in group) == list(range(1,len(order)+1)), clause)
        linked = sorted(group, key=lambda r: int(r["gloss_order"]))
        require([int(r["list_order"]) for r in linked] == order, clause)
        require(all(r["gloss_key"].startswith(r["label"].replace("艶","艳")) for r in group), clause)
        print("clause", clause, "nonmatching positions", sum(v != i for i,v in enumerate(order,1)))

if __name__ == "__main__":
    verify()
    verify_order()
