"""Compare relations, never translate different historical outcomes into points."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "ZHAODAN-FIVE-VOICES-AND-GONGDU-CROSSWALK-R1.csv"
NEW = ROOT / "GONGDU-VOICE-FORM-CLOSINGS-R1.csv"
CYCLE = "木火土金水"
MONTHS = [
    "", "", "", "", "四季月生|他月生",
    "中秋生|他月", "", "", "", "",
    "", "春月生", "冬月生|他月生", "春三月生", "春三月生",
    "夏月生", "夏月生", "夏月生", "春夏生|他月", "夏月生",
    "", "秋冬生|春夏生", "冬月生", "冬月生", "冬月生",
]


def verify(old=OLD, new=NEW):
    with old.open(encoding="utf-8", newline="") as f:
        lines = csv.reader(f)
        assert next(lines) == "声名 声行 得形 集成录文行 集成幅 秦本幅 录文明示 录文内外或比和 时月词 陈前条 陈后条 校记".split()
        items = list(lines)
    with new.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(items) == 25 and len(rows) == 50
    seen = set()
    tally = Counter()
    for i, item in enumerate(items):
        tone, voice, form, line, page, qin, explicit, wording, month, fore, back, note = item
        a, b = divmod(i, 5)
        assert (tone, voice) == ("宮商角徵羽"[a], "土金木火水"[a])
        assert form == ["金土水木火", "土金水木火", "土金水木火", "土金水木火", "土金木火水"][a][b]
        assert line == str([471, 484, 498, 511, 525][a] + 2*b)
        assert page == ("10–11" if i == 0 else "11")
        assert qin == (["74", "74–75"] + ["75"]*9 + ["75–76"] + ["76"]*9 +
                       ["76–77"] + ["77"]*3)[i]
        assert month == MONTHS[i]
        if i in (0, 1, 5, 7, 9, 11, 13, 14, 16, 21):
            assert note
        k = (CYCLE.index(form) - CYCLE.index(voice)) % 5
        relation = ["比和", "內生於外", "內剋於外", "外剋於內", "外生於內"][k]
        assert wording == {7: "內發於外", 9: "外剋乎內"}.get(i, relation)
        if k == 0:
            assert explicit == ("木與木" if i == 13 else "與" + voice)
        else:
            subject, obj = (voice, form) if k in (1, 2) else (form, voice)
            assert explicit == "是" + subject + ("生" if k in (1, 4) else "剋") + obj
        assert 1 <= int(fore) <= 5 < int(back) <= 10
        readings = []
        for number in (fore, back):
            key = (number, form)
            assert key not in seen
            seen.add(key)
            one, = [r for r in rows if (r["条序"], r["形行"]) == key]
            assert one["音行"] == voice
            assert one["五音字"] == tone.translate(str.maketrans("宮徵", "宫征"))
            assert ("得" in one["结语"]) != ("减少" in one["结语"])
            readings.append("得" if "得" in one["结语"] else "减")
        tally[relation, "".join(readings)] += 1
    assert len(seen) == 50
    assert tally == {("比和", "得得"): 5, ("內生於外", "得得"): 5,
                     ("內剋於外", "减减"): 5, ("外剋於內", "得减"): 5,
                     ("外生於內", "减减"): 5}
    assert [sum(bool(m) for m in MONTHS[j:j+5]) for j in range(0, 25, 5)] == [1, 1, 4, 5, 4]
    return items


if __name__ == "__main__":
    print(f"PASS: {len(verify())} Zhaodan passages linked to 50 Gongdu clauses.")
