"""Check the 34 editorial rows against previous witnesses and the diagram."""
import csv
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        data = list(csv.DictReader(stream))
    if [r["式次"] for r in data] != list(map(str, range(1, 35))):
        raise ValueError(name)
    return data


def verify():
    rows = read("GONGDU-V5-BONE-SPATIAL-RELATIONS-R1.csv")
    titles = read("GONGDU-BONE-HEADING-AND-CLAUSE-R1.csv")
    pages = read("GONGDU-BONE-FORMS-PAGE-SPANS-R1.csv")
    for r,t,p in zip(rows, titles, pages):
        if None in r or not all(r.values()) or r["首称"] != t["首称"]:
            raise ValueError(r)
        for field in ("起页","止页"):
            if not r[field] == t[field] == p[field]:
                raise ValueError((r["式次"],field))
    classes = Counter(r["主类"] for r in rows)
    if classes != dict(范围=8,路径=10,组合=10,局形=6):
        raise ValueError(classes)
    if [r["式次"] for r in titles if r["黑字起句号"]=="十八"] != ["18","28"]:
        raise ValueError("duplicate eighteen")
    for n, term in [(7,"另述"),(8,"一分二"),(18,"连带"),(21,"承露秉玉"),
                    (23,"大椎"),(26,"印堂"),(28,"耳栏"),(32,"未指定"),(34,"返")]:
        if term not in "".join(rows[n-1].values()):
            raise ValueError((n,term))
    drawing = ET.parse(ROOT.parent / "assets/research/gongdu-v5-bone-relations-r1.svg")
    labels = [e.text for e in drawing.iter("{http://www.w3.org/2000/svg}text")]
    for n in (7,8,18,32):
        r = rows[n-1]
        if f'{n:02d}　{r["首称"]}' not in labels or "物 "+r["起页"] not in labels:
            raise ValueError(("caption",n))
    return dict(classes)


if __name__ == "__main__":
    print("PASS 34 forms, two prior indexes, four captions", verify())
