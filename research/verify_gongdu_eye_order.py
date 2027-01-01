"""Keep the diplomatic reading and the proposed reading distinct."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET


def verify(rows, svg):
    assert len(rows) == 13
    cells = {e.get("id"): e.text for e in svg.iter() if e.get("id")}
    assert [r["id"] for r in rows] == ["C10"]*4 + ["D10"]*4 + ["V11"]*5
    assert [int(r["page"]) for r in rows] == [231]*4 + [245]*4 + [257]*2 + [258]*3
    assert [r["ordinal"] for r in rows] == list("无无无无一二三四一二三四五")
    assert [r["role"] for r in rows] == ["连续短语"]*4 + ["列举"]*4 + ["重要次序"]*5
    for i, r in enumerate(rows):
        assert int(r["position"]) == i - (0 if i < 4 else 4 if i < 8 else 8) + 1
        assert cells[r["id"] + "-" + r["position"]] == r["printed"]
    clean = [r["printed"].replace("忽", "") for r in rows]
    proposed = [r["reading"] for r in rows]
    assert clean[0] == "神娈" and proposed[0] == "神变"
    assert clean[1:] == proposed[1:]
    assert clean[4:8] == clean[8:12] == ["神脱", "神退", "神定", "神变"]
    assert clean[-1] == "贯瞳"
    assert len(set(clean[:4]) & set(clean[4:8])) == 3
    assert proposed[1:4] + proposed[:1] == proposed[4:8]
    assert proposed[:4] != proposed[4:8]


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    with (folder / "GONGDU-EYE-ORDER-R1.csv").open(encoding="utf8") as f:
        data = list(csv.DictReader(f))
    picture = ET.parse(folder.parent / "assets/research/gongdu-eye-order-r1.svg")
    verify(data, picture)
    print("PASS 13 labels. Shared terms: 3 literal, 4 with proposed reading.")
