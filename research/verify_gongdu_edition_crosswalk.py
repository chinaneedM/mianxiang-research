"""Check the two independent page sequences, never treating rows as page offsets."""
from collections import Counter
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_rows(stem):
    with (ROOT / f"GONGDU-{stem}-R1.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    rows = read_rows("JIWEN-FOUR-SERIES-PAGE-CROSSWALK")
    assert len(rows) == 30
    for field in ("ji_toc", "ji_series", "ji_page", "s194_page", "s194_volume"):
        values = [int(r[field]) for r in rows]
        assert values == sorted(values), field
    assert len(set(r["ji_page"] for r in rows)) == len(rows)
    assert Counter(r["s194_page"] for r in rows).most_common(1) == [("16", 2)]
    starts = []
    for group in range(1, 5):
        selected = [r for r in rows if int(r["ji_series"]) == group]
        assert all(int(r["ji_toc"]) in {2 * group - 1, 2 * group} for r in selected)
        starts.append(tuple(int(selected[0][k]) for k in ("ji_page", "s194_volume", "s194_page")))
    assert starts == [(1, 1, 5), (273, 5, 92), (569, 8, 177), (849, 11, 253)]
    assert [r["ji_page"] for r in rows if r["relation"] == "正文另核"] == ["1", "424"]
    assert rows[-1]["ji_heading"] == "五行氣化訣" and rows[-1]["s194_heading"] == "五行生化诀"

    joins = read_rows("RIGHT-COMMENTARY-LOCATORS")
    assert Counter(r["source"] for r in joins) == {"S-587": 1, "S-187": 5}
    assert len({r["anchor"] for r in joins}) == 6
    direct = [r["s194_page"] for r in joins if r["s194_join"] == "邻段直接相接"]
    assert direct == ["134", "190", "200", "265", "318"]
    assert [r["s194_page"] for r in joins if r["s194_join"] == "连同前章未见"] == ["193–194"]
    ear, = [r for r in rows if r["ji_page"] == joins[0]["location"]]
    assert (ear["ji_heading"], ear["s194_page"]) == (joins[0]["post"], joins[0]["s194_page"])

    terms = read_rows("JIAOYAO-CONTEXTS")
    assert len(terms) == len({r["text_line"] for r in terms}) == 8
    assert [int(x["page"]) for x in terms] == [59, 117, 208, 276, 306, 306, 306, 307]
    assert sum(x["region"] == "鱼尾" for x in terms) == 5
    print("30 selected titles in 4 series, 6 commentary loci, 8 jiaoyao contexts.")


if __name__ == "__main__":
    main()
