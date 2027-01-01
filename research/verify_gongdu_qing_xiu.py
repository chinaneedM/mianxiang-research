"""Check transcription and competing readings, never score a person."""
import csv
from pathlib import Path


def rows(name):
    with Path(__file__).with_name("GONGDU-" + name + "-R1.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        data = list(csv.DictReader(f))
    assert data and all(None not in r and all(r.values()) for r in data)
    return data


def main():
    heads = rows("QING-XIU-HEADS")
    assert [int(r["序号"]) for r in heads] == list(range(1, 23))
    assert {r["物页"] for r in heads} == {"274"}
    for group, label, names in [
        (heads[:2], "清内", ["目神", "声音"]),
        (heads[2:8], "清外", list("眉耳鼻口") + ["肌肤", "气色"]),
        (heads[8:], "秀列举", list("眉目鼻口颧印发齿血骨肉筋声汗")),
    ]:
        assert {r["品"] + r["分段"] for r in group} == {label}
        assert [r["明指对象"] for r in group] == names
    outer, xiu = [{r["明指对象"] for r in group} for group in (heads[2:8], heads[8:])]
    assert outer & xiu == set("眉鼻口")
    assert "涂朱匀厚" in heads[5]["定位词"] and "匀厚涂朱" in heads[11]["定位词"]
    assert "铿锵" in heads[-2]["定位词"] and "有时" in heads[-1]["定位词"]
    links = rows("QING-VOICE-PARALLELS")
    endings = rows("VOICE-FORM-CLOSINGS")
    assert len(endings) == 50 and len(links) == 5
    assert "".join(r["形"] for r in links) == "金木土水火"
    assert "".join(r["物120所合"] for r in links) == "亮秀浊长燥"
    assert [r["卷十二声条"] for r in links] == list("21543")
    for i, link in enumerate(links, 1):
        assert int(link["物274次序"]) == i
        form = link["形"]
        matched = [r for r in endings if r["形行"] == r["音行"] == form]
        assert len(matched) == 2 and all(r["段次"] == "1" for r in matched)
        first, later = sorted(matched, key=lambda r: int(r["条序"]))
        assert (first["条序"], first["总列"], first["结语页"]) == (
            link["卷十二声条"], link["总列"], link["同形结语页"])
        assert "得分数之多" in first["结语"] and "得分数之少" in later["结语"]
        assert (link["总列"] in link["物274比声"]) == (form == "水")
    fixed = [r for r in endings if r["总列"] == "清秀"]
    assert len(fixed) == 5
    assert {r["形行"] for r in fixed if "得分数" in r["结语"]} == set("木火金")
    assert {r["形行"] for r in fixed if "减少分数" in r["结语"]} == set("水土")
    print("22 heads, 3 shared outer heads, 5 first and 5 rival parallels, 3/2 split")


if __name__ == "__main__":
    main()
