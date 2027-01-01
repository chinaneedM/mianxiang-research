"""Audit only textual variation. Optional positional files: S524 S190 S186 S191.
Each UTF-8 file has two lines, the numbered series only, keeping punctuation.
No source texts are distributed. See research note 511 for extraction boundaries.
"""
import argparse
import csv
import hashlib
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "GONGDU-V8-FOUR-WEB-VARIANTS-R1.csv"
FP = ROOT / "GONGDU-V8-FOUR-WEB-DIGESTS-R1.csv"
ORDER = ("524", "190", "186", "191")
CHAPTERS = ("部位", "秘诀")
HEADER = ("series", "entry", "pos524", "pos_in_entry", "S524", "S190", "S186", "S191")
DIGEST = ("series", "source", "length", "entries", "sha256")
GAP = "∅"


def diff(x, y):
    """One-way alignment. Fail closed on any new insertion or multi-character edit."""
    edits = {}
    for op, i, j, k, l in SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        assert j-i == 1 and l-k in (0, 1), (op, i, j, k, l)
        edits[i] = y[k:l] or GAP
    return edits


def collate(paths):
    texts = []
    for path in paths:
        pair = ["".join(line.split()) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        assert len(pair) == 2
        texts.append(pair)
    rows, fingerprints = [], []
    for h, group in enumerate(zip(*texts)):
        label, base = CHAPTERS[h], group[0]
        for code, s in zip(ORDER, group):
            assert s.startswith("一．天岳华盖") and s.count("．") == 25-h
            assert s.endswith(("而成疤痕之类也。", "而成残废也。")[h])
            fingerprints.append([label, code, str(len(s)), str(s.count("．")), hashlib.sha256(s.encode()).hexdigest()])
        changes = [diff(base, s) for s in group]
        for i in sorted(set().union(*changes)):
            n = base[:i].count("．")
            rows.append([label, str(n), str(i+1), str(i-base.rfind("．", 0, i)),
                         *(m.get(i, base[i]) for m in changes)])
    return rows, fingerprints


def check(rows, fps):
    assert [(r[0], r[1]) for r in fps] == [(h, k) for h in CHAPTERS for k in ORDER]
    for h, label in enumerate(CHAPTERS):
        part = [r for r in rows if r[0] == label]
        group = fps[4*h:4*h+4]
        assert all(r[3] == str(25-h) and len(bytes.fromhex(r[4])) == 32 for r in group)
        assert group[2][4] == group[3][4] and len({r[4] for r in group}) == 3
        assert [int(r[2]) for r in group] == ([1544,1544,1537,1537], [4160,4160,4145,4145])[h]
        assert len(part) == (10,41)[h]
        positions = [int(r[2]) for r in part]
        assert positions == sorted(set(positions))
        assert all(1 <= int(r[1]) <= 25-h and 1 <= int(r[3]) < int(r[2]) <= int(group[0][2]) for r in part)
        assert all(r[6] == r[7] and len(set(r[4:])) == 2 for r in part)
        assert all(r[5].translate(str.maketrans("陽陰婬", "阳阴淫")) == r[4] for r in part)
        assert sum(r[4] != r[5] for r in part) == (3,8)[h]
        assert Counter(r[4] for r in part if r[6] == GAP) == Counter(("谋"*5+"贼运", "谋"*13+"贼诚")[h])
        assert Counter((r[4], r[6]) for r in part if r[6] not in (GAP,r[4])) == (
            Counter(), Counter({("绦","绛"):17, ("他","它"):1}))[h]
    assert len(rows) == 51 and len(fps) == 8


def read(path, head):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        assert next(reader) == list(head)
        result = list(reader)
    assert all(len(r) == len(head) for r in result)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("texts", nargs="*")
    args = cli.parse_args()
    saved = read(SITE, HEADER), read(FP, DIGEST)
    check(*saved)
    if args.texts:
        assert len(args.texts) == 4 and collate(args.texts) == saved
    print("PASS 49 entries, 51 sites, 18 mou gaps, 17 colour variants",
          "with source comparison" if args.texts else "index only")
