"""Check the historical readings and rival summaries in note 165."""
import csv
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parent
DATA = BASE / "GONGDU-VOICE-FORM-CLOSINGS-R1.csv"
FIG = BASE.parent / "assets/research/gongdu-voice-form-closings-r1.svg"
CYCLE = "木火土金水"
ORDER = (0, 1, 3, 2, 4)  # column order in the figure
LABELS = ("同", "音生形", "形克音", "音克形", "形生音")


def verify(data=DATA, fig=FIG):
    with data.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == "条序 总列 小题 承句 五音字 音行 段次 形行 段页 结语页 结语".split()
        rows = list(reader)
    assert len(rows) == 50
    names = "清秀 明了 刚燥 韵长 沉迟 撕破 带煞 不聚 浊杂 气短".split()
    forms = "木火金水土 金水火土木 火土水木金 水木土金火 土金木火水 木火水土金 金水火土木 水木土金火 土金木火水 火土水木金".split()
    degrees = [
        "多 尤多 最少 多 最少", "多 尤多 最少 最多 少", "多 尤多 最少 最多 少",
        "多 尤多 最少 多 少", "多 尤多 少 多 少", "少 多 最多 次 最少",
        "少 尤多 最少 最多 次", "少 最多 最少 最多 次", "少 多 最少 最多 次",
        "少 多 最少 多 次",
    ]
    pages = [278]*5 + [279]*13 + [280]*12 + [281]*14 + [282]*6
    ns = "{http://www.w3.org/2000/svg}"
    xml = ET.parse(fig)
    assert "唯有形克音一列" in xml.findtext(ns + "desc", "")
    tags = [t for t in xml.iter(ns + "text") if t.get("id")]
    labels = {t.get("id"): t.text for t in tags}
    assert len(labels) == len(tags) == 65
    assert any("只有「形克音」一列由得转减" in (t.text or "") for t in xml.iter(ns + "text"))
    assert [labels[f"relation-{k}"] for k in ORDER] == list(LABELS)
    hits = Counter()
    by_relation = Counter()
    for i, row in enumerate(rows):
        a, b = divmod(i, 5)
        name = names[a]
        tone, voice = "角商征羽宫角商羽宫征"[a], "木金火水土木金水土火"[a]
        form = forms[a][b]
        p = str(pages[i])
        span = {30: "280–281", 44: "281–282"}.get(i, p)
        assert row[:-1] == [str(a+1), name, "刚澡" if a == 2 else name,
                            "嘶破" if a == 5 else name, tone, voice,
                            str(b+1), form, span, p], (a+1, b+1)
        degree = degrees[a].split()[b]
        gain = "得" in row[-1]
        intro = "比为" if i in (35, 44, 46) else "此" if i < 3 or i == 38 else "此为"
        ending = ("得" if gain else "减少") + ("分故" if i == 38 else "分数")
        assert row[-1] == intro + ending + "之" + degree + "也。", (a+1, b+1)
        offset = (CYCLE.index(form) - CYCLE.index(voice)) % 5
        by_relation[offset, gain] += 1
        for key, k in (("forward", offset), ("reverse", (-offset) % 5)):
            hits[key] += gain == (k in (0, 1) or (a < 5 and k == 3))
        hits["ordinal"] += gain == (b < (3 if a < 5 else 2))
        assert labels[f"row-{a+1}"] == f"{name} · {tone}{voice}"
        assert labels[f"cell-{a+1}-{offset}"] == form + "  " + ("得" if gain else "减") + "·" + degree
    assert hits == {"forward": 50, "reverse": 20, "ordinal": 50}
    assert [by_relation[k, True] for k in ORDER] == [10, 10, 5, 0, 0]
    assert [by_relation[k, False] for k in ORDER] == [0, 0, 5, 10, 10]
    assert sum(max(by_relation[k, g] for g in (True, False)) for k in ORDER) == 45
    return rows


if __name__ == "__main__":
    print(f"PASS: {len(verify())} voice/form closings, rival readings and SVG.")
