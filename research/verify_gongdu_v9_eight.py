"""Collate eight historical sequences. No personal data or prediction rules."""
import csv
import sys
from pathlib import Path
from hashlib import sha256
from itertools import accumulate

HERE=Path(__file__).resolve().parent
PATH=HERE/"GONGDU-V9-EIGHT-SEQUENCES-R1.csv"
HEADER="series,entry,first,last,Q,F,n194,q_variants,f_gaps".split(",")
SERIES="父母 弟兄 妻妾 子女 断贵 断富 断禄 断寿".split()
COUNTS=[9,4,4,8,9,11,6,11]
Q=[5,7,9,11,13,15,17,18,20,27,29,31,33,36,38,40,42,45,47,49,51,53,55,56,58,61,63,65,67,69,71,73,74,76,81,83,85,87,89,91,93,95,96,98,100,105,107,109,111,113,115,118,120,122,124,126,128,130,131,133,135,137]
LAST=[9,16,24,34,44,53,62]
CROSS={16,24,34,44,53}
F={(27,"运"),(38,"谋"),(39,"谋")}
QV={19:"绛/绦",27:"竖/竪",32:"敛/歛+锺/钟",47:"敛/歛",48:"征/徵",
    54:"征/徵",56:"征/徵",57:"干/乾",60:"征/徵",61:"征/徵"}


def collate(paths):
    docs=[]
    for path in paths:
        rows=["".join(x.split()) for x in Path(path).read_text(encoding="utf-8-sig").splitlines() if x.strip()]
        assert len(rows)==62 and all(x.count("．")==1 for x in rows)
        docs.append(rows)
    assert len(docs)==3
    out=[]
    for i,(a,q,f) in enumerate(zip(*docs),1):
        j=sum(i>x for x in accumulate(COUNTS))
        num=i-sum(COUNTS[:j])
        assert a.startswith("一 二 三 四 五 六 七 八 九 十 十一".split()[num-1]+"．")
        p=194+sum(i>x for x in LAST)
        assert len(q)==len(a)
        swaps="+".join(x+"/"+y for x,y in zip(a,q) if x!=y) or "-"
        gaps="".join(x for x in a if x in "运谋贼诚")
        assert "".join(x for x in a if x not in "运谋贼诚")==f
        out.append(list(map(str,[SERIES[j],num,p,p+int(i in CROSS),Q[i-1],Q[i-1]+36,len(a),swaps,gaps or "-"])))
    assert [x[0:2] for x in docs[0][33].split("。") if x.startswith(("金形","水形","火形","土形"))]==["金形","水形","火形"]
    assert "木形" in docs[0][33] and "土形" not in docs[0][33]
    assert all(doc[29].count("盛世")==2 for doc in docs)
    return out,[sha256("\n".join(t).encode()).hexdigest() for t in docs]


def check(rows):
    assert [r[0] for r in rows]==[s for s,n in zip(SERIES,COUNTS) for _ in range(n)]
    assert [int(r[1]) for r in rows]==[i for n in COUNTS for i in range(1,n+1)]
    assert [int(r[4]) for r in rows]==Q and all(int(r[5])-int(r[4])==36 for r in rows)
    assert [int(r[2]) for r in rows]==[194+sum(i>x for x in LAST) for i in range(1,63)]
    assert all(int(r[3])-int(r[2])==int(i in CROSS) for i,r in enumerate(rows,1))
    assert [sum(int(r[6]) for r in part) for part in (rows[:25],rows[25:])]==[1866,2390]
    assert {i:r[7] for i,r in enumerate(rows,1) if r[7]!="-"}==QV
    assert {(i,r[8]) for i,r in enumerate(rows,1) if r[8]!="-"}==F


DIGESTS=['c3e2c170d65a69644c8056cb01477b2b6ab48cd46ce98d10dc28e7383b02a91a', '602ac4816a32ad1d51c0d25fe2e25485e72853cdd439c5ca05ac97d2348a2ac2', '801f5152b8ce413070318e8e346ee4605e8eb543edaed4ee07df5268b483bb27']
if __name__=="__main__":
    with PATH.open(encoding="utf-8",newline="") as f:
        reader=csv.reader(f)
        assert next(reader)==HEADER
        data=list(reader)
    check(data)
    if len(sys.argv)>1:
        raw,h=collate(sys.argv[1:])
        assert raw==data and h==DIGESTS
    print("PASS 62 items, 5 page breaks, 11 single-character variants, 3 gaps",
          "with three texts" if len(sys.argv)>1 else "index only")
