"""Verify historical numerical-correspondence and count-object records only."""
import csv
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    n=read("GONGDU-XIANGMIJUE-NUMERICAL-CORRESPONDENCES-R1.csv")
    expected=[(2,"二儀","天地"),(3,"三亭","三材"),(4,"四瀆","四時"),(5,"五官","五行"),(6,"六府","六律"),(7,"七門","七星"),(8,"八節","八風"),(9,"九候","九州"),(10,"十指","十日"),(12,"十二德","十二月"),(28,"二十八節","二十八宿")]
    assert [(int(r["数字"]),r["人体原录名"],r["配属原录名"]) for r in n]==expected
    assert all(r["来源"]=="S-493" and "数字录文" in r["证据层"] and r["限制"] for r in n)
    assert "七门七窍等名未证"==n[5]["限制"]
    assert "不改八极八卦" in n[6]["限制"]
    d=read("HISTORICAL-BODY-CALENDAR-COUNTS-R1.csv")
    assert [r["编号"] for r in d]==[f"D{i:02d}" for i in range(1,13)]
    assert [int(r["数字"]) for r in d]==[366,360,360,360,366,12,360,365,365,366,365,45]
    assert d[3]["计数对象"]=="节" and d[4]["计数对象"]=="小节" and d[5]["计数对象"]=="大节分"
    assert d[6]["参照文字"]==d[7]["参照文字"]=="三百六十五日"
    assert "异文未证底本" in d[7]["证据层"]
    assert d[8]["计数对象"]=="气穴" and d[10]["计数对象"]=="古法气色部位" and d[11]["计数对象"]=="作者修订气色部位"
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in ledger for r in n+d)
    return len(n),len(d)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} historical numerical correspondences and {b} count-object records; no anatomical or predictive inference.")
