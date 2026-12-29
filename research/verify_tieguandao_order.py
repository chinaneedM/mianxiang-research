"""以秦校本目录为单位，核卷二各题的印页、幅次与 S-039 段落位置。"""
import csv
from itertools import combinations
from pathlib import Path

DATA = Path(__file__).with_name("TIEGUANDAO-1925-VOLUME-2-HEADING-ORDER-R1.csv")


def verify(data=DATA):
    with data.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert [int(r["目次"]) for r in rows] == list(range(1, 15))
    assert [r["目录主题"] for r in rows] == ["险厄刑冲", *"气神眉须发耳口头眼额鼻齿面"]
    starts = [35, 39, 42, 43, 45, 46, 47, 48, 49, 51, 52, 53, 55, 56]
    ends = [39, 42, 43, 45, 46, 47, 48, 49, 50, 52, 53, 55, 56, 59]
    covered = set()
    for r, a, b in zip(rows, starts, ends):
        assert (int(r["正文起幅"]), int(r["正文讫幅"])) == (a, b)
        assert (int(r["起印页"]), int(r["讫印页"])) == (a - 34, b - 34)
        covered.update(range(a, b + 1))
        assert r["定位词或换题标志"].strip()
    assert covered == set(range(35, 60))  # 60 是卷尾图
    assert rows[1]["定位词或换题标志"] == "含40另题辨五官之气"
    assert rows[4]["定位词或换题标志"] == "鬚為晚境"
    web = [int(r["网本卷二题次"]) for r in rows]
    # 网本第 3 题是辨五官之气。第 15 题按段内鬚文对上，不把项改写成须。
    names = ["相臉厄型沖秘訣", *["相" + s + "秘訣" for s in "氣神眉項發耳口頭眼額鼻齒面"]]
    assert [r["网本题"] for r in rows] == names
    assert web == [1, 2, 4, 11, 15, 6, 9, 14, 5, 12, 10, 13, 8, 7]
    assert sorted(web) == [1, 2, *range(4, 16)]
    assert sum(a > b for a, b in combinations(web, 2)) == 33
    assert [(a, b) for a, b in zip(web, web[1:]) if b == a + 1] == [(1, 2)]
    return rows


if __name__ == "__main__":
    print(f"核对 {len(verify())} 题，物理幅 35–59，卷尾图另记。")
