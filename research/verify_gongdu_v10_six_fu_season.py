"""Check V10 concordance. Optional --text is a private UTF-8 transcription of the 27 entries only."""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FU = ("胃", "胆", "三焦", "膀胱", "大肠", "小肠")


def read_rows(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", type=Path, help="From 一．祖脉 through 不足月故也。 without line tags")
    args = parser.parse_args()
    rows = read_rows("GONGDU-V10-SIX-FU-SEASON-R1.csv")
    old = read_rows("GONGDU-242-251-ENTRIES-R1.csv")
    require(len(rows) == len(old) == 27, "scope")
    names = [r["entry"] for r in rows]
    require(len(set(names)) == 27, "duplicate entry")
    for r, prior in zip(rows, old):
        require(all(r[k] == prior[k] for k in ("entry", "article", "page")), r["entry"])
        require(all(r[k] in ("0", "1") for k in (*FU, "season_rule", "jue_count")), r["entry"])
        require((r["jue_count"] == "1") == ("绝" in r["jue_reading"]), r["entry"])
    spans = [i for r in rows for i in range(int(r["first_line"]), int(r["last_line"]) + 1)]
    require(spans == [i for i in range(5726, 5960) if i not in (5822, 5932)], "line coverage")
    seen = {r["entry"] for r in rows if any(r[k] == "1" for k in FU)}
    season = {r["entry"] for r in rows if r["season_rule"] == "1"}
    jue = {r["entry"] for r in rows if r["jue_count"] == "1"}
    require([sum(int(r[k]) for r in rows) for k in FU] == [3, 3, 2, 6, 3, 3], "columns")
    require(len(seen) == 12 and season == {"D8", "D9"}, "scope of hits")
    require(jue == {"D6", "D7", "D8", "D9", "L4"}, "jue")
    require(seen & season & jue == {"D8", "D9"}, "intersection")
    if args.text:
        text = re.sub(r"\s+", "", args.text.read_text(encoding="utf-8-sig"))
        require(text.startswith("一．祖脉") and text.endswith("不足月故也。"), "text bounds")
        parts = re.split(r"[一二三四五六七八九十]+．", text)[1:]
        require(len(parts) == 27, "headings")
        for r, part in zip(rows, parts):
            key = r["entry"]
            require(part.startswith("亶中" if key == "L1" else r["article"]), key)
            expanded = part.replace("大小肠", "大肠小肠")
            require(all(int(r[k]) == (k in expanded) for k in FU), key)
            require(part.count("绝") == int(r["jue_count"]), key)
            if "绝" in part:
                require(r["jue_reading"] in part, key)
            require(bool(re.search("[春夏秋冬令]", part)) == (r["season_word"] != "-"), key)
            require(bool(re.search("[水木火金]令", part)) == (key in season), key)
    print("PASS V10 27 entries, 12 with named fu, 2 seasonal, 5 jue, text checked:", bool(args.text))


if __name__ == "__main__":
    main()
