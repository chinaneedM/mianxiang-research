"""Check the collation index. Optional --stdin takes S-194 L6119–6175 (number TAB text)."""
import csv
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def check(test, where):
    if not test:
        raise ValueError(where)


root = Path(__file__).resolve().parent
with (root / "GONGDU-V11-EYE-CONTEXTS-R1.csv").open(encoding="utf8") as stream:
    rows = list(csv.DictReader(stream))
grid = ET.parse(root.parent / "assets/research/gongdu-v11-eye-contexts-r1.svg")
labels = {t.get("id"): t.text for t in grid.iter() if t.get("id")}
keys = [(a, b) for a in "安闲 劳碌 富贵 多病".split()
        for b in "神脱 神退 神定 神变 贯瞳".split()]
check(len(rows) == len(keys), "row count")
for i, r in enumerate(rows):
    check((r["境遇"], r["目次"]) == keys[i], ("order", i))
    check(labels.get(f"cell{i}") == r["比较词"], ("diagram", i))
    seq = {4: "有无", 9: "无无有有", 14: "—"}.get(i, "无有")
    check(r["出现次序"] == seq, ("sequence", i))
    check(all(int(r[k + "救"]) == seq.count(k) for k in "有无"), ("counts", i))
    check(r["物理页"] == (["260"]*10 + ["261"]*8 + ["261–262", "262"])[i], ("page", i))
    check(6119 <= int(r["起行"]) < int(r["止行"]) <= 6174, ("range", i))
    if i % 5:
        check(r["起行"] == rows[i-1]["止行"], ("join", i))

if sys.argv[1:] == ["--stdin"]:
    chunks, lines = [], []
    for n, line in enumerate(sys.stdin, 6119):
        index, body = line.rstrip("\n").split("\t", 1)
        check(int(index) == n, "line id")
        body = "".join(body.split())
        chunks.append(body)
        lines.extend([n]*len(body))
    check(len(chunks) == 57 and "上列四项" in chunks[-1], "input span")
    text = "".join(chunks)
    ends = list(re.finditer(r"(神脱|神退|神定|神变|贯瞳)之法也。", text))
    check(len(ends) == 20, "ending count")
    offset = 0
    for i, (r, end) in enumerate(zip(rows, ends)):
        check(end[1] == r["目次"], ("ending", i))
        opening = re.search(r"其人?[眼目](?:神忽[脱退定变]|赤缕贯瞳|忽然?贯瞳|贯瞳)。",
                            text[offset:end.end()])
        check(opening, ("opening", i))
        start = offset + opening.start()
        unit = text[start:end.end()]
        check((lines[start], lines[end.end()-1]) == (int(r["起行"]), int(r["止行"])), ("lines", i))
        check(re.findall("以(.{1,6}?)为判[断斯]吉凶之标准", unit) == [r["比较词"]], ("word", i))
        check(("".join(re.findall("([有无])救", unit)) or "—") == r["出现次序"], ("word order", i))
        if i == 14:
            check("横穿瞳人" in unit and "直穿瞳人" in unit and "受伤残废" in unit, "exception")
        offset = end.end()
    print("S-194 text: 20 units matched")
else:
    check(not sys.argv[1:], "use --stdin for text comparison")
print("Index and figure: 4 x 5, 19 paired units, 20 occurrences per term")
