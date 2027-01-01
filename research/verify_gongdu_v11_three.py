"""Gongdu 665–666. Optional stdin rows: source, H number (1..12), entry including title."""
import csv
import difflib
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
prefix = "GONGDU-V11-THREE-"
layers = ("194", "202", "824")
labels = "一 二 三 四 五 六 七 八 九 十 十一 十二".split()
keys = ["H%02d" % i for i in range(1,13)]
V = ["key","start194","start202","start824","v194","v202","v824"]
D = ["key","source","whole","han","digest","signals"]
signal = re.compile("最轻则|其轻者|某经者|轻则|重则|忽轻|均轻|皆轻|不至危|不至死|无死厄|尚不死|不死|不危|莫救|有救|有治")

def comparison(lines):
    originals, han, totals, diff = {}, {}, [], []
    for line in lines:
        src, n, raw = line.rstrip("\n").split("\t",2)
        n = int(n)
        assert src in layers and 1 <= n <= 12
        k = keys[n-1]
        assert (src,k) not in originals
        text = re.sub(r"\s","",raw)
        start = labels[n-1]+"．" if src!="824" else str(n)+{10:"",11:"，"}.get(n,".")
        assert text.startswith(start)
        originals[src,k] = text
        body = re.sub(r"[^\u4e00-\u9fff]","",text[len(start):])
        han[src,k] = body
        totals.append([k,src,str(len(text)),str(len(body)),hashlib.sha256(text.encode()).hexdigest(),
                       "|".join(signal.findall(body)) or "-"])
    assert len(originals)==36
    for k in keys:
        a,c,b = [han[s,k] for s in layers]
        assert len(a)==len(c)
        assert len(originals["194",k])==len(originals["202",k])
        assert re.sub("[\u4e00-\u9fff]","X", originals["194",k]) == re.sub("[\u4e00-\u9fff]","X", originals["202",k])
        # First compare A with B. Split aligned runs at any A/C difference.
        for op,x,y,z,w in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if op!="equal":
                diff.append([k,str(x+1),str(x+1),str(z+1),a[x:y] or "-",c[x:y] or "-",b[z:w] or "-"])
            else:
                for j in range(x,y):
                    if a[j]!=c[j]:
                        q = z+j-x
                        diff.append([k,str(j+1),str(j+1),str(q+1),a[j],c[j],b[q]])
    for src in layers:
        x = originals[src,"H11"]
        assert x.count("筋络斜插")==2 and x.count("凡露筋痕者")==1
        assert "四时皆不吉" in x and "均无死厄" in x
        assert ("为倍凶，重则" if src=="824" else "为倍。凶重则") in x
        assert "其轻者" in originals[src,"H10"]
        assert "见惊险而不危" in originals[src,"H12"]
    return sorted(totals), diff

def load(kind, fields):
    with (ROOT/(prefix+kind+"-R1.csv")).open(encoding="utf8") as f:
        header, *rows = csv.reader(f)
    assert header==fields and all(len(r)==len(fields) for r in rows)
    return rows

def verify():
    totals = load("ENTRIES",D)
    diff = load("READINGS",V)
    assert [(r[0],r[1]) for r in totals] == [(k,s) for k in keys for s in layers]
    assert [sum(int(r[2]) for r in totals if r[1]==s) for s in layers] == [2617,2617,2608]
    assert len(set(r[4] for r in totals))==29
    assert all(re.fullmatch(r"[0-9a-f]{64}",r[4]) for r in totals)
    assert [r[4]==t[4] for r,t in zip(totals[::3],totals[1::3])] == [
        k not in ("H02","H05","H06","H10","H11") for k in keys]
    assert [(r[0],r[4],r[5]) for r in diff if r[4]!=r[5]] == [
        ("H02","征","徵"),("H02","它","他"),("H05","它","他"),("H06","它","他"),
        ("H10","它","他"),("H11","癈","废"),("H11","迭","叠")]
    for k in keys:
        a,c,b=[r for r in totals if r[0]==k]
        expected = b[5].replace("其轻者","某经者") if k=="H12" else b[5]
        assert a[5]==c[5]==expected
        delta=0
        last=0
        for row in (r for r in diff if r[0]==k):
            i,j,q=map(int,row[1:4])
            av,cv,bv=[s.replace("-","") for s in row[4:]]
            assert i==j and i>last and q==i+delta and len(av)==len(cv)
            assert i+len(av)-1<=int(a[3]) and q+len(bv)-1<=int(b[3])
            last=i+len(av)-1
            delta+=len(bv)-len(av)
        assert int(a[3])==int(c[3])==int(b[3])-delta
    assert [r[4:] for r in diff if r[0]=="H12"] == [
        ["胱","胱","脱"],["黑","黑","-"],["某经","某经","其轻"],["痼","痼","瘤"]]
    assert sum(r[4]!=r[6] for r in diff)==56
    if sys.argv[1:]==["--stdin"]:
        assert comparison(sys.stdin)==(totals,diff)
    else:
        assert not sys.argv[1:]
    print("PASS: 12 x 3 entries,",len(diff),"aligned groups",sys.argv[1:])

if __name__=="__main__":
    verify()
