"""Validate the two-guest spelling order. No weight or role is inferred."""
import csv
from itertools import combinations, permutations
from pathlib import Path
from collections import Counter

def read(stem):
    path = Path(__file__).with_name("GONGDU-" + stem + "-R1.csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def possible_orders(alphabet, pairs):
    return {"".join(p) for p in permutations(alphabet)
            if all(p.index(a) < p.index(b) for a,b in pairs)}

rows = read("V11-TWO-GUESTS")
prior = {r["条"]:r["配对"] for r in read("V13-HALVES")}
forms = "木金水火土"
assert len(rows) == 12
for r in rows:
    pair = r["卷十一二客原序"]
    ref = prior[r["卷十三各半条号"]]
    assert r["条首二形"] == ref and sorted(pair) == sorted(ref)
    assert r["两处字序"] == ("同" if pair == ref else "反")
assert [(r["主形"],r["段内序"]) for r in rows if r["两处字序"] == "反"] == [("木","6"),("金","5")]
pairs = [r["卷十一二客原序"] for r in rows]
assert pairs[:6] == "金火 金土 金水 水土 水火 火土".split()
assert pairs[6:] == "木火 木水 木土 水土 火土 水火".split()
for host in "木金":
    these = [r for r in rows if r["主形"] == host]
    assert [int(r["段内序"]) for r in these] == list(range(1,7))
    available = forms.replace(host, "")
    g = [r["卷十一二客原序"] for r in these]
    assert {frozenset(k) for k in g} == {frozenset(p) for p in combinations(available,2)}
    assert possible_orders(available, g) == {available}
    # The printed list is not the lexicographic enumeration of its implied order.
    assert g != ["".join(p) for p in combinations(available,2)]
assert Counter(pairs) == Counter("金火 金土 金水 水土 水火 火土 木火 木水 木土 水土 火土 水火".split())
assert len(set(pairs)) == 9
assert possible_orders(forms, pairs) == {"木金水火土","金木水火土"}
assert possible_orders(forms, list(prior.values())) == {"木金水土火"}
assert not possible_orders(forms, pairs+list(prior.values()))
assert possible_orders(forms, pairs+["木金"]) == {"木金水火土"}
assert possible_orders(forms, pairs+["金木"]) == {"金木水火土"}
print("12 guest pairs, 9 distinct spellings, 2 compatible orders, no joint order with the 10 equal pairs")
