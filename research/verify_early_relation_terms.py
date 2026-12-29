"""Verify historical relation labels only; not a predictive model."""
import csv
from pathlib import Path

def verify():
    table = Path(__file__).with_name("GONGDU-EARLY-RELATION-TERMS-R1.csv")
    with table.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cycle = ["木", "火", "土", "金", "水"]
    seasons = ["春", "夏", "六月", "秋", "冬"]
    assert len(rows) == 25 and len({(r["主体"],r["比较行"]) for r in rows}) == 25
    old = dict(zip("壮生死囚老","王相死囚休"))
    mismatch = 0
    same_gongdu = 0
    for r in rows:
        i = cycle.index(r["主体"])
        d = (cycle.index(r["比较行"]) - i) % 5
        assert r["时令题名"] == seasons[i]
        assert r["关系"] == ["同","我生","我克","克我","生我"][d]
        assert r["淮南子录文"] == ["壮","生","死","囚","老"][d]
        assert r["五行大义原页"] == ["王","相","死","囚","休"][d]
        assert r["公笃既有原页记"] == ["相","吐／旺","废","囚","死"][d]
        assert old[r["淮南子录文"]] == r["五行大义原页"]
        assert r["淮南证据层"] == "数字文本S-490"
        assert r["大义证据层"] == "本轮图像S-469物理35–36"
        assert r["公笃证据层"] == "前次原页记录S-001物理338"
        # A particular literal fixed-subject reading of the prose, not a correction.
        literal = ["王","相","囚","死","休"][d]
        mismatch += literal != r["五行大义原页"]
        same_gongdu += r["公笃既有原页记"] == r["五行大义原页"]
    assert mismatch == 10 and same_gongdu == 5
    return len(rows), mismatch, same_gongdu

if __name__ == "__main__":
    n, diff, same = verify()
    print(f"PASS: {n} historical relation cells; {diff} fixed-subject tensions; {same} identical Gongdu labels. No outcome inference.")
