"""Check historical reference-index coverage only; do not infer source identity or human traits."""
import csv
from pathlib import Path
from collections import Counter
BASE=Path(__file__).resolve().parent
def read(p):
    with (BASE/p).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify():
    a=read("GONGDU-C24-PREDECESSOR-NAME-WITNESSES-R1.csv")
    b=read("GONGDU-C24-CROSS-DOMAIN-AND-LOCAL-WITNESSES-R1.csv")
    c=read("GONGDU-C24-SUPPLEMENTARY-NAME-WITNESSES-R1.csv")
    assert (len(a),len(b),len(c))==(15,18,15)
    assert [r["编号"] for r in c]==[f"V{i:02d}" for i in range(1,16)]
    assert len({r["考正条号"] for r in c})==8
    assert all("数字" in r["证据层"] or "提取" in r["证据层"] for r in c)
    assert "截图失败" in c[0]["证据层"] and "双观" in c[1]["检索短语或内容摘要"]
    assert c[2]["文献语境"]=="集成639得意歌"
    assert c[7]["文献语境"]=="神相铁关刀相命宫法"
    x,y,z=(Counter(r["考正条号"] for r in d) for d in (a,b,c))
    ids={f"C{i:02d}" for i in range(1,25)}
    assert set(x)|set(y)|set(z)==ids
    assert set(z)-(set(x)|set(y))=={"C05","C09","C10","C15","C17","C23"}
    base=read("GONGDU-C24-NAMING-ACTIONS-R1.csv")
    m=read("GONGDU-C24-WITNESS-COVERAGE-R1.csv")
    assert len(m)==len(base)==24
    for r,t in zip(m,base):
        k=r["条号"]
        assert k==t["条号"] and r["条内旧称或起始名物"]==t["条内旧称或起始名物"] and r["修订名或沿用名"]==t["修订名或沿用名"]
        assert [int(r[k2]) for k2 in ("243旧文记录数","245跨域及本书记录数","246至247补充记录数")]==[x[k],y[k],z[k]]
        assert x[k]+y[k]+z[k]>0
        assert r["来源定位状态"]=="有专项检索记录；实际所据本未锁定"
    ledger=(BASE.parent/"sources"/"SOURCE-REGISTER.md").read_text(encoding="utf-8")
    assert all(f'## {r["来源"]}｜' in ledger for r in c)
    return len(m),len(a)+len(b)+len(c)
if __name__=="__main__":
    a,b=verify()
    print(f"PASS: {a} entries have scoped research records ({b} rows), not proof of original source identity.")
