"""Compare the D3–5 wording with the second group of twelve in volume XI."""
from collections import Counter, defaultdict
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent


def read(key):
    with (ROOT / f'GONGDU-{key}-R1.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert all(None not in r and None not in r.values() for r in rows)
    return rows


def check():
    rows = read('V10-V11-THREE-ENTRIES')
    d = {r['entry']: r for r in read('V10-SIX-FU-SEASON')}
    h = {r['键']: r for r in read('V11-TWO-TWELVES')}
    by = defaultdict(list)
    for r in rows:
        key = r['条']
        assert all(r.values())
        if key in d:
            name, pp = d[key]['article'], d[key]['page']
        else:
            name = h[key]['乙分题']
            pp = h[key]['乙起页'] + '-' + h[key]['乙止页']
        assert name == r['名']
        assert set(r['页'].split('-')) <= set(pp.split('-'))
        by[key].append(r['定位词'])
    assert dict(by) == {
        'D3': '紫润 黄明 红赤 青腻浮滑 黑黯枯滞 黑惨枯滞'.split(),
        'D4': '黄明紫润 青浮滑腻 黑惨黯滞 红示'.split(),
        'D5': '黄明紫润 滑腻红赤 黑惨黯枯'.split(),
        'H01': '黄明紫润 彤云晚霞 静润充足 红燥 赤滞 黑黯 枯惨 腻白 黑暗尘滞 黑黯尘滞'.split(),
        'H09': '赤红 黑黯惨滞'.split(), 'H03': '枯惨腻 红赤 黑黯'.split()}
    assert [(r['范围'],r['定位词']) for r in rows if r['范围'] != '本部'] == [
        ('四维至印堂','黑暗尘滞'), ('四维不至印堂','黑黯尘滞')]
    same, reordered = [], []
    for a, b, label, n in [('D3','H01','元首',1),('D4','H09','前卫',1),('D5','H03','天门',2)]:
        for page, k in [(241,a),(253,b)]:
            marks = [r for r in read(f'{page}-LABELS') if r['entry'] == k]
            assert len(marks) == n and {r['reading'] for r in marks} == {label}
        for x in by[a]:
            for y in by[b]:
                if x == y:
                    same.append((a,x))
                elif Counter(x) == Counter(y):
                    reordered.append((a,x,y))
    assert not same and reordered == [('D4','黑惨黯滞','黑黯惨滞')]
    assert Counter('红赤') == Counter(by['H09'][0])
    assert [i for i,(x,y) in enumerate(zip(*by['D3'][-2:]),1) if x != y] == [2]
    assert [(r['陈栏'],r['修饰'],r['物240喻体']) for r in read('V10-FIVE-COLOR-SIMILES')
            if r['陈色']=='黑'] == [('正','明润','乌鸦之翎羽'),('不正','惨滞','地灰之浸湿')]
    assert [(r['entry'],r['phrase']) for r in read('V10-BLACK-PHRASES')
            if r['entry'] in ('D3','D4')] == [('D3',x) for x in by['D3'][-2:]] + [('D4',by['D4'][2])]
    print('D3–5 OK | 13 + 15 heads, 8 labels, exact 0, reordered 1, paths 2')


if __name__ == '__main__':
    check()
