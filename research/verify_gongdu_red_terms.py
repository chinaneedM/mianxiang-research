"""Compare named examples only. Source inputs are optional local extracts."""
from pathlib import Path
import csv
import re
import sys

HERE = Path(__file__).resolve().parent
STATES = "浮沉定"
V8 = ["青腻滑黄黯","红赤燥绛紫","白惨黑枯"]
V13 = ["红紫赤躁绛"] * 3
TRAD = str.maketrans("红腻黄绛紫惨无", "紅膩黃絳紫慘無")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def expected(i):
    series = (V8 if i % 2 == 0 else V13).copy()
    if i == 6:
        series[0] = series[0].replace("腻","")
    if i >= 6:
        series[1] = series[1].replace("紫","")
    rows = ["／".join(c+s for c in colors) for s,colors in zip(STATES,series)]
    fields = ["无此色" if i >= 6 else "无比色"] * 2 + rows
    if i in (4,5):
        return [s.translate(TRAD) for s in fields]
    alt = ["绛","绦","絳","降"][i//2]
    return [s.replace("绛",alt) for s in fields]


def extract(raw, vol):
    text = "".join(raw.split())
    negatives = re.findall(r"[远遠]看有此色[。，,]近看([无無].色)", text)
    negatives += re.findall(r"[远遠]看([无無].色)[。，,]近看有此色", text)
    require(len(negatives) == 2, "远近否定句")
    ending = r"[远遠]看有此色[。，,]近看有此色" if vol == "8" else r"[远遠]近看之[。，,]均有此色"
    require(len(re.findall(ending,text)) == 1, "定色")
    blocks = text.split("故有")[1:]
    require(len(blocks) == 3, "例词段数")
    terms = []
    for block, state in zip(blocks, STATES):
        if vol == "8":
            line = re.split("其[它他]",block,1)[0]
            line = re.sub(r"之色[。，,]", "", line)
        else:
            line = block.split("之各色",1)[0]
        pairs = re.findall("." + state, line)
        require(line == "".join(pairs), "未解析的例词")
        terms.append("／".join(pairs))
    return [str(len(text)), *negatives, *terms]


def main(paths):
    with (HERE / "GONGDU-V8-V13-RED-TERMS-R1.csv").open(encoding="utf-8") as stream:
        header, *rows = csv.reader(stream)
    require(len(header) == 9 and len(rows) == 8 and len(paths) in (0,8), "八行或八段")
    lengths = [836,243]*3 + [826,241]
    for i,row in enumerate(rows):
        require(row[1] == ("8","13")[i%2] and row[3:] == [str(lengths[i]),*expected(i)], row[:3])
        if paths:
            require(extract(Path(paths[i]).read_text(encoding="utf-8-sig"),row[1]) == row[3:], row[:3])
    results = []
    for i in range(0,8,2):
        a,b = [set("／".join(row[6:]).split("／")) for row in rows[i:i+2]]
        literal = a | b
        alias = {t.replace("枯定","慘定" if i == 4 else "惨定") for t in literal}
        trial = {t.replace("躁沉","燥沉") for t in alias}
        results.append((len(a),len(b),len(a&b),len(literal),len(alias),len(trial)))
    require(results == [(14,15,4,25,24,23)]*3 + [(12,14,3,23,22,21)], results)
    print("V8, V13, common, union, alias, trial:", results, "sources" if paths else "table")


if __name__ == "__main__":
    main(sys.argv[1:])
