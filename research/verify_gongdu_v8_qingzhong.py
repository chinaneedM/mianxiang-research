"""Check the historical index. Pass four 66-line UTF-8 files to repeat the text comparison."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "GONGDU-V8-QINGZHONG-66-R1.csv"
COLS = "no,group,slot,topic,first,last,line524,heading,summary,chars194,mou,zei,diff524".split(",")
ENDS = [4,7,10,13,16,19,22]
TOPICS = "地位资格 才智 性情 行事 决断 环境 器量".split()
COLORS = ["黄紫二气色","黑赤红惨之气色","滑腻躁晦之气色"]
STARTS = [8,18,27,37,46,53,61,66]
CROSS = {18,27,37,46,61}
LINES = [92,94,95,97,99,101,103,105,106,108,110,112,114,116,117,119,121,123,125,
         127,128,130,132,134,136,137,139,141,143,145,146,148,150,152,154,156,157,
         159,161,163,165,167,168,170,172,174,176,177,179,181,183,185,186,188,190,
         192,194,195,197,199,201,203,204,206,208,210]
DIFF = {12:"敛/歛",20:"宁/甯",32:"熏/薰",46:"复/覆",53:"复/覆",63:"迭/叠"}


def index_row(n, raw, web):
    g, j = divmod(n-1,22)
    page = 183+sum(n>last for last in STARTS)
    topic = TOPICS[next(k for k,b in enumerate(ENDS) if j<b)]
    assert len(raw)==len(web)
    delta = "+".join(a+"/"+b for a,b in zip(raw,web) if a!=b) or "-"
    assert ("不同" in raw) == ("各异" in raw)
    tail = raw.split("不同")[0].split("。")[-1] if "不同" in raw else ""
    if tail:
        assert topic in tail
    return list(map(str,[n,g+1,j+1,topic,page,page+int(n in CROSS),LINES[n-1],
                         raw.split("．")[1].split("。")[0],tail[:2] or "-",
                         len(raw),raw.count("谋"),raw.count("贼"),delta]))


def read_sources(paths):
    docs = []
    for p in paths:
        txt = ["".join(s.split()) for s in Path(p).read_text(encoding="utf-8-sig").splitlines() if s.strip()]
        assert len(txt)==66 and all(t.count("．")==1 for t in txt)
        docs.append(txt)
    a,b,c,d = docs
    assert [s.replace("谋","").replace("贼","") for s in a] == c == d
    assert all("运" not in s and "诚" not in s for s in a)
    assert [len("".join(t)) for t in docs] == [5651,5651,5631,5631]
    result = [index_row(n,x,y) for n,(x,y) in enumerate(zip(a,b),1)]
    hashes = [sha256("".join(t).encode()).hexdigest() for t in docs]
    return result, hashes


def check(rows):
    assert len(rows)==66
    for n,r in enumerate(rows,1):
        assert len(r)==len(COLS)
        g,j = divmod(n-1,22)
        assert list(map(int,r[:3]))==[n,g+1,j+1]
        assert r[3] == TOPICS[next(k for k,v in enumerate(ENDS) if j<v)]
        assert int(r[4])==183+sum(n>s for s in STARTS)
        assert int(r[5])-int(r[4])==int(n in CROSS)
        assert int(r[6])==LINES[n-1]
        assert r[7]=={34:"黑赤红掺之气色",40:"黑色红惨之气色",50:"滑腻澡晦之气色"}.get(n,COLORS[g])
        assert r[8]=={16:"此决",22:"比为",57:"比为"}.get(n,"此为" if j+1 in ENDS else "-")
        assert int(r[9])>0 and int(r[10])>=0 and int(r[11])>=0
        assert r[12]==DIFF.get(n,"-")
    assert [sum(int(r[k]) for r in rows) for k in [9,10,11]]==[5651,19,1]
    assert {i for i,r in enumerate(rows,1) if int(r[11])}=={25}
    assert {i:int(r[10]) for i,r in enumerate(rows,1) if int(r[10])>1}=={17:2,40:4,58:2}
    assert [i for i,r in enumerate(rows,1) if int(r[10])] == [5,6,8,9,11,12,16,17,19,20,38,40,52,58]


DIGESTS = ['46b0c9342980257e46d35347f24d03a30b9c709ed0c97627255c97f8ed058d76', '27eb58723c7cc66526af86d1570d695e01f53605943c13b9e5f62b1d61839255', '270a55d5bdd4e173fdd54cee0fd69b843b2f67f6485ad20cba56a2699f13f916', '270a55d5bdd4e173fdd54cee0fd69b843b2f67f6485ad20cba56a2699f13f916']


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths",nargs="*")
    args = parser.parse_args()
    with INDEX.open(encoding="utf-8",newline="") as f:
        it=csv.reader(f)
        assert next(it)==COLS
        saved=list(it)
    check(saved)
    if args.paths:
        assert len(args.paths)==4
        rows,digests=read_sources(args.paths)
        assert rows==saved and digests==DIGESTS
    print("PASS 3 x 22, 21 endings, 5 page breaks, 20 gaps in 15 entries",
          "with four source texts" if args.paths else "index only")
