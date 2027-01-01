"""Compare historical label sets, not anatomical points. See note 513."""
import csv
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE / f"GONGDU-{name}-R1.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def expand(key):
    return {key} if key.startswith("M") else {key + side for side in "LR"}


def parts(rows, field):
    return [k for r in rows for k in r[field].split("+") if k != "-"]


def dots(keys):
    return set().union(*(expand(k) for k in keys))


def compare(a, b, chart):
    ids = {r["id"] for r in chart}
    assert len(chart) == len(ids) == 50
    assert [int(r["entry"]) for r in a] == list(range(1, 26))
    assert [int(r["entry"]) for r in b] == list(range(1, 25))
    assert [int(r["S524_line"]) for r in b] == [
        67,69,70,72,73,75,76,78,79,81,83,84,86,88,89,91,92,94,96,97,99,100,102,104]
    parallels = [int(r["parallel6"]) for r in b]
    assert set(parallels) == set(range(1,26)) - {18}
    assert parallels[15:23] == list(range(10,18))
    assert a[17]["heading"] == "法令" and a[19]["link_key"] == "-"
    assert a[19]["heading"] == "俞门" and b[9]["heading"] == "命门"
    assert [(r["entry"],r["condition"]) for r in b if r["condition"] != "base"] == [
        ("17","brow"), ("23","cheek")]
    for r, n in zip(b, parallels):
        keys = set(r["chart_keys"].split("+"))
        counterpart = set(a[n-1]["link_key"].split("+"))
        if n == 20:
            assert keys == {"P12"}
        elif n == 4:
            assert keys == {"P01"} and counterpart == {"P01","P02"}
        else:
            assert keys == counterpart
    assert sum(len(expand(k)) for k in parts(a,"link_key")) == 46
    assert len(parts(b,"chart_keys")) == len(set(parts(b,"chart_keys")))
    core = dots(parts(a,"link_key"))
    assert ids - core == dots(["P12","P14","P19"])
    results = []
    for gate, brow, cheek in product((0,1), repeat=3):
        # gate toggles only the sixth chapter. The other text names mingmen directly.
        u = core | (expand("P12") if gate else set())
        active = {"base":True, "brow":brow, "cheek":cheek}
        v = dots(parts([r for r in b if active[r["condition"]]], "chart_keys"))
        assert (len(u),len(v)) == (44+2*gate,40+2*(brow+cheek))
        assert len(u & v) == 38+2*(gate+brow+cheek)
        assert (u | v) == ids - dots(["P14","P19"])
        assert (v-u) == (set() if gate else expand("P12"))
        assert (u-v) == dots(["P18"]+["P06"]*(1-brow)+["P21"]*(1-cheek))
        results.append((gate,brow,cheek,len(u),len(v),len(u&v),len(u|v)))
    return results


if __name__ == "__main__":
    rows = compare(table("191-193-ENTRIES"), table("V8-SECRET-24"), table("177-LABELS"))
    print("gate brow cheek sixth secret common union")
    for row in rows:
        print(*row)
    print("PASS 8 conditional comparisons. Raw union 46. No authorial counting rule assumed.")
