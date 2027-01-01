"""Review 45 matched sections of vol XI. --stdin accepts two line numbers then two text columns."""
import csv
import re
import sys
from hashlib import sha256
from collections import defaultdict
from pathlib import Path

base = Path(__file__).resolve().parent
path = base/"GONGDU-V11-SCRIPT-COMPARISON-R1.csv"
fields = "line202 line853 group length han unequal matched new conflict digest202 digest853".split()

def han(c):
    return "\u4e00"<=c<="\u9fff"

def collate(lines):
    pairs=[]
    for line in lines:
        i,j,a,b = line.rstrip("\n").split("\t")
        a,b = ("".join(s.split()) for s in (a,b))
        assert len(a)==len(b)
        assert all((han(c) and han(d)) or c==d for c,d in zip(a,b))
        pairs.append((int(i),int(j),a,b))
    assert len(pairs)==45 and [x[0] for x in pairs]==sorted(set(x[0] for x in pairs))
    ref=defaultdict(set)
    whole=defaultdict(set)
    reverse=defaultdict(set)
    for i,j,a,b in pairs:
        for c,d in zip(a,b):
            if not han(c):continue
            whole[d].add(c)
            if i>=67:
                ref[d].add(c)
                reverse[c].add(d)
    assert all(len(x)==1 for x in ref.values())
    assert {c for c,v in reverse.items() if len(v)>1}==set("云升欲碍梁")
    assert {k:v for k,v in whole.items() if len(v)>1}=={"徵":set("徵征")}
    out=[]
    exceptions=[]
    for i,j,a,b in pairs:
        group = "reference" if i>=67 else "test"
        matches=unseen=conflicts=0
        if i<67:
            for n,(c,d) in enumerate(zip(a,b),1):
                if not han(c): continue
                if d not in ref:unseen+=1
                elif c in ref[d]:matches+=1
                else:
                    conflicts+=1
                    exceptions.append((i,j,n,c,d))
        hs=[sha256(s.encode()).hexdigest() for s in [a,b]]
        out.append(list(map(str,[i,j,group,len(a),sum(map(han,a)),sum(c!=d for c,d in zip(a,b)),
                                matches,unseen,conflicts,*hs])))
    assert exceptions==[(56,112,94,"征","徵")]
    return out

def verify():
    with path.open(encoding="utf8") as f:
        header,*rows=csv.reader(f)
    assert header==fields and len(rows)==45
    assert [r[2] for r in rows]==["test"]*33+["reference"]*12
    assert len(set(r[1] for r in rows))==45
    with (base/"GONGDU-V11-THREE-ENTRIES-R1.csv").open(encoding="utf8") as f:
        old = [r["digest"] for r in csv.DictReader(f) if r["source"]=="202"]
    assert old==[r[9] for r in rows[-12:]]
    for r in rows:
        assert all(len(bytes.fromhex(x))==32 for x in r[9:])
        assert int(r[5])<=int(r[4])<=int(r[3])
        assert sum(map(int,r[6:9]))==(int(r[4]) if r[2]=="test" else 0)
    assert [sum(int(r[i]) for r in rows) for i in (3,4,5)]==[9786,8470,2427]
    assert [sum(int(r[i]) for r in rows[33:]) for i in (3,4,5)]==[2617,2262,647]
    assert [(r[0],r[1]) for r in rows if r[8]!="0"]==[("56","112")]
    assert [sum(int(r[i]) for r in rows) for i in (6,7,8)]==[4882,1325,1]
    if sys.argv[1:]==["--stdin"]:
        assert collate(sys.stdin)==rows
    else:assert not sys.argv[1:]
    print("PASS: 45 units, earlier 33 matched / unseen / conflict",
          [sum(int(r[i]) for r in rows) for i in (6,7,8)])

if __name__=="__main__":
    verify()
