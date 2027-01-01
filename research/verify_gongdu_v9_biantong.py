"""Formal coverage of 18 written premises. No consequents, scores or individual data."""
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
import csv

NAMES = ("形质","精神","气色","声音")
SLOTS = frozenset(NAMES)


def validate(rows):
    assert [int(r["条次"]) for r in rows]==list(range(1,19))
    assert [int(r["Q"]) for r in rows]==[144,146,148,150,152,153,155,157,159,161,163,164,166,168,170,172,174,175]
    assert all(int(r["F"])-int(r["Q"])==36 for r in rows)
    assert sum(int(r["码位"]) for r in rows)==1360
    pairs=[]
    for n,r in enumerate(rows,1):
        assert int(r["首"])==(201 if n<=9 else 202)
        assert int(r["末"])==(201 if n<=8 else 202 if n<=17 else 203)
        p,q=(r[k].split("与") for k in ("有余原序","不足原序"))
        a,b=map(frozenset,(p,q))
        assert not a & b and a|b<=SLOTS
        assert len(a)==len(b)==len(p)==len(q)==(1 if n<=12 else 2)
        assert r["四栏"]=="".join("余" if t in a else "欠" if t in b else "缺" for t in NAMES)
        pairs.append((a,b))
    single=lambda x:frozenset([x])
    assert pairs[:12]==[(single(a),single(b)) for a,b in permutations(NAMES,2)]
    assert pairs[12:]==[(frozenset(a),SLOTS.difference(a)) for a in combinations(NAMES,2)]
    assert [r["不足原序"] for r in rows[12:]]==[
        "声音与气色","声音与精神","气色与精神","形质与声音","形质与气色","形质与精神"]
    assert all((b,a) in pairs for a,b in pairs)
    return pairs


def compare_141(rows):
    """Independently compare page spans and original order to the earlier 31-row file."""
    path=Path(__file__).with_name("GONGDU-FOUR-FACTOR-PAIR-PASSAGES-R1.csv")
    with path.open(encoding="utf-8",newline="") as f:
        old=[r for r in csv.DictReader(f) if r["记录"].startswith("V9-")]
    assert len(old)==len(rows)==18
    char=dict(zip(NAMES,"形神色声"))
    for n,(r,o) in enumerate(zip(rows,old),1):
        assert o["记录"]==f"V9-{n:02d}" and int(o["篇内定位"])==n
        page=r["首"] if r["首"]==r["末"] else r["首"]+"–"+r["末"]
        assert page==o["物理页"] and o["句式"]=="有余与不足"
        for new,prev in [("有余原序","第一组原序"),("不足原序","第二组原序")]:
            assert "".join(char[x] for x in r[new].split("与"))==o[prev]


def census(pairs, alphabet):
    counts=Counter()
    overlaps=[]
    for state in product(alphabet,repeat=4):
        positive=frozenset(k for k,v in zip(NAMES,state) if v==1)
        negative=frozenset(k for k,v in zip(NAMES,state) if v==-1)
        matched=[n for n,(p,m) in enumerate(pairs,1) if p<=positive and m<=negative]
        assert len(matched)==len(positive)*len(negative)+int(len(positive)==len(negative)==2)
        counts[len(matched)]+=1
        if len(matched)==5:
            overlaps.append(matched)
    assert sorted(overlaps)==[[1,2,11,12,15],[1,3,8,9,14],[2,3,5,6,13],
                              [4,5,10,12,17],[4,6,7,9,16],[7,8,10,11,18]]
    return counts


if __name__=="__main__":
    src=Path(__file__).with_name("GONGDU-V9-BIANTONG-18-R1.csv")
    with src.open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    pairs=validate(rows)
    compare_141(rows)
    binary=census(pairs,(-1,1))
    ternary=census(pairs,(-1,0,1))
    assert binary=={0:2,3:8,5:6}
    assert ternary=={0:31,1:12,2:24,3:8,5:6}
    print("PASS 18 rows match note 141, 12 oriented pairs and 6 complements. Match-count histograms:",dict(binary),dict(ternary))
