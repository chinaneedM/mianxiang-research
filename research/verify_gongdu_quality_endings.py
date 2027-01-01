"""Collate closing expressions and test the two readings of the sixth link."""
import csv
import xml.etree.ElementTree as ET
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read_table(stem):
    with (HERE / f"GONGDU-{stem}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    order = read_table("FIFTEEN-QUALITY-ORDER-CROSSWALK")
    endings = read_table("QUALITY-ENDINGS")
    assert len(order) == len(endings) == 15
    assert [i["品名"] for i in endings] == list("清秀奇古厚正匀严寒浊残陋恶露") + ["不足"]
    for i, (row, old) in enumerate(zip(endings, order), 1):
        assert all(row.values()) and row["品名"] == old["quality_name"]
        assert str(i) == row["正文序"] == old["detail_order"]
        assert row["收束物页"] == old["detail_physical_page"].split("–")[-1]
        raw = row["收束原文"]
        assert raw.endswith("之局也。")
        assert (raw.count("得分数"), raw.count("减少分数")) == (
            (1, 0) if i <= 8 else (0, 1))
        if i == 1:
            assert raw == "是皆外清而得分数。此为清品之局也。"
        else:
            title = row["品名"] + ("品" if i != 15 else "")
            assert title + ("而得分数" if i <= 8 else "而减少分数") in raw
    assert [r["品名"] for r in endings if "而得分数之局" in r["收束原文"]] == list("秀奇古厚正匀严")
    links = read_table("BUZU-LINKS")
    nodes = list("形神气音色肉骨血筋纹")
    assert [r["首字"] for r in links] == nodes
    assert [r["次项"] for r in links] == nodes[1:] + nodes[:1]
    assert [int(r["句次"]) for r in links] == list(range(1, 11))
    assert "".join(r["中字"] for r in links) == "合" * 5 + "含" + "合" * 4
    assert {r["S824中字"] for r in links} == {"合"}
    for r in links:
        assert r["物276原句"] == r["首字"] + r["中字"] + r["次项"] + "不足。"
    svg = ET.parse(HERE.parent / "assets/research/gongdu-buzu-links-r1.svg")
    for key, words, start in (("node", nodes, 0), ("line", [r["物276原句"] for r in links], 1)):
        labels = svg.findall(f".//*[@data-{key}]")
        assert len(labels) == len(words)
        assert {int(t.get("data-" + key)): t.text for t in labels} == dict(enumerate(words, start))
    print("15 endings, 7 exact gain formulas + 1 split, 7 reductions, 10 linked clauses")


if __name__ == "__main__":
    main()
