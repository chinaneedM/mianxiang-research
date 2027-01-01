"""Check the transcription, label order and offsets in notes 618–619."""
import csv
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def table(name):
    with (ROOT / f"GONGDU-{name}-R1.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert all(None not in r and None not in r.values() for r in rows)
    return rows


def check():
    rows = table("V10-UPPER-FACE-SCOPE")
    scope = {r["id"]: r for r in rows}
    assert len(rows) == len(scope) == 15
    for top, bottom, shared in (("C02", "C04", "司空"), ("D1", "D4", "天庭"),
                                ("D2", "D5", "边城")):
        assert scope[top]["end"] == scope[bottom]["start"] == shared
    assert scope["C04"]["end"] == scope["D4"]["end"] == "中正"
    assert scope["G1"]["end"] == scope["C02"]["end"]
    assert scope["G2"]["end"] == scope["C03a"]["end"] == "边城之中段"
    assert scope["C03b"]["start"] == scope["H03b"]["end"] == "边城"
    assert scope["H03a"]["limit"] == "边城在中"
    paths = {r["id"]: (r["relation"], r["end"]) for r in rows if r["kind"] == "气色"}
    assert paths == {"D1p": ("下至", "印堂"), "D2p": ("横过", "印堂")}
    assert not any(r["kind"] == "部位" and r["end"] == "印堂" for r in rows)

    entries = {r["entry"]: r for r in table("242-251-ENTRIES")}
    for key in ("D1", "D2", "D4", "D5"):
        assert scope[key]["name"] == entries[key]["article"]
        assert scope[key]["page"].split("-")[0] == entries[key]["page"].split("-")[0]

    for page, expected in [(239, [("7.5", "23.5"), ("6.75", "24.75")]),
                           (241, [("6", "20"), ("6", "20")])]:
        labels = table(f"{page}-LABELS")
        assert not any(r["reading"] == "边城" for r in labels)
        middle = [r for r in labels if r["reading"] in ("祖脉", "前卫", "元首")]
        assert [r["reading"] for r in sorted(middle, key=lambda r: Decimal(r["y_pt"]))] == [
            "祖脉", "前卫", "元首"]
        pair = [r for r in labels if r["reading"] in ("祖气", "天门")]
        assert len(pair) == 4
        for (side, sign), (dx, dy) in zip([("左", 1), ("右", -1)], expected):
            a, b = sorted((r for r in pair if r["viewer_side"] == side),
                          key=lambda r: Decimal(r["y_pt"]))
            assert (a["reading"], b["reading"]) == ("祖气", "天门")
            assert sign * (Decimal(b["x_pt"]) - Decimal(a["x_pt"])) == Decimal(dx)
            assert Decimal(b["y_pt"]) - Decimal(a["y_pt"]) == Decimal(dy)
    third = [r["reading"] for r in table("253-LABELS") if r["reading"] in ("祖气", "天门")]
    assert third == ["天门", "天门"]
    print("Upper face: 15 rows, 2 midline joins, 2 paths and 4 paired offsets verified.")


if __name__ == "__main__":
    check()
