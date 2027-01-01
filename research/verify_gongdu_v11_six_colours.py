"""Verify chapter 11 headings and chapter 10 comparison anchors, not facial judgements."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def table(stem):
    with (ROOT / f"GONGDU-{stem}-R1.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def verify(rows):
    labels = defaultdict(list)
    for label in table("253-LABELS"):
        labels[label["entry"]].append(label)
    lists = table("V11-TWO-TWELVES")
    assert set(labels) == {row["键"] for row in lists} and len(labels) == 12
    assert sorted(map(len, labels.values())) == [1]*6 + [2]*6
    assert all(mark["reading"] == row["甲名"] for row in lists for mark in labels[row["键"]])
    assert [row["键"] for row in lists if row["甲名"] != row["乙分题"]] == ["H04","H09","H11"]
    assert [r["heading"] for r in rows] == [v+"色" for v in "赤黑枯惨腻自"]
    assert [r["other"] for r in rows] == [v+"色" for v in "赤黑枯惨腻白"]
    assert [r["exception"] for r in rows] == list("夏冬--春秋")
    assert [(r["number"], r["other_number"]) for r in rows] == [("-","-")]*4 + [("二时","三时")]*2
    assert [r["rows256"] for r in rows] == ["4–7","8–11","12–15","16–19","20–23","24–26"]
    similes = table("V10-FIVE-COLOR-SIMILES")
    assert [(r["修饰"],r["物240喻体"]) for r in similes if r["陈色"] == "黑"] == [
        ("明润","乌鸦之翎羽"),("惨滞","地灰之浸湿")]
    svg = ET.parse(ROOT.parent / "assets/research/gongdu-crow-feathers-r1.svg")
    labels = {t.text for t in svg.iter("{http://www.w3.org/2000/svg}text")}
    assert {"黑而明润","黑而惨滞","滞而无光","乌鸦之翎羽","浸湿的地灰","钱纸焚化之灰"} <= labels


def collate(rows, stream):
    data = {}
    for line in stream:
        key, n, body = line.rstrip("\n").split("\t", 2)
        assert (key, int(n)) not in data
        data[key, int(n)] = body
    assert len(data) == 49
    for k in ("194", "824"):
        for i, r in enumerate(rows):
            start, end = (int(r[p+k]) for p in ("first","last"))
            text = "".join(data[k,n] for n in range(start, end+1))
            if i == 5 and k == "194":
                text = text.partition("公笃曰")[0].rstrip()
                assert text.endswith("第六也。")
            title = ("一二三四五六"[i]+"．"+r["heading"] if k == "194" else str(i+1)+"."+r["other"])
            assert text.startswith(title)
            if k == "194":
                assert r["modifier"] in text
            if i == 1:
                assert text.index("滞而无光") < text.index("乌鸦之翎羽") < text.index("钱纸焚化之灰") < text.index("浸湿之地灰")
            if i >= 4:
                assert r["number" if k == "194" else "other_number"] in text
                assert ("夏秋次之" if i == 4 else "春夏冬") in text
            if r["exception"] == "-":
                assert "四时皆不利" in text and "同类相求" not in text
            else:
                assert r["exception"]+"季" in text and "同类相求" in text


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    rows = table("V11-SIX-COLOURS")
    verify(rows)
    if sys.argv[1:] == ["--stdin"]:
        collate(rows, sys.stdin)
    elif sys.argv[1:]:
        raise SystemExit("expected --stdin or no arguments")
    print("PASS: 18 labels, two lists of 12, 6 headings, 2 simile groups. Input checked:", bool(sys.argv[1:]))
