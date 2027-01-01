"""Offline integrity checks for the two textual indexes. No prediction or OCR."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(None in row or not all(row.values()) for row in rows):
        raise ValueError(name)
    return rows


def require(test, detail):
    if not test:
        raise ValueError(detail)


def check_xiyi(rows):
    require([r["group"] for r in rows] == list(map(str, range(1, 25))), "group ids")
    counts = Counter()
    for i, row in enumerate(rows, 1):
        page = 92 + (i - 1) // 5
        span = tuple(int(row[k]) for k in ("red_page", "black_start", "black_end"))
        require(span == (page, page + (i in (10, 15)), page + (i in (10, 15, 24))), span)
        section = "A" if i < 9 else "B" if i < 15 else "B+C" if i == 15 else "C"
        require(row["S713_section"] == section, i)
        how, know = int(row["how"]), int(row["how_know"])
        require((how, know) == {15:(2,0),16:(2,0),17:(4,0),18:(4,0),19:(0,6)}.get(i,(0,0)), i)
        counts.update({"如何":how, "何知":know})
    require(rows[14]["lines"] == "31+8", "split at jun/zi")
    return dict(counts)


def check_liuzhuang(rows, old):
    ids = [f"L{i:02d}" for i in range(1, 46)]
    require([r["group"] for r in rows] == [r["编号"] for r in old] == ids, "L ids")
    tokens = {}
    for r, source in zip(rows, old):
        key = r["group"]
        require(r["gloss_page"] == source["批语页"], key)
        tokens[key] = [] if r["markers"] == "-" else r["markers"].split("|")
    counts = Counter(t for group in tokens.values() for t in group)
    expected = dict(耶=13, 乎=10, 或=21, 不合法=4, 合法=4, 不验=3, 验=10, 不确=3,
                    半数=3, 北方=4, 北力=1, 明时=1, 永乐=1, 盛世=1, 乱世=1, 寒暑=1)
    require(counts == expected, counts)

    def groups(*terms):
        return {k for k,v in tokens.items() if set(terms).intersection(v)}

    tags = {r["编号"] for r in old if "地域" in r["检索词"].split("|")}
    require(tags == groups("北方", "北力") == {"L14","L15","L18","L24","L40"}, tags)
    require(groups("北力") == groups("永乐") == {"L40"}, "retain li")
    require(groups("明时") == {"L15"} and groups("盛世") == groups("乱世") == {"L04"}, "time")
    questions, alternatives = groups("耶","乎"), groups("或")
    require(questions - alternatives == {"L18","L34"}, "questions")
    require(alternatives - questions == {"L19","L24","L25","L32"}, "alternatives")
    require(len(questions & alternatives) == 10, "intersection")
    require(groups("不合法","不确","不验") & groups("合法","验") == {"L06"}, "mixed")
    require(groups("半数") == {"L27","L44"}, "halves")
    return (len(questions), len(alternatives), len(tags), sum(bool(v) for v in tokens.values()))


if __name__ == "__main__":
    print("Xiyi 24", check_xiyi(table("GONGDU-V5-XIYI-LAYERS-R1.csv")))
    print("Liuzhuang 45 (question, alternative, tagged region, any marker)",
          check_liuzhuang(table("GONGDU-V5-LIUZHUANG-GLOSS-MARKERS-R1.csv"),
                          table("GONGDU-LIUZHUANG-RED-GROUPS-R1.csv")))
