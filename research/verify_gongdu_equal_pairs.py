"""Cross-check the two lists, the 35-entry register and the figure. No person data."""
import csv
from collections import Counter
from itertools import permutations
from pathlib import Path
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent

def table(stem):
    with (root / ("GONGDU-" + stem + "-R1.csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

a = table("V11-HALVES")
b = table("V13-HALVES")
prior = [r for r in table("FORM-COMBINATION-STRUCTURE") if r["group"] == "equal"]
assert len(a) == 20 and len(b) == len(prior) == 10
svg = ET.parse(root.parent / "assets/research/gongdu-equal-pairs-r1.svg")
labels = {e.get("id"): e.text for e in svg.iter() if e.get("id")}

order = "木水金土火"
seconds = ("金火水土", "木火金土", "木水火土", "木水金火", "木水金土")
possible = {"".join(p) for p in permutations(order, 2)}
assert {r["索引配对"] for r in a} == possible
variants = {"木火":"木人各半", "木土":"本土各半", "水土":"未见",
            "土水":"上水各半", "土火":"上火各半", "火金":"火金各半"}
for i, r in enumerate(a):
    g, q = divmod(i, 4)
    k = r["索引配对"]
    assert k == order[g] + seconds[g][q]
    assert (r["组"], r["组内序"], r["物页"]) == (k[0], str(q+1), str(268+g//2))
    assert labels["a"+k] == r["排印词"] == k + ("各牛" if k == "火金" else "各半")
    assert labels["b"+k] == r["S824录文"] == variants.get(k, r["排印词"])
assert sum(r["排印词"] == r["S824录文"] for r in a) == 14

attributes = dict(zip(order, ["清贵","大贵","权贵","富丰","劳贵"]))
occurrences = Counter()
for i, (r, old) in enumerate(zip(b, prior), 26):
    n, pair = r["条"], r["配对"]
    assert n == old["clause"] == str(i)
    assert old["physical_start"] == r["物页"] == old["physical_end"]
    assert old["first"] + old["second"] == pair
    slots = [v["索引配对"] for v in a if v["卷十三条"] == n]
    assert sorted(slots) == sorted([pair, pair[::-1]])
    assert r["无主客之分"] == "是"
    assert r["相争主语"] == ("两局" if i == 26 else "两形" if i in (27,28) else pair)
    assert r["各半之后"] == {28:"而成局",30:"而为用"}.get(i, "而为局")
    assert labels["c"+n] == pair + "各半" + r["各半之后"]
    assert (r["前项"], r["后项"]) == tuple(attributes[c] for c in pair)
    occurrences.update(pair)
assert occurrences == Counter({c:4 for c in order})
assert [r["条"] for r in b if r["末段检索词"] == "客凌其主"] == ["31"]
print("Verified 20 positions, 10 pairings, 50 SVG labels and 5 x 4 attributions")
