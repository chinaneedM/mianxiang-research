"""Check paired chapter boundaries and the order of the eight review topics."""
import csv
import re
import sys
from pathlib import Path

with Path(__file__).with_name("GONGDU-S824-PING-R1.csv").open(encoding="utf8") as f:
    rows = list(csv.DictReader(f))
assert [r["key"] for r in rows] == list("ABCDE")
assert [int(r["end824"]) for r in rows] == [438, 690, 890, 2759, 4316]
assert [int(r["end824"])-int(r["start824"])+1 for r in rows] == [6,5,4,3,4]
assert [int(r["next194"])-int(r["prior194"]) for r in rows] == [1,0,1,1,1]
assert all(int(r["next824"]) == int(r["end824"])+1 for r in rows)
topics = [(39,"紧要","紧要部位"),(48,"气色说","气色说"),(75,"气色认法","气色认法"),
          (114,"浮沉定注解","浮沉定详解"),(148,"气色关系","气色关系"),
          (439,"五行四时","五行四时"),(463,"部位应验","部位应验"),(526,"气色断验秘诀","气色断验秘诀")]
order = [1,2,3,6,5,4,7,8]
assert sorted(order) == list(range(1,9))

def check(book):
    for r in rows:
        lo, hi, left, right = [int(r[k]) for k in ("start824","end824","prior194","next194")]
        x = "".join(book["824",i] for i in range(lo,hi+1))
        assert x.endswith("右评") and x.count("右评")==1 and r["signal"] in x
        assert "右评" not in book["194",left]
        assert r["before"] in book["194",left] and r["after"] in book["194",right]
        assert book["824",hi+1].startswith(r["after"])
        if r["key"]=="B":
            assert book["824",525].endswith(r["before"])
            assert book["824",674].startswith("公笃曰")
            assert book["824",685].endswith("诸如此类也")
            assert book["194",left].endswith("成疤痕之类也下篇卷九")
        else:
            assert book["824",lo-1].endswith(r["before"])
            assert book["194",left].endswith(r["before"])
            assert book["194",right].startswith(r["after"])
    review = "".join(book["824",i] for i in range(686,691))
    for n, key, _ in topics:
        assert key in book["824",n]
    assert [i+1 for i in sorted(range(8), key=lambda i: review.index(topics[i][2]))] == order
    assert book["824",194]=="气色关系轻重诀" and "轻重诀" not in review

if sys.argv[1:]==["--stdin"]:
    book = {}
    for line in sys.stdin:
        k, num, value = line.rstrip("\n").split("\t",2)
        assert (k,int(num)) not in book
        book[k,int(num)] = re.sub(r"\W","",value)
    check(book)
else:
    assert not sys.argv[1:]
print("PASS: five review endings, one larger interval, eight topics", sys.argv[1:])
