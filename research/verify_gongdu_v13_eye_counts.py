"""Collate textual lists only. Never infer missing items from a total."""
from pathlib import Path
from itertools import product
from math import comb
import csv
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
TITLES = ["目形", "目神", "目露", "神变", "转机"]
COUNTS = [14, 31, 4, 5, 20]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(key):
    with (ROOT / f"GONGDU-{key}-R1.csv").open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def structural():
    forms = read("EYE-CLAUSE-INDEX")
    eyes = read("V6-EYE-AND-LIGHT-CROSSWALK")
    entries = read("V6-SHEN-34")
    contexts = read("V11-EYE-CONTEXTS")
    require([int(r["条次"]) for r in forms] == list(range(1, 13)), "目形图说")
    ids = [f"E{i:02}" for i in range(1,15)] + [f"L{i:02}" for i in range(1,5)]
    require([r["v6_id"] for r in eyes] == ids, "目相及四露")
    require([int(r["序"]) for r in entries] == list(range(1,35)), "相神序")
    labels = [r["题"] for r in entries]
    require(labels[28:] == "蚓盘 玄明 金黄 似惧 凝注 扬威".split(), "末六条")
    situations = "安闲 劳碌 富贵 多病".split()
    topics = "神脱 神退 神定 神变 贯瞳".split()
    require([(r["境遇"], r["目次"]) for r in contexts] ==
            list(product(situations, topics)), "4 × 5")
    require(sum(r["目次"] == "神变" for r in contexts) == 4, "神变一列")
    require(sum(COUNTS) == 74 and sum(COUNTS)*5 == 370, "总数")
    require(sum(COUNTS) - COUNTS[1] + len(entries) == 77, "替换测试")
    require(comb(len(labels), 31) == 5984, "仅按条数，未加限制")
    fig = ET.parse(ROOT.parent / "assets/research/gongdu-v13-eye-counts-r1.svg")
    for i, (name, n) in enumerate(zip(TITLES, COUNTS)):
        row = fig.find(f".//*[@id='item-{i+1}']")
        require(row is not None and [e.text for e in row][:2] == [name,str(n)], name)
    print("V6: 12 / 14 / 34 / 4. V11: 4 × 5. V13: 74 × 5 = 370.")
    return labels


def verify_sources(paths, labels):
    a, b, c = ["".join(Path(p).read_text(encoding="utf-8-sig").split()) for p in paths]
    require(len(a) == len(b) == 490, "物300–301")
    require([(i,x,y) for i,(x,y) in enumerate(zip(a,b),1) if x != y] ==
            [(201,"鉴","监"), (293,"它","他"), (471,"它","他")], "见证异位")
    for text in (a, b):
        head, tail = text.split("此为精确之纲要。")
        fields = re.findall(r"。(?:观|听)(?:人之|其)(..)", head)
        require(fields == "仪表 神采 气色 声音 纹痕 筋络 骨质 血液 两眉 两目".split(), "十项")
        require(re.findall(r"即麻衣谓(.{4})是也", head) ==
                "首查其形 次查其神 再观其气 又听其声".split(), "四引")
        require("即麻衣谓" not in head.split("观人之纹痕")[1], "引语范围")
        digits = dict(zip("十四 三十一 四 五 二十".split(), [14,31,4,5,20]))
        found = re.findall(r"(..)分([一二三四五十]+)种", tail)
        require([(n,digits[v]) for n,v in found] == list(zip(TITLES, COUNTS)), "五数")
        require(tail.count("七十四种") == 2 and "三百七十种" in tail and
                "上篇业已分载" in tail, "总数与回指")
        require(re.findall(r"[一二三四五]为(....)之眼神", tail) ==
                "充足有余 浮淡不足 藏真似俗 浮假似真 易位兼并".split(), "五大种")
    simple = str.maketrans("靜發動潤靄憤剛視脫變麗盤黃懼揚", "静发动润霭愤刚视脱变丽盘黄惧扬")
    # S-518 繁体卷六作二十、三十，复合数用廿、卅。保留原编号，防止重号漏检。
    serials = (
        "一 二 三 四 五 六 七 八 九 十 "
        "十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 "
        "廿一 廿二 廿三 廿四 廿五 廿六 廿七 廿八 廿九 三十 "
        "卅一 卅二 卅三 卅四"
    ).split()
    headings = re.findall(r"([一二三四五六七八九十廿卅]+)．(..)：", c.translate(simple))
    require([number for number, _ in headings] == serials, "繁体卷六原题号")
    require([name for _, name in headings] == labels, "繁体卷六题序")
    print("490 positions, 3 variants. Ten observations, four attributions, 34 headings.")


if __name__ == "__main__":
    labels = structural()
    if len(sys.argv) == 4:
        verify_sources(sys.argv[1:], labels)
    elif len(sys.argv) != 1:
        sys.exit("expected S194-7111-7125 S559-79-81 S518-2887-123-189")
