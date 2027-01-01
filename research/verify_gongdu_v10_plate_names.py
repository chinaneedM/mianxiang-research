"""Distinguish an author's renaming verbs, shared terms, and plate labels."""
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "GONGDU-C24-PLATE-NAME-CHECK-R1.csv"


def load(tag):
    with (HERE / f"GONGDU-{tag}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def table():
    text = load("C24-NAMING-ACTIONS")
    ids = [r["条号"] for r in text]
    assert ids == [f"C{i:02}" for i in range(1, 25)]
    plates = {n: load(f"{n}-LABELS") for n in [177, 239, 241]}
    src = plates[239]
    assert [len(p) for p in plates.values()] == [50, 39, 38]
    assert set(ids) - {r["entry"] for r in src} == {"C12"}
    assert {r["entry"] for r in src} <= set(ids)
    assert len({r["reading"] for r in src}) == 27

    def matches(page, omit_uncertain=False):
        terms = {r["reading"] for r in plates[page]
                 if not omit_uncertain or r["relation"] != "疑读"}
        return [r for r in src if r["reading"] in terms
                and (not omit_uncertain or r["relation"] != "疑读")]

    def counts(rows):
        return len(rows), len({r["reading"] for r in rows}), len({r["entry"] for r in rows})

    earlier = matches(177)
    later = matches(241)
    stable = matches(241, True)
    assert counts(earlier) == (4, 2, 2) and earlier == matches(177, True)
    assert {r["reading"] for r in earlier} == {"命符", "命门"}
    assert counts(later) == (28, 20, 17)
    assert counts(stable) == (23, 16, 14)
    assert {r["entry"] for r in later if r not in stable} == {"C10", "C15", "C24"}

    verbs = {r["条号"] for r in text if r["措辞分类"] == "明确沿用"}
    changed = {r["条号"] for r in text if r["措辞分类"] == "明确更名"}
    assert verbs == {"C12", "C18", "C22"} and changed | verbs == set(ids)
    old, new = "条内旧称或起始名物", "修订名或沿用名"
    exact = {r["条号"] for r in text if r[old] == r[new]}
    common = {r["条号"] for r in text if set(r[old].split("／")) & set(r[new].split("／"))}
    assert exact == {"C12", "C18"} and common == exact | {"C03"}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["条号", "措辞", "整栏同字", "拆分有交集", "239原签", "与177同字", "与241同字", "两端排除疑读后与241同字"])
    for r in text:
        key = r["条号"]
        def names(group):
            return "／".join(x["reading"] for x in group if x["entry"] == key) or "—"
        writer.writerow([key, r["措辞分类"], int(key in exact), int(key in common),
                         names(src), names(earlier), names(later), names(stable)])
    return out.getvalue()


if __name__ == "__main__":
    s = table()
    if sys.argv[1:] == ["--write"]:
        OUTPUT.write_text(s, encoding="utf-8")
    assert OUTPUT.read_text(encoding="utf-8") == s
    print("PASS: 24 entries, 39 labels, 27 terms, 17 shared entries / 14 without uncertain reads")
