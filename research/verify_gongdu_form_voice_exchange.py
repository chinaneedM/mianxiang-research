"""Compare written premises only. No conversion of claims into scores or outcomes."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NOTE = ROOT / "GONGDU-FORM-VOICE-EXCHANGE-R1.md"
SWAP = str.maketrans("形声", "声形")


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def index(rows, key):
    result = {key(row): row for row in rows}
    assert len(result) == len(rows), "duplicate id"
    return result


def groups(row):
    return row["第一组原序"], row["第二组原序"]


def exchange(rows, shared):
    raw = index(rows, lambda r: int(r["条次"]))
    assert set(raw) == set(range(1, 19))
    nine = index([r for r in shared if r["记录"].startswith("V9-")],
                 lambda r: int(r["记录"][3:]))
    assert nine.keys() == raw.keys()
    states = {}
    for n, row in raw.items():
        a, b = groups(nine[n])
        assert nine[n]["句式"] == "有余与不足"
        assert len(a) == len(b) == (1 if n <= 12 else 2)
        assert len(set(a+b)) == len(a+b) and set(a+b) <= set("形神色声")
        names = dict(zip("形神色声", ("形质", "精神", "气色", "声音")))
        for seq, column in [(a, "有余原序"), (b, "不足原序")]:
            assert "与".join(names[x] for x in seq) == row[column]
        state = "".join("余" if x in a else "欠" if x in b else "缺" for x in names)
        assert state == row["四栏"]
        states[n] = state
    inverse = {v: k for k, v in states.items()}
    assert len(inverse) == len(states)
    pairs, fixed = [], []
    for n, s in sorted(states.items()):
        target = s[3] + s[1:3] + s[0]
        assert target in inverse
        other = inverse[target]
        # Independent operation on the original component labels, ignoring
        # order inside each side only after checking the transcribed order.
        assert [set(x.translate(SWAP)) for x in groups(nine[n])] == [
            set(x) for x in groups(nine[other])]
        if n < other:
            pairs.append((n, other))
        elif n == other:
            fixed.append(n)
    assert pairs == [(1, 11), (2, 12), (3, 10), (4, 6), (7, 9), (13, 17), (14, 18)]
    assert fixed == [5, 8, 15, 16]
    assert {n for n, m in pairs if "缺" not in states[n]} == {13, 14}
    ten = index([r for r in shared if r["记录"].startswith("V10-A")],
                lambda r: r["记录"])
    assert set(ten) == {"V10-A1", "V10-A2", "V10-A3"}
    assert all(r["物理页"] == "217" and r["句式"] == "合度与不足"
               for r in ten.values())
    assert groups(ten["V10-A2"]) == ("形声", "情神")  # retain the printed form
    assert groups(ten["V10-A1"]) == ("形神", "声")
    assert groups(ten["V10-A3"]) == ("神声", "形")
    assert [set(x.translate(SWAP)) for x in groups(ten["V10-A1"])] == [
        set(x) for x in groups(ten["V10-A3"])]
    return states, pairs, fixed


def check_table(note, states, pairs, fixed):
    labels = [f"{n} ↔ {m}" for n, m in pairs] + [str(n) for n in fixed]
    expected = {label: (states[n], states[m]) for label, (n, m)
                in zip(labels, pairs + [(n, n) for n in fixed])}
    seen = {}
    for line in note.splitlines():
        if line.startswith("| ") and line[2:3].isdigit():
            label, left, right, comment = (x.strip() for x in line.split("|")[1:-1])
            assert label not in seen and comment
            seen[label] = (left, right)
    assert seen == expected


if __name__ == "__main__":
    data = exchange(read("GONGDU-V9-BIANTONG-18-R1.csv"),
                    read("GONGDU-FOUR-FACTOR-PAIR-PASSAGES-R1.csv"))
    check_table(NOTE.read_text(encoding="utf-8"), *data)
    print("V9: 18 premises, 7 pairs, 4 fixed, 2 fully specified pairs. V10: A1/A3.")
