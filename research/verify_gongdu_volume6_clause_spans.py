"""Verify historical page indexes, not physiognomic claims."""
import csv
from collections import defaultdict
from pathlib import Path

def verify():
    with Path(__file__).with_name("GONGDU-VOLUME-6-NUMBERED-CLAUSE-SPANS-R1.csv").open(encoding="utf-8", newline="") as f:
        rows=list(csv.DictReader(f))
    counts={"E":14,"L":4,"S":34,"B":7,"M":24,"N":10,"P":19,"A":6,"H":11}
    db=defaultdict(list)
    assert len(rows)==129 and len({r["编号"] for r in rows})==129
    for r in rows:
        k=r["编号"][0]
        assert r["编号"]==f'{k}{int(r["条次"]):02d}'
        assert 117<=int(r["起页"])<=int(r["止页"])<=136
        assert int(r["止页"])-int(r["起页"]) in (0,1)
        assert (r["页次证据"].startswith("211前次") if int(r["起页"])<119 else r["页次证据"]=="本轮S-001-view178图像")
        db[k].append(r)
    assert set(db)==set(counts)
    for k,n in counts.items():
        assert [int(r["条次"]) for r in db[k]]==list(range(1,n+1))
    assert {r["编号"] for r in rows if r["起页"]!=r["止页"]}=={"E02","E12","S18","M01","M12","M21","P13","H03"}
    assert db["B"][0]["文字描述层"] != db["M"][0]["文字描述层"]
    assert db["N"][0]["文字描述层"] != db["P"][0]["文字描述层"]
    assert db["A"][0]["文字描述层"] != db["H"][0]["文字描述层"]
    return len(rows)

if __name__=="__main__":
    print(f"PASS: {verify()} numbered historical text spans; region, form, and state contexts separated.")
