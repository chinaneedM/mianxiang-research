"""Cross-check reading references against the existing V9 indexes."""
from pathlib import Path
import csv


def rows(stem):
    with Path(__file__).with_name("GONGDU-" + stem + "-R1.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def main():
    lines = {r["序"]: r for r in rows("V9-LINE-LOCATORS")}
    sleep = {r["原序"]: r for r in rows("V9-SLEEP-18")}
    data = rows("V12-MOUTH-LINE-CONTROLS")
    assert [int(r["序"]) for r in data] == list(range(1, 19))
    assert {r["物276品名"] for r in data} == {r["品名"] for r in rows("QUALITY-ENDINGS")[10:14]}
    assert [r["表序"] for r in data if r["卷九表"] == "纹"] == ["63","57","20","25","26","19"]
    assert [r["表序"] for r in data if r["卷九表"] == "卧"] == ["8","10"]
    for row in data:
        assert all(row.values())
        key = row["表序"]
        if row["卷九表"] == "纹":
            ref = lines[key]
            assert ref["锚字"] == row["参照对象"] and ref["锚字所在物理页"] == row["参照物页"]
        elif row["卷九表"] == "卧":
            ref = sleep[key]
            assert ref["题名"] == row["参照对象"] and ref["物理页"] == row["参照物页"]
        else:
            assert row["卷九表"] == key == "无"
    assert lines["20"]["锚字"] == "分犀纹" and "分尸纹" in data[12]["物276定位词"]
    assert [lines[k]["位置或承接"] for k in ("57", "63")] == ["印堂", "口角"]
    assert [lines[k]["限定或校记"] for k in ("25", "26")] == ["一直而深", "一直而浅"]
    assert data[1]["物276定位词"] == data[2]["物276定位词"]
    assert data[4]["物276定位词"] == data[5]["物276定位词"]
    assert sleep["10"]["题名"] == "估眼卧"
    print("18 references, 6 line and 2 sleep anchors, variant forms retained")


if __name__ == "__main__":
    main()
