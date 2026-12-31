"""Verify the fixed 2026-12-31 stage index, not textual accuracy or outcomes."""
from pathlib import Path
import csv
import re
from collections import Counter

ROOT = Path(__file__).resolve().parent
SNAPSHOT = "8c2b5c99eb614f44273aa4197b39df77d6fe4d58"
def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

def main():
    cases = read_csv("SHISHIFU-STAGE-CASE-INDEX-R1.csv")
    pages = read_csv("SHISHIFU-STAGE-PAGE-INDEX-R1.csv")
    expected = [f"GCA-{i:03d}" for i in range(1, 133)]
    assert [r["case_id"] for r in cases] == expected
    assert len({r["title"] for r in cases}) == 132
    assert {r["snapshot_commit"] for r in cases} == {SNAPSHOT}
    register = (ROOT / "GONGDU-CORRECTION-AUDIT-REGISTER-R1.md").read_text(encoding="utf-8")
    headings = {f"GCA-{m.group(1)}": m.group(2) for m in re.finditer(r"^## [^\n]*?案例 GCA-(\d{3})｜([^\n]*)", register, re.M)}
    assert all(headings.get(r["case_id"]) == r["title"] for r in cases)
    refs = [f for r in cases for f in r["note_file_mentions"].split(";")]
    assert len(refs) == 274 and len(set(refs)) == 214
    assert all((ROOT / f).is_file() for f in refs)
    assert Counter(r["scope"] for r in cases) == {"SHISHIFU_CANDIDATE": 96, "OTHER_OR_CROSS_REFERENCE": 36}
    for r in cases:
        anchors = r["S194_physical_page_candidates"].split(";") if r["S194_physical_page_candidates"] else []
        assert bool(anchors) == (r["scope"] == "SHISHIFU_CANDIDATE")
        assert all(25 <= int(p) <= 46 for p in anchors) and len(anchors) == len(set(anchors))
    assert [int(r["S194_physical_page"]) for r in pages] == list(range(25, 47))
    for p in pages:
        ids = [r["case_id"] for r in cases if p["S194_physical_page"] in r["S194_physical_page_candidates"].split(";")]
        assert p["case_ids"] == ";".join(ids) and int(p["candidate_count"]) == len(ids)
    assert [int(p["S194_physical_page"]) for p in pages if int(p["candidate_count"]) == 0] == [25, 30]
    print("PASS: 132 snapshot cases, 96 candidate cases, 274 note references, 214 note filenames, 22 page rows. Not a textual coverage rate.")
if __name__ == "__main__":
    main()
