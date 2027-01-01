"""Bounded comparison of twenty-seven entries. No facsimiles or source dump needed in Git."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
MARKS = ("疾厄流连类详解", "疾厄暂时类详解")
REF = "77953cfc686191cb3a92a7d11268577f8366ea56b9e6f06ef20e4ced5c444ae7"
OTHER = "85a679885674b11c9e9a0b8d9f86efba2586c4cc0ae3fe716222943e57582f26"


def table(stem):
    with (HERE / f"GONGDU-{stem}-R1.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(rows):
    base = table("V10-SIX-FU-SEASON")
    assert len(rows) == len(base) == 27
    keys = [r["entry"] for r in rows]
    assert keys == [r["entry"] for r in base]
    assert [r["article"] for r in rows] == [r["article"] for r in base]
    for layer, expected in (("194", (19, 21)), ("824", (19, 20))):
        values = [r["sequence_"+layer] for r in rows]
        assert all(v == "-" or re.fullmatch(r"(?:[内外]因)+", v) for v in values)
        assert tuple("".join(values).count(t) for t in ("内因", "外因")) == expected
        assert {k for k, v in zip(keys, values) if v == "-"} == ({"D3"} if layer == "194" else {"D3", "T3"})
    assert [r["entry"] for r in rows if r["sequence_194"] != r["sequence_824"]] == ["T3"]
    assert [r["sequence_194"] for r in rows if r["entry"] in ("D2", "T2")] == [
        "内因外因内因外因内因", "内因内因外因"]
    multiple = {r["entry"]: r["reading_194"] for r in rows if len(r["sequence_194"]) > 2}
    assert multiple == {"D2":"并列", "D6":"内多外少", "D7":"并列", "D10":"内多外少",
                        "D11":"各半", "L8":"并列", "L9":"并列", "L10":"并列",
                        "L11":"内多外少", "T2":"先内后牵外"}
    for r in rows:
        k, value = r["entry"], r["sequence_194"]
        if k not in multiple:
            label = {"L5":"内因居多", "T1":"内因居多", "L2":"外因居多", "D3":"未明写"}.get(k, "单列"+value)
            assert r["reading_194"] == label
    assert Counter(r["entry"][0] for r in rows) == {"D":11, "L":12, "T":4}


def split(text, arabic):
    assert all(text.count(m) == 1 for m in MARKS)
    left, rest = text.split(MARKS[0])
    center, right = rest.split(MARKS[1])
    pattern = r"([0-9]+)[.、·]" if arabic else r"([一二三四五六七八九十]+)．"
    order = "一 二 三 四 五 六 七 八 九 十 十一 十二".split()
    parts = []
    for size, group in zip((11, 12, 4), (left, center, right)):
        fields = re.split(pattern, group)
        assert fields[0] == ""
        assert fields[1::2] == ([str(n+1) for n in range(size)] if arabic else order[:size])
        parts.extend(fields[2::2])
    assert len(parts) == 27 and parts[-1].endswith("不足月故也。")
    return parts


def compare(rows, stream):
    chunks = {key: [] for key in ("194", "824", "845", "846")}
    for line in stream:
        key, body = line.rstrip("\r\n").split("\t", 1)
        chunks[key].append(body)
    texts = {key: "".join(lines) for key, lines in chunks.items()}
    assert texts["194"] == texts["845"] == texts["846"], "text family changed"
    for key, text in texts.items():
        arabic = key == "824"
        parts = split(text, arabic)
        for row, part in zip(rows, parts):
            found = "".join(re.findall(r"[内外]因", part)) or "-"
            assert found == row["sequence_824" if arabic else "sequence_194"], (key, row["entry"])
        assert "内属" in parts[2] and "隐忧" in parts[2]
        assert "牵动外因" in parts[24]
        assert ("为外因之病" in parts[25]) != arabic
        assert len(text) == (7836 if arabic else 7844)
        assert hashlib.sha256(text.encode()).hexdigest() == (OTHER if arabic else REF)
    print("Input line counts", {key: len(lines) for key, lines in chunks.items()})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    rows = table("V10-CAUSE-WORDS")
    check(rows)
    if sys.argv[1:] == ["--stdin"]:
        compare(rows, sys.stdin)
    elif sys.argv[1:]:
        raise SystemExit("expected --stdin or no arguments")
    print("PASS: 27 entries. Input texts checked:", bool(sys.argv[1:]))
