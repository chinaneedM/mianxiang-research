"""Check text-page spans of historical descriptions; not anatomical or outcome validation."""
import csv
from pathlib import Path
def verify():
    base = Path(__file__).resolve().parent
    def read(name):
        with (base / name).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    bones = read("GONGDU-BONE-FORMS-PAGE-SPANS-R1.csv")
    eyes = read("GONGDU-EYE-CLAUSE-INDEX-R1.csv")
    assert [int(r["式次"]) for r in bones] == list(range(1,35))
    assert [int(r["起页"]) for r in bones] == [103,103,104,104,105,105,105,106,106,106,107,107,107,108,108,109,109,109,110,110,110,110,111,111,111,112,112,112,113,113,113,113,114,114]
    assert [int(r["式次"]) for r in bones if int(r["止页"]) > int(r["起页"])] == [2,7,10,13,22,25,32]
    assert all(int(r["止页"])-int(r["起页"]) in (0,1) for r in bones)
    assert all(r["本轮该式图版"] == "未见对应图" and r["证据层"] == "S-001-view178页面图像" for r in bones)
    assert [int(r["条次"]) for r in eyes] == list(range(1,13))
    assert [(int(r["起页"]),int(r["止页"])) for r in eyes] == [(115,115),(115,116)]+[(116,116)]*5+[(117,117)]*5
    assert eyes[2]["术语候选"] == "神轮垣" and eyes[6]["术语候选"] == "外眦"
    assert eyes[5]["名称证据状态"] == "数字读法原页细字待高清"
    return len(bones),len(eyes)
if __name__ == "__main__":
    n,m=verify()
    print(f"PASS: {n} historical bone-form spans and {m} eye clauses; restricted-view and digital labels retained.")
