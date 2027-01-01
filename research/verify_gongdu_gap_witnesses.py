"""仅核对两个文本的耳段、印堂单格和归来段，不按组次重排。"""
from collections import Counter
from csv import DictReader
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / ('GONGDU-' + name + '-R1.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def check(rows):
    windows = {'1–14': range(1,15), '28': [28], '69–75': range(69,76)}
    samples = {'S-001': [], 'S-187': []}
    for r in rows:
        scope = windows[r['范围']]
        for n in map(int, r['列岁'].split()):
            assert n in scope
            samples[r['见证']].append((r['部名'], n))
    base, alt = samples.values()
    assert len(base) == len(alt) == 22
    assert Counter(base) - Counter(alt) == Counter([('天城',2),('颂阁',71)])
    assert Counter(alt) - Counter(base) == Counter([('天城',3),('颂阁',72)])
    expected = Counter(n for window in windows.values() for n in window)
    for sample, repeat, gap in ((base,2,3), (alt,72,71)):
        actual = Counter(n for _,n in sample)
        assert actual - expected == Counter([repeat])
        assert expected - actual == Counter([gap])
        assert [n for name,n in sample if name=='印堂'] == [28]
    index = []
    for row in read('AGE-INDEX'):
        n = int(row['岁次'])
        if n in expected and row['组与名']:
            index.extend((entry.split('组')[1], n) for entry in row['组与名'].split('／'))
    assert Counter(index) == Counter(base)
    # 仅移动原有一次印堂，不能消掉重号；再加一次印堂也不能。
    moved = Counter(n for _,n in base)
    moved[28] -= 1
    moved[3] += 1
    assert expected - moved == Counter([28]) and moved - expected == Counter([2])
    moved[28] += 1
    assert moved - expected == Counter([2]) and sum(moved.values()) == 23


if __name__ == '__main__':
    check(read('V13-GAP-WITNESSES'))
    print('两组各22项。底本重二缺三，另录重七十二缺七十一。印堂同列二十八。')
