"""Check the three source orders. Exact labels and phrase matches are separate."""
import csv
from pathlib import Path


def read(name):
    with Path(__file__).with_name("GONGDU-" + name + "-R1.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def main():
    rows = read("HAN-ZHUO-ELEVEN")
    groups = {}
    assert len(rows) == 33
    for i, (key, names) in enumerate([
        ("卷二寒", "形 口 神 气 声 眉 身 色 心 胆 意"),
        ("卷十二寒", "声音 眉 神 举止 身 气色 心 胆 意 形 口"),
        ("卷十二浊", "发 肉 目 眉 骨 筋 神 血 气色 声音 品行"),
    ]):
        group = rows[i * 11:(i + 1) * 11]
        assert all(r["组"] == key and all(r.values()) for r in group)
        assert [int(r["序"]) for r in group] == list(range(1, 12))
        assert [r["项名"] for r in group] == names.split()
        groups[key] = {r["项名"]: r["定位短语"] for r in group}
    a, b, c = [groups[g] for g in ("卷二寒", "卷十二寒", "卷十二浊")]
    assert a.keys() & b.keys() == set("形口神眉身心胆意")
    assert b.keys() & c.keys() == {"声音", "眉", "神", "气色"}
    assert a.keys() & c.keys() == {"神", "眉"}
    assert a["身"] in b["举止"] and a["身"] not in b["身"]
    assert all(a[g] in b["神"] for g in ("神", "气"))
    assert "土冲" in b["眉"] and "破锣" in c["声音"]
    assert [r["物页"] for r in rows] == ["47"]*11 + ["275"]*10 + ["275–276"] + ["276"]*11
    index = read("QUALITY-ENDINGS")
    assert [r["品名"] for r in index[8:10]] == ["寒", "浊"]
    assert all("减少分数" in r["收束原文"] for r in index[8:10])
    voices = [r for r in read("VOICE-FORM-CLOSINGS") if r["条序"] == "6"]
    assert len(voices) == 5 and {r["承句"] for r in voices} == {"嘶破"}
    print("3 x 11 clauses, 8/4/2 exact intersections, checked phrase migrations")


if __name__ == "__main__":
    main()
