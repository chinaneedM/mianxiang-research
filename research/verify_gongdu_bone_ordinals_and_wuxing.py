"""Cross-check editorial layers and comparable positions, not the historical claims."""
from collections import Counter
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def rows(stem):
    with (BASE / f"{stem}-R1.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def ordinal(value):
    """Parse the small range of numeral forms actually used on pp. 103–114."""
    units = {v: i for i, v in enumerate("一二三四五六七八九", 1)}
    if value in units:
        return units[value]
    for prefix, tens in (("二十", 20), ("三十", 30), ("十", 10), ("廿", 20), ("卅", 30)):
        if value.startswith(prefix):
            tail = value[len(prefix):]
            return tens + (units[tail] if tail else 0)
    raise ValueError(value)


def verify_bones():
    old = rows("GONGDU-BONE-FORMS-PAGE-SPANS")
    current = rows("GONGDU-BONE-HEADING-AND-CLAUSE")
    initial = (BASE / "GONGDU-BONE-TERM-REGISTER-R1.md").read_text(encoding="utf-8")
    labels = {int(line.split("|")[1]): line.split("|")[2].strip()
              for line in initial.splitlines()
              if line.startswith("|") and line.split("|")[1].strip().isdigit()}
    assert len(old) == len(current) == len(labels) == 34
    literal, substantive, counts = [], [], Counter()
    for i, (record, prior) in enumerate(zip(current, old), 1):
        assert all(record[k] == prior[k] for k in ("式次", "起页", "止页"))
        assert record["来源"] == "S-194" and prior["证据层"].startswith("S-001-view178")
        assert record["初始台账名"] == labels[i]
        assert record["同页配图状态"] == "未见对应图"
        heading, clause = record["红题号"], record["黑字起句号"]
        assert i == int(record["式次"]) == ordinal(heading)
        counts[ordinal(clause)] += 1
        if heading != clause:
            literal.append(i)
        if ordinal(clause) != i:
            substantive.append(i)
    assert literal == [21, 28] and substantive == [28]
    assert counts[18] == 2 and counts[28] == 0 and len(counts) == 33
    assert [current[i-1]["首称"] for i in (6, 16, 18, 23, 27, 28)] == [
        "五花骢枕骨", "玉堂云垒骨", "锐角长寿骨", "一炁悬针骨", "左右撒插骨", "一阳骨"]
    return len(current), substantive


def verify_comparison():
    table = rows("WUXING-DAYI-VOLUME-THREE-FIVE-OFFICERS")
    assert [row["层次"] for row in table] == ["甲乙", "又一说", "道家分述", "管子分述"]
    assert all(row["来源"] == "S-469" for row in table)
    assert [row["物理页"] for row in table] == ["64", "65", "65", "65"]
    a, b, dao, guan = table
    assert a["口部原词"] == "口唇" and all(r["口部原词"] == "口" for r in table[1:])
    keys = ["目", "耳", "鼻", "舌", "口部所配"]
    assert [k for k in keys if a[k] == b[k]] == ["目", "耳"]
    movement = {a[k]: b[k] for k in keys if a[k] != b[k]}
    assert movement == {"肺": "心", "心": "脾", "脾": "肺"}
    assert all(r[k] == "未重列" for r in (dao, guan) for k in keys[:2])
    assert all(dao[k] == b[k] for k in keys[2:])
    assert guan["舌"] == "未补" and guan["另项"] == "心应下窍"
    assert guan["鼻"] == "脾" and guan["口部所配"] == "肺"
    return len(table)


if __name__ == "__main__":
    total, conflicts = verify_bones()
    print(f"PASS: {total} headings, mismatched ordinal at {conflicts}; {verify_comparison()} textual contexts.")
