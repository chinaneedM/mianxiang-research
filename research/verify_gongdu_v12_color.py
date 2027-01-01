"""Check denominators, transcribed phrase order and clause boundaries only."""
import csv
from pathlib import Path


def read(stem):
    with Path(__file__).with_name(f"GONGDU-{stem}-R1.csv").open(
        encoding="utf-8-sig", newline=""
    ) as fp:
        return list(csv.DictReader(fp))


def main():
    stops = read("V12-COLOR-STOPS")
    phrases = read("V12-COLOR-ENDINGS")
    assert len(stops) == 3 and len(phrases) == 12
    assert [r["起处"] for r in stops] == ["发际", "印堂平横", "土星平横"]
    assert [r["止处"] for r in stops] == ["印堂", "土星", "地阁两腮"]
    assert "井灶" in stops[1]["横向参照"]
    for column in ("段末占分", "总评占分"):
        weights = [int(r[column]) for r in stops]
        assert weights == [45, 35, 20] and sum(weights) == 100
    old = read("MEASUREMENT-WEIGHT-TRANSCRIPTION")
    for key, points in (("F1", 25), ("F2", 30)):
        scheme = {r["label"]: int(r["points"]) for r in old if r["scheme"] == key}
        assert scheme["气色"] == points and sum(scheme.values()) == 100
    for i, stop in enumerate(stops):
        group = phrases[i*4:i*4+4]
        assert {r["停"] for r in group} == {stop["停"]} == {"上中下"[i]}
        assert [r["段内序"] for r in group] == list("1234")
        assert [r["条件原词"] for r in group] == [
            "黄明紫润",
            ["明润充足。而无杂色", "明润充足。而无浮躁之杂色", "明润充足而无浮躁之杂色"][i],
            "黑赤红枯惨" if i < 2 else "红赤黑枯惨",
            "青滑燥腻绛" if i < 2 else "青滑燥绛腻",
        ]
        assert [r["收语"] for r in group] == [
            ("此为" if i < 2 else "此") + "得分数之最多也。",
            "此为得分数之少也。", "此为减少分数之最多也。", "此为减少分数之少也。"]
        assert all(int(r["S234行"]) == 46+i and int(r["S865行"]) == 102+i for r in group)
    assert [r["收语物页"] for r in phrases] == ["277"]*10 + ["278"]*2
    assert [int(r["S194收语行"]) for r in phrases] == [
        6540,6541,6543,6544,6548,6550,6551,6553,6556,6557,6558,6560]
    print("3 regions, 12 closures, two attestations of 45/35/20; F1 and F2 remain separate")


if __name__ == "__main__":
    main()
