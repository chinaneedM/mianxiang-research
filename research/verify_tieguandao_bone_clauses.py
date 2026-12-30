"""Recount named clauses from hand-checked columns of NLC 42701."""
from collections import Counter
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent
with (ROOT / "TIEGUANDAO-42701-BONE-NAMING-R1.csv").open(encoding="utf-8") as src:
    clauses = list(csv.DictReader(src))

# These are the columns of the naming passage, not the whole chapter.
columns = [(62, i) for i in range(10, 13)] + [(63, i) for i in range(1, 9)]
first, last, split = [], [], {}
for i, row in enumerate(clauses, start=1):
    assert int(row["条"]) == i and all(row.values())
    start = (int(row["物理起页"]), int(row["正文起栏"]))
    end = (int(row["物理止页"]), int(row["正文止栏"]))
    assert columns.index(end) - columns.index(start) in (0, 1)
    if last:
        assert last[-1] <= start
    first.append(start)
    last.append(end)
    if end != start:
        split[i] = row["所称原字"]

assert set(first + last) == set(columns)
assert Counter(p for p, _ in last) == {62: 7, 63: 21}
assert Counter(c["称名词"] for c in clauses) == {"名曰": 23, "為": 5}
assert [c["所称原字"] for c in clauses if not c["所称原字"].endswith("骨")] == ["天犀", "伏犀"]
assert split == {6: "仙橋骨", 8: "玉環骨", 10: "壽星骨", 13: "玉枕骨",
                 16: "金骨", 19: "金城骨", 22: "驛馬外馳骨", 24: "遇仙骨"}
assert [i for i, (a, b) in enumerate(zip(first, last), 1) if a[0] != b[0]] == [8]
assert [c["所称原字"] for c in clauses if "山林" in c["定位与形态摘要"]] == [
    "金〔闕〕玉山骨", "慕道骨", "隱逸骨"]
assert [c["所称原字"] for c in clauses if "颧骨" in c["定位与形态摘要"]] == [
    "玉梁骨", "驛馬外馳骨", "富貴骨"]
assert clauses[18]["定位与形态摘要"] == "边城有骨起"
assert clauses[-1]["所称原字"] == "晚富骨"
print("42701: 28 naming clauses, 8 column joins including 1 page join")
