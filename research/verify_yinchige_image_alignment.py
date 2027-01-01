"""Join two evidence snapshots, leaving the earlier one unchanged."""
import csv
from collections import Counter
from pathlib import Path


def read(file):
    with Path(__file__).with_name(file).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify(old, new):
    require([int(r["segment_id"]) for r in old] == list(range(1,41)), "source order")
    aligned = [r for r in old if r["S194_physical_page"]]
    require(len(aligned) == len(new) == 21, "alignment length")
    counts = Counter()
    for i, (r,s) in enumerate(zip(aligned,new)):
        for a,b in [("segment_id","segment_id"),("S194_extracted_line","extracted_line"),
                    ("S194_physical_page","page"),("S194_evidence","prior_layer")]:
            require(r[a] == s[b], (i,a))
        require((int(s["page"]), int(s["red_order"])) == (50+i//7, 1+i%7), i)
        require(s["current_layer"] == "IMAGE_AND_TEXT", i)
        require(s["prior_layer"] == ("IMAGE_AND_TEXT" if i < 7 else "TEXT_ONLY_THIS_ROUND"), i)
        lengths = list(map(int,s["slot_lengths"].split("|")))
        require(lengths == [7]*4, i)
        require((len(lengths),sum(lengths)) ==
                (int(r["S194_verse_count"]),int(r["S194_character_count"])), i)
        counts["verses"] += len(lengths)
        counts["slots"] += sum(lengths)
        counts["new_image_rows"] += s["prior_layer"] != s["current_layer"]
    for key in ("verse_count","character_slots","placeholder_count"):
        counts["HY1392_"+key] = sum(int(r["HY1392_"+key]) for r in old)
    require(counts == dict(verses=84, slots=588, new_image_rows=14,
                           HY1392_verse_count=152, HY1392_character_slots=1064,
                           HY1392_placeholder_count=2), counts)
    return dict(counts)


if __name__ == "__main__":
    print(verify(read("YINCHIGE-STAGE-VERSE-INDEX-R1.csv"),
                 read("YINCHIGE-S194-IMAGE-CHECK-R1.csv")))
