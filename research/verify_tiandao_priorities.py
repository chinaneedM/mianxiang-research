"""Reproduce the conditional comparisons in notes 353–354. No personal inputs."""
import csv
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def weights(method):
    result = {}
    for row in rows("GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv"):
        if row["scheme"] == method:
            label = row["label"]
            assert label not in result
            result[label] = int(row["points"])
    assert set(result) == {"形质", "精神", "气色", "声音"}
    assert sum(result.values()) == 100
    return result


def inspect():
    # Hypothetical inheritance from each whole to both parts, pp. 272, 277, 278.
    for qi_se, sheng_yin in product(("先", "后"), repeat=2):
        wrong = [k for k, actual, assumed in zip(
            "气色声音", "先后先后", qi_se * 2 + sheng_yin * 2) if actual != assumed]
        assert len(wrong) == 2
        print("假设气色/声音", qi_se, sheng_yin, "分项不合", *wrong)

    methods = {m: weights(m) for m in ("F1", "F2")}
    for m, scores in methods.items():
        inside = scores["精神"] + scores["声音"]
        outside = scores["形质"] + scores["气色"]
        print(m, "内/外", inside, outside)
        assert (inside, outside) == {"F1": (50, 50), "F2": (40, 60)}[m]

    periods = rows("GONGDU-TIANDAO-PRIORITIES-R1.csv")
    assert [r["era"] for r in periods] == ["极盛", "次盛", "一治一乱", "极乱", "次乱"]
    # Two readings. The conservative one uses only literal shared words.
    for align in (False, True):
        names = {"精神": "精神", "声音": "声音", "气色": "气色"}
        if align:
            names["形格"] = "形质"
        strict = {m: [] for m in methods}
        weak = {m: [] for m in methods}
        edges = set()
        for r in periods:
            assert r["qualification"] == ("形格之眉目" if r["era"] == "极乱" else "")
            p, s = (r[c].split("|") for c in ("primary", "secondary"))
            assert len(p) == 3 and len(s) == 2
            assert set(p + s) == {"形格", "精神", "气色", "声音", "骨质"}
            tests = [(names[a], names[b]) for a, b in product(p, s)
                     if a in names and b in names]
            assert tests
            edges.update(tests)
            for m, scores in methods.items():
                gaps = [scores[a] - scores[b] for a, b in tests]
                if min(gaps) > 0:
                    strict[m].append(r["era"])
                if min(gaps) >= 0:
                    weak[m].append(r["era"])
                print("形格并形质" if align else "同词", m, r["era"], "最小差", min(gaps))
        assert strict == {"F1": [], "F2": ["一治一乱", "次乱"]}
        assert weak == {"F1": [r["era"] for r in periods], "F2": ["一治一乱", "次乱"]}
        assert all((a, b) in edges for a, b in product(
            ["精神", "气色", "声音"], repeat=2) if a != b)
        # Exhaust all rankings with ties via a finite set of ranks.
        labels = list(names.values())
        feasible = []
        for vector in product(range(len(labels)), repeat=len(labels)):
            rank = dict(zip(labels, vector))
            if all(rank[a] >= rank[b] for a, b in edges):
                feasible.append(vector)
        print("五时代同时满足弱序", len(feasible), "种数值指派")
        assert feasible == [(i,) * len(labels) for i in range(len(labels))]


if __name__ == "__main__":
    inspect()
