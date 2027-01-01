"""Check the seven pairs in Gongdu XIII. Optional local text stays outside git."""
import argparse
import csv
import hashlib
from pathlib import Path
import re

TABLE = Path(__file__).with_name("GONGDU-V13-ERA-PAIRS-R1.csv")
ORDINALS = "一二三四五六七"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def collate(rows, source):
    text = "".join(source.split())
    start = text.index("至两周时。相法为之一变")
    end = text.index("是为现代之要法也。", start)
    front, back = text[start:end].split("兹将分类详解如下。")
    heads = re.findall(r"(?:至|现在为)([^。]+)。相法为之一变。其用神注重。以"
                       r"([^。]+。[^。]+。[^。]+。[^。]+)。(?:此|是)其[纲刚]要也。", front)
    parts = re.split(r"([一二三四五六七])．", back)
    check(len(heads) == 7 and len(parts) == 15, "missing era")
    for i, (row, (title, words)) in enumerate(zip(rows, heads)):
        part = parts[2*i + 2]
        check(parts[2*i + 1] == ORDINALS[i] and part.startswith(row[3]), row[3])
        check((title, words.replace("。", "／")) == tuple(row[1:3]), title)
        if i < 3:
            body = part.split("其用神则以其", 1)[1]
            terms = re.findall(r"([^。]+)如何。而[知分]其", body)
        else:
            body = part.split("其用神则以", 1)[1]
            terms = re.findall(r"([^。]+)。其人", body)
        check("／".join(terms) == row[4], f"detail {i+1}: {terms}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", type=Path, help="unlabelled S-194 lines 7054–7109")
    args = parser.parse_args()
    with TABLE.open(encoding="utf-8", newline="") as stream:
        header, *rows = csv.reader(stream)
    check(len(rows) == 7 and len(header) == 7, "shape")
    for n, row in enumerate(rows, 1):
        check(len(row) == 7 and row[0] == str(n), "order")
        check(len(row[2].split("／")) == 4, "summary size")
        check(len(row[4].split("／")) == 4 + (n in (1, 3)), "detail size")
    for i, order in [(1, [3, 4, 1, 2]), (3, [1, 2, 4, 3])]:
        a, b = ([x[:2] for x in rows[i][j].split("／")] for j in (2, 4))
        check([a.index(x)+1 for x in b] == order, "reordering")
    if args.text:
        collate(rows, args.text.read_text(encoding="utf-8"))
    digest = hashlib.sha256(TABLE.read_text(encoding="utf-8").encode()).hexdigest()
    check(digest == "6e27261d62b64a6ec88e162252374d7ffb61ac0b5b9b0e0dbf09ae6b7ebe37a7",
          "review any changes against the witnesses")
    print("Gongdu XIII: 7 eras, 28 summary phrases, 30 detail clauses",
          "(source compared)" if args.text else "(table only)")


if __name__ == "__main__":
    main()
