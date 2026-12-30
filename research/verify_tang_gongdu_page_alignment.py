"""Check physical page anchors, section boundaries and the order of the 11 items."""
from pathlib import Path
from collections import Counter
import csv

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def verify():
    old = read("TANG-GONGDU-SECOND-FIGURE-TEXT-CROSSWALK-R1.csv")
    rows = read("TANG-GONGDU-S221-AND-S206-PAGE-ALIGNMENT-R1.csv")
    assert [r["id"] for r in rows] == [r["id"] for r in old] == [f"M{i:02}" for i in range(1, 12)]
    assert sum(int(r["图签处数"]) for r in old) == 18  # S-206 only
    assert [r['id'] for r in rows if r['唐书所据层'] == '附说'] == ['M08']
    assert [r['id'] for r in rows if r['陈书关系字'] == '王系'] == ['M02', 'M11']
    assert Counter(r["陈书关系字"] for r in rows) == {'正系': 9, '王系': 2}
    # The observed locations are recorded independently for each impression.
    locations = {
        '221': [(153,153),(154,154),(154,154),(154,155),(154,154),(155,155),
                (155,156),(157,157),(155,155),(155,155),(155,156)],
        '206': [(117,117),(118,118),(118,118),(118,118),(118,118),(118,119),
                (119,119),(120,120),(119,119),(119,119),(119,119)],
    }
    for witness, spans in locations.items():
        assert [(int(r[witness+'起页']), int(r[witness+'止页'])) for r in rows] == spans
        # Only within the pages actually inspected. Never extrapolate to locate another edition.
        offset = {'221': 106, '206': 81}[witness]
        for r, (first, last) in zip(rows, spans):
            print_pages = '–'.join(str(p-offset) for p in range(first, last+1))
            assert r[witness+'印页'] == print_pages
    assert [(int(r['陈书220起行']), int(r['陈书220止行'])) for r in rows] == [
        (8,9),(9,10),(10,10),(10,11),(11,12),(12,12),(12,13),(13,14),(14,14),(14,15),(15,16)]
    for prev, r in zip(old, rows):
        assert prev['历史配属词'] == r['分项'] and prev['S001_第二图式页'] == '220'
        assert prev['S001_关系原字'] == r['陈书关系字']
        assert r['221正文位置'] and r['比较保留项']
    return len(rows)


if __name__ == '__main__':
    print(f'PASS: {verify()} ordered text items, two separately paged witnesses, two 王系 readings.')
