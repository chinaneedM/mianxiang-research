"""Verify the nine selected historical textual anchors, not physiognomic claims."""
import csv
from collections import Counter
from pathlib import Path

with Path(__file__).with_name("JINPINGMEI-CH29-SHENYI-LOCAL-READINGS-R1.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert [r["id"] for r in rows] == [f"J{i:02d}" for i in range(1, 10)]
assert len({r["anchor"] for r in rows}) == 9
assert all(r["shenyifa_locator"].startswith("S-095数录") for r in rows)
assert all(r["wanli_locator"].startswith("S-664词话") and r["chongzhen_locator"].startswith("S-664崇祯") for r in rows)
# This is an explicitly scoped orthographic normalization, not silent emendation.
def graphic_norm(s):
    return s.replace("鷄", "雞")
for r in rows:
    w, c = r["wanli_digital"], r["chongzhen_digital"]
    expected = ("same_novel_reading" if w == c else
                "graphic_difference_only" if graphic_norm(w) == graphic_norm(c) else
                "lexical_difference")
    assert r["novel_comparison"] == expected
assert Counter(r["novel_comparison"] for r in rows) == Counter({
    "lexical_difference": 5, "same_novel_reading": 3, "graphic_difference_only": 1
})
by_id = {r["id"]: r for r in rows}
assert by_id["J06"]["shenyifa_digital"] == "四九"
assert by_id["J07"]["shenyifa_digital"] == "七七"
assert all(by_id["J06"][key] == "三九" for key in ("wanli_digital", "chongzhen_digital"))
assert graphic_norm(by_id["J07"]["wanli_digital"]) == "雞犬之年"
print("Nine local textual readings verified; five lexical differences, one graphic difference, three identical readings.")
