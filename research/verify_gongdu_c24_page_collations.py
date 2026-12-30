"""Check source links and page boundaries. Philological readings require human review."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / f"GONGDU-C24-{name}-R1.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    references = {}
    for name in ("PREDECESSOR-NAME-WITNESSES", "CROSS-DOMAIN-AND-LOCAL-WITNESSES",
                 "SUPPLEMENTARY-NAME-WITNESSES"):
        for row in read(name):
            key = row["编号"]
            assert key not in references, key
            references[key] = row["考正条号"]
    assert len(references) == 48
    sources = (ROOT.parent / "sources/SOURCE-REGISTER.md").read_text(encoding="utf-8")
    claims = {r["条号"]: int(r["物理页锚"]) for r in read("NAMING-ACTIONS")}
    rows = read("PAGE-COLLATIONS")
    notes = {"248": "C17", "249": "C19", "250": "C12", "251": "C22", "256": "C19", "257": "C17"}
    texts = {n: next(ROOT.glob(f"RESEARCH-NOTE-{n}-*.md")).read_text(encoding="utf-8")
             for n in notes}
    assert Counter(r["条号"] for r in rows) == {"C12": 7, "C17": 7, "C19": 8, "C22": 5}
    spans = {}
    for row in rows:
        n, code, src = row["札记"], row["条号"], row["来源"]
        assert code == notes[n] == references[row["回查记录"]], row
        assert None not in row and all(row[k] for k in ("锚点", "判断", "证据边界"))
        assert f"## {src}｜" in sources and src in texts[n], row
        kind = row["材料层"]
        first, last = row["起页"], row["止页"]
        if kind == "数字文":
            assert (src, first, last, row["判断"]) == ("S-295", "", "", "双观")
            continue
        assert kind in {"刊本图", "影印图", "公开排印图"}
        assert 1 <= int(first) <= int(last) and row["印码或图次"]
        assert (kind == "公开排印图") == (src == "S-194")
        for p in range(int(first), int(last)+1):
            locator = f"/{p}>" if kind == "影印图" else f"#page={p}>"
            if n in {"256", "257"}:
                assert f"/page{p}-" in texts[n], (n, p)
            else:
                assert locator in texts[n], (n, locator)
        key = (code, row["文件或卷册"], int(first))
        assert key not in spans, key
        spans[key] = (int(last), row["判断"])
    assert spans["C19", "139383", 10] == (10, "此為明珠朝海之謂也")
    assert spans["C19", "06591", 68][0] == 69
    assert spans["C17", "CNTS-00047977977二册", 97] == (98, "國印乃雙顴也")
    assert spans["C17", "272079", 49][0] == 49
    for code in set(notes.values()):
        p = claims[code]
        assert spans[code, "卷十", p][0] == p + (code == "C22")
    assert spans["C17", "42702", 149] == (149, "國印乃雙顴也")
    assert spans["C17", "5259", 73] == (73, "國印乃雙顴也")
    assert spans["C19", "44091", 94] == (95, "明珠朝海")
    assert spans["C19", "44091", 125] == (125, "食祿萬鍾")
    assert "未辨" in spans["C12", "卷十", 239][1] and "成对" in spans["C12", "卷十", 241][1]
    old = next(ROOT.glob("RESEARCH-NOTE-023-*.md")).read_text(encoding="utf-8")
    assert "食祿倉在口角上際微凸處" in old and "仙輔在人沖旁" in old
    assert "口角。上际微凹处" not in old
    return len(rows)


if __name__ == "__main__":
    print(f"PASS: {verify()} scoped collation records across four cases. No source ancestry inferred.")
