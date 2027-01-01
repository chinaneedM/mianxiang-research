"""Audit textual units and printed label positions, not points on a face."""
from pathlib import Path
import csv
import re
import sys

ROOT = Path(__file__).resolve().parent


def read(stem):
    with (ROOT / f"GONGDU-{stem}-R1.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def measure(labels):
    center = labels["M04"]
    assert center["entry"] == "L1" and int(center["x_pt"]) == 258
    for idx, article, dx, y in [("04", "T1", 15, 400), ("07", "L6", 15, 439), ("08", "L7", 20, 467)]:
        for side, sign in [("L", -1), ("R", 1)]:
            r = labels["P" + idx + side]
            assert r["entry"] == article and int(r["y_pt"]) == y
            assert int(r["x_pt"]) - int(center["x_pt"]) == sign * dx
    assert labels["M05"]["entry"] == "L2" and int(labels["M05"]["x_pt"]) == 258
    assert (int(center["y_pt"]), int(labels["M05"]["y_pt"])) == (436, 461)


def check(rows, text=None):
    assert [r["entry"] for r in rows] == ["L6"] * 5 + ["L7"] * 4
    assert [r["page"] for r in rows] == ["248"] * 5 + ["249"] * 4
    assert [r["close"] for r in rows if r["role"].startswith("三种")] == ["伤阴病", "阴亏病", "血亏病"]
    assert [r["extra"] for r in rows if r["lead"] == "青黑交集"] == ["有筋高露", "无露筋"]
    assert len({(r["entry"], r["lead"], r["extra"]) for r in rows}) == 9
    if text is None:
        return
    for article in ("L6", "L7"):
        body = text[article]
        parts = re.split("如发现|如有|如(?=黄白紫润)", body)[1:]
        selected = [r for r in rows if r["entry"] == article]
        assert len(parts) == len(selected)
        for part, r in zip(parts, selected):
            assert part.startswith(r["lead"]) and r["close"] in part
            if r["extra"] != "无":
                assert r["extra"] in part and part.index(r["extra"]) < part.index(r["close"])
    assert "浮腻沉暗两种" in text["L6"] and "伤阴而阴亏血亏三种" in text["L6"]
    assert "邪使其正" in text["L7"] and "饮料不查" in text["L7"]


if __name__ == "__main__":
    measure({r["id"]: r for r in read("241-LABELS")})
    bodies = None
    if sys.argv[1:] == ["--stdin"]:
        data = {}
        for line in sys.stdin:
            n, body = line.rstrip("\r\n").split("\t", 1)
            assert int(n) not in data
            data[int(n)] = "".join(body.split())
        assert set(data) == set(range(5875, 5890))
        bodies = {k: "".join(data[i] for i in range(a, b))
                  for k, a, b in [("L6", 5875, 5885), ("L7", 5885, 5890)]}
    elif sys.argv[1:]:
        raise SystemExit("expected --stdin or no arguments")
    check(read("V10-GOUCHEN"), bodies)
    print("PASS 3 label pairs, 9 textual units. Source matched:", bodies is not None)
