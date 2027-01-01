"""Compare the historical reading tables. No body coordinates or diagnostic rules."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / (name + "-R1.csv")).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def index(name, field):
    rows = read(name)
    result = {r[field]: r for r in rows}
    assert len(rows) == len(result), (name, field)
    return result


def verify(rows):
    data = {(r["对象"], r["层次"]): r for r in rows}
    assert len(rows) == len(data) == 18
    tang = index("TANG-GONGDU-SECOND-FIGURE-TEXT-CROSSWALK", "id")
    c24 = index("GONGDU-C24-RELATION-WORD-INDEX", "entry")
    cross = index("GONGDU-24-12-REGION-CROSSWALK", "entry")
    charts = {n: index(f"GONGDU-{n}-LABELS", "id") for n in [223, 239, 241]}
    for i, (key, entry, link) in enumerate(
        [("根", "C09", "L1"), ("梁", "C14", "L2"), ("准", "C15", "L8")], 5
    ):
        before = data[key, "医家第二图式"]
        src = tang[f"M{i-3:02d}"]
        assert src["历史配属词"] == before["所系原词"][0]
        assert src["S001_关系原字"] == before["关系原词"]
        assert before["页"] == "220"
        label = data[key, "新修第一图"]
        word = charts[223][f"M{i:02d}"]
        assert word["reading"] == label["所系原词"] and label["关系原词"] == "无"
        assert word["relation"] == ("图读" if key == "准" else "疑读")
        assert label["页"] == "223" and label["证据"] == "图签"
        body = data[key, "新修第一图解"]
        assert body["所系原词"].startswith(word["reading"])
        assert (body["页"], body["关系原词"]) == ("225", "正系")
        c, end = data[key, entry], data[key, entry + "结"]
        assert c["页"] == c24[entry]["S001_条首页"]
        assert int(end["页"]) - int(c["页"]) == (0 if key == "准" else 1)
        assert end["关系原词"] == "更名" and c["位置名"] == end["位置名"]
        assert c["所系原词"] == body["所系原词"]
        assert set(c["关系原词"].split("|")) <= set(c24[entry]["opening_relation_words"].split("|"))
        second, third = charts[239][f"M{i:02d}"], charts[241][f"M{i-1:02d}"]
        assert (second["entry"], third["entry"]) == (entry, link)
        assert link in cross[entry]["disease_ids"].split("|")
        assert second["reading"] == third["reading"] == end["所系原词"] == c24[entry]["term"]
        if key != "准":
            later = data[key, link]
            assert later["页"] == "246" and later["关系原词"] == "正系"
            assert later["所系原词"].startswith(label["所系原词"])
    assert data["根", "医家第一图式"]["关系原词"] == "疑问"
    assert [data[k, c]["关系原词"] for k, c in zip("根梁准", ["C09", "C14", "C15"])] == [
        "连带系", "应证系|相通系", "正系"
    ]


if __name__ == "__main__":
    source = read("GONGDU-V10-MIDLINE-RELATIONS")
    verify(source)
    print("PASS 18 readings / 3 sites / 3 charts. Textual consistency only.")
