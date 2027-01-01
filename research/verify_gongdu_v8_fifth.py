"""Extend the four witnesses' 51 fixed sites, without correcting web transcriptions."""
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
import csv
import re
import sys
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
target = root/"GONGDU-V8-FIFTH-WITNESS-R1.csv"
head = "series entry pos524 char524 han524 han824 reading824".split()
gap = "∅"

def read(name):
    with (root/name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))

sites = read("GONGDU-V8-FOUR-WEB-VARIANTS-R1.csv")
fingerprints = read("GONGDU-V8-FOUR-WEB-DIGESTS-R1.csv")

def han(s):
    return re.sub(r"[^\u4e00-\u9fff]","",s)

def repeats(s):
    for size in range(len(s)//2,0,-1):
        starts = [k+1 for k in range(len(s)-2*size+1) if s[k:k+size]==s[k+size:k+2*size]]
        if starts:
            return size, starts
    return 0, []

def collate(lines):
    inputs = [re.sub(r"\s","",s) for s in lines]
    assert len(inputs)==4
    out = []
    for h, series in enumerate(["部位","秘诀"]):
        a,b = inputs[h],inputs[h+2]
        digest, = [r["sha256"] for r in fingerprints if r["series"]==series and r["source"]=="524"]
        assert sha256(a.encode()).hexdigest()==digest
        assert sha256(b.encode()).hexdigest()==digests[h]
        # Use exact number marks, avoiding matches in ordinary text.
        nums = [str(i) for i in range(1,26-h)]
        assert re.findall(r"(\d+)[.,]",b)==nums
        left = re.split("[一二三四五六七八九十廿]+．",a)[1:]
        right = re.split(r"\d+[.,]",b)[1:]
        assert len(left)==len(right)==25-h
        for n,(x,y) in enumerate(zip(left,right),1):
            p,q = han(x),han(y)
            ops = SequenceMatcher(None,p,q,autojunk=False).get_opcodes()
            for r in sites:
                if (r["series"],r["entry"])!=(series,str(n)):
                    continue
                i = len(han(x[:int(r["pos_in_entry"])-1]))
                assert p[i]==r["S524"]==a[int(r["pos524"])-1]
                op,u,v,z,w = next(item for item in ops if item[1]<=i<item[2])
                if v-u==w-z:
                    j = z+i-u
                    reading = q[j]
                else:
                    assert v-u==1
                    j = z
                    reading = q[z:w] or gap
                out.append([series,str(n),r["pos524"],p[i],str(i+1),str(j+1),reading])
        if h==1:
            p,q = han(left[14]),han(right[14])
            assert (len(p),len(q))==(194,227)
            assert repeats(q)==(33,[20,21,22])
            assert q[19:52]==q[52:85]==p[19:52]
            assert q[85:92]==p[52:59]=="而有随身宿病也"
            folded = {q[:i]+q[i+33:] for i in [19,20,21,52,53,54]}
            assert len(folded)==1 and len(next(iter(folded)))==194
            f = next(iter(folded))
            assert [(i,a,b) for i,(a,b) in enumerate(zip(p,f),1) if a!=b] == [
                (6,"官","宫"),(101,"绦","降"),(104,"妻","委"),(145,"勾","囟"),
                (147,"绦","降"),(172,"邪","牙"),(176,"本","一")]
            assert [m.start()+1 for m in re.finditer("如有",q)]==[10,25,41,58,74,111,131,146,165,191]
            assert f.count("如有")==p.count("如有")==8
            assert [s.count("如有") for s in [p,q,next(iter(folded))]]==[8,10,8]
    return out

digests = ["b74b312b5c292ad30f5fdcb1bf84f00989f95993a829e1d435cd9a339eb2c327","9f208f9f77f4ead45626e3466620de2bc9515e18293516c71324a0928116b21d"]

def verify():
    with target.open(encoding="utf8") as f:
        header,*rows = csv.reader(f)
    assert header==head and len(rows)==len(sites)==51
    assert [r[:4] for r in rows]==[[s[k] for k in ("series","entry","pos524","S524")] for s in sites]
    assert Counter((r[3],r[6]) for r in rows if r[3]!=r[6])=={
        ("谋",gap):1,("运","一工"):1,("绦","降"):16,("绦","线"):1}
    assert [(r[0],r[1],r[2]) for r in rows if r[6]==gap]==[("秘诀","6","1063")]
    assert all(int(r[4])>0 and int(r[5])>0 for r in rows)
    svg=ElementTree.parse(root.parent/"assets/research/gongdu-v8-repeated-33-r1.svg")
    spans=[e.text.split("　")[0] for e in svg.iter() if e.text and "共 33 字" in e.text]
    assert spans==[f"{i} – {i+32}" for k in (20,21,22) for i in (k,k+33)]
    if sys.argv[1:]==["--stdin"]:
        assert collate(sys.stdin)==rows
    else:
        assert not sys.argv[1:]
    print("PASS 51 sites from 49 entries",sys.argv[1:])

if __name__=="__main__":
    verify()
