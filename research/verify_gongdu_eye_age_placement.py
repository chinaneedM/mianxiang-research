"""核对转录、旧岁次表与示意图。程序不从扫描件识字，不判断真实人像。"""
import csv
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SVG = HERE.parent / "assets/research/gongdu-sanyang-sanyin-locations-r1.svg"


def rows(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def verify(entries, index, root):
    if len(entries) != 6:
        raise ValueError("图签须有六条")
    old = [r for r in index if r["卷十三段"] == "两目"]
    if sorted(int(r["岁次"]) for r in old) != list(range(35, 41)):
        raise ValueError("旧表两目索引不全或重出")
    by_age = {int(r["岁次"]): r for r in old}
    seen = {}
    for row in entries:
        side, order = row["纸面侧"], int(row["鼻侧起次序"])
        age, name = int(row["物6蓝字"]), row["物6黑签"]
        if age not in by_age or age in seen:
            raise ValueError("蓝字重出或越界")
        position = (age - 35) // 2
        expected = "太中少"[position] + ("阳" if age % 2 else "阴")
        if (order, side) != (position + 1, "右" if age % 2 else "左"):
            raise ValueError("纸面方向或次序不合")
        if expected != name or name != row["秦校一册物18歌名"]:
            raise ValueError("图歌名不合")
        item = by_age[age]
        if item["组与名"] != row["卷十三原组"] + "组" + name:
            raise ValueError("卷十三分组不合")
        if item["本段统率名"] != row["卷十二统率"]:
            raise ValueError("卷十二统率不合")
        seen[age] = name
    labels = []
    for group in root.findall(".//{*}g"):
        if group.get("id", "").startswith("eye-"):
            age = int(group.get("id")[4:])
            text = group.find("{*}text")
            if age not in seen or text is None or text.text != f"{seen[age]} {age}":
                raise ValueError("图中文字与校表不合")
            labels.append((float(text.get("x")), age))
    if [age for x, age in sorted(labels)] != [40, 38, 36, 35, 37, 39] or len({x for x, age in labels}) != 6:
        raise ValueError("示意图左右颠倒、缺项或重叠")


if __name__ == "__main__":
    verify(rows("GONGDU-EYE-AGE-PLACEMENT-R1.csv"), rows("GONGDU-AGE-INDEX-R1.csv"), ET.parse(SVG).getroot())
    print("PASS: 6 chart labels, song, chapters 12/13 and SVG order")
