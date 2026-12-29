"""Check the concordance against recorded page breaks. Queries return text only."""
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

FILE = Path(__file__).with_name("GONGDU-LIUZHUANG-RED-GROUPS-R1.csv")
FIELDS = "编号 红字页 批语页 题眼简记 光绪款二册 秦校本 大达本 旧本对读 陈本分层 检索词".split()
TAGS = set("拆分 拟改 改释 承认 加件 范围 分判 换位 并项 换词 地域 空缺 未量 回指 移序".split())


def check(rows):
    def require(ok, detail):
        if not ok:
            raise ValueError(detail)

    def series(key, runs):
        expected = [str(value) for value, count in runs for _ in range(count)]
        require([r[key] for r in rows] == expected, key)

    require([r["编号"] for r in rows] == [f"L{i:02d}" for i in range(1, 46)], "group order")
    series("红字页", [(97, 8), (98, 8), (99, 8), (100, 9), (101, 8), (102, 4)])
    series("光绪款二册", [(45, 14), ("45–46", 1), (46, 14), (47, 12), (48, 4)])
    series("秦校本", [(142, 12), ("142–143", 1), (143, 9), (144, 7),
                   ("144–145", 1), (145, 10), (146, 1), (147, 4)])
    series("大达本", [(70, 17), ("70–71", 1), (71, 22), ("71–72", 1), (72, 4)])
    moved = {"L08": "98", "L16": "98–99", "L33": "101", "L41": "102"}
    seen = set()
    for r in rows:
        k = r["编号"]
        require(list(r) == FIELDS and all(v and v == v.strip() for v in r.values()), k)
        require(r["批语页"] == moved.get(k, r["红字页"]), k + " 批语页")
        tags = r["检索词"].split("|")
        require(set(tags) <= TAGS and len(tags) == len(set(tags)), k + " tags")
        require(r["题眼简记"] not in seen, k + " repeated cue")
        seen.add(r["题眼简记"])
    # These are three different columns, even when the subject appears to be the same.
    for i, cue, old, comment in [
        (8, "须黄", "髮黄", "须黄"),
        (12, "沙皮", "破家", "上条黑字末"),
        (15, "须偏斜", "偏左", "时代"),
        (20, "嘴后空", "四件", "不补"),
        (21, "眼黑", "十无一大", "神黑，疑作神浮"),
        (24, "落须", "落鬚", "主寿已见秦本"),
        (25, "坑陷", "唇再紫", "坑陷"),
        (34, "面黑身白", "俱贱", "前贵后贱"),
        (37, "肥人血白", "红白", "疑血作面"),
        (38, "腰阔", "间插腰阔", "腰阔移末"),
        (39, "干润", "闊", "不复述一二年"),
        (41, "眉尾", "眉间", "不尽合"),
        (43, "声忽断", "乾韻", "眼神"),
        (44, "顶发落", "中年", "未见中年"),
    ]:
        row = rows[i-1]
        for field, fragment in zip(("题眼简记", "旧本对读", "陈本分层"), (cue, old, comment)):
            require(fragment in row[field], f"L{i:02d} {field}")
    return rows


def check_figure(root):
    """Compare both sets of conditions in each row of the L39 reading diagram."""
    expected = [
        ["扫叶山房", "S-385   二册 93", "四肢", "乾", "一年", "四肢", "潤", "二年"],
        ["秦慎安校本", "S-189   145", "四肢", "乾", "一年", "四肢", "闊", "二年"],
        ["大达本", "S-102   71", "四肢", "乾枯", "一年", "四肢", "潤", "一年"],
        ["陈本 · 红字诀文", "S-001   101", "四肢", "干", "一年", "四肢", "润", "二年"],
        ["陈本 · 黑字批语", "S-001   101", "手足", "干枯", "未列", "手足", "润泽", "未列"],
    ]
    svg = "{http://www.w3.org/2000/svg}"
    groups = root.findall(svg + "g")
    if [group.get("id") for group in groups] != [f"w{i}" for i in range(1, 6)]:
        raise ValueError("L39 missing or reordered witness")
    for group, target in zip(groups, expected):
        if [t.text for t in group.findall(svg + "text")] != target:
            raise ValueError("L39 " + group.get("id"))


def verify():
    chart = FILE.parent.parent / "assets/research/liuzhuang-limbs-text-and-time-r1.svg"
    check_figure(ET.parse(chart).getroot())
    with FILE.open(encoding="utf-8", newline="") as f:
        return check(list(csv.DictReader(f)))


if __name__ == "__main__":
    data = verify()
    if len(sys.argv) == 1:
        print(f"PASS: {len(data)} groups and page spans in four witnesses.")
    else:
        matches = [r for r in data if all(
            any(term in cell for cell in r.values()) for term in sys.argv[1:])]
        print("\t".join(FIELDS))
        for row in matches:
            print("\t".join(row.values()))
        if not matches:
            raise SystemExit(1)
