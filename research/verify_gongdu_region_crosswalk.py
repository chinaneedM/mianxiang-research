"""Textual crosswalk integrity; NOT anatomical/medical validation."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def load(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def main():
    source = load("GONGDU-242-251-ENTRIES-R1.csv")
    valid = {r["entry"] for r in source}
    assert len(source) == len(valid) == 27
    records = load("GONGDU-24-12-REGION-CROSSWALK-R1.csv")
    assert len(records) == 36
    assert Counter(r["scheme"] for r in records) == {"C": 24, "H": 12}
    assert len({r["entry"] for r in records}) == 36
    grouped = {}
    for scheme, size in (("C", 24), ("H", 12)):
        items = [r for r in records if r["scheme"] == scheme]
        assert [r["entry"] for r in items] == [f"{scheme}{i:02}" for i in range(1, size + 1)]
        refs = [x for r in items for x in r["disease_ids"].split("|") if x]
        assert set(refs) <= valid
        assert all(r["source_anchor"] and r["relation"] and r["note"] for r in items)
        grouped[scheme] = set(refs)
    assert len(grouped["C"]) == 22
    assert len(grouped["H"]) == 13
    assert valid - grouped["C"] == {"D11", "L5", "L7", "T1", "T2"}
    assert Counter(x[0] for x in grouped["H"]) == {"D": 7, "L": 4, "T": 2}
    assert {r["entry"] for r in records if r["scheme"] == "C" and not r["disease_ids"]} == {"C01", "C07", "C13", "C19"}
    openings = load("GONGDU-C24-RELATION-WORD-INDEX-R1.csv")
    assert [(r["entry"], r["S001_条首页"]) for r in records[:24]] == [
        (r["entry"], r["S001_条首页"]) for r in openings]
    assert [r["S001_条首页"] for r in records[24:]] == ["254"] * 6 + ["255"] * 6
    second = load("TANG-GONGDU-SECOND-FIGURE-TEXT-CROSSWALK-R1.csv")
    assert [r["id"] for r in second] == [f"M{i:02}" for i in range(1, 12)]
    assert all(r["S001_第二图式页"] == "220" for r in second)
    assert all(r["S001_关系原字"] == ("王系" if r["id"] in {"M02", "M11"} else "正系")
               for r in second)
    # Compare the late Tang edition's label positions to Chen's prose only.
    assert [r["S206_物理120图签"] for r in second] == [
        "肺", "心", "肝", "脾", "胆", "胃", "小肠", "三焦", "肾", "大肠", "子宫／膀胱"
    ]
    assert [int(r["图签处数"]) for r in second] == [1] * 4 + [2] * 7
    assert all(r["唐图与陈文比较"].strip() and r["S206_物理120图读"].strip() for r in second)
    pos = {r["id"]: r["S206_物理120图读"] for r in second}
    assert "耳前" in pos["M08"] and "下颊" in pos["M09"]
    assert "耳珠" in second[8]["陈氏第二图式_数字正文"]
    assert "图左子宫" in pos["M11"] and "图右膀胱" in pos["M11"]
    if __package__:
        from .verify_gongdu_figure_labels import verify
    else:
        from verify_gongdu_figure_labels import verify
    verify()
    print("PASS: 24 correction rows, 27 disease keys, 12 danger rows, 11 Tang comparisons and 18 label occurrences.")

if __name__ == "__main__":
    main()
