"""Recheck row and age comparisons without inferring a person's traits or future."""
import csv
import re
from collections import Counter
from itertools import product
from pathlib import Path

from verify_shuijing_rows_and_shenxiang_segments import count_unanchored

BASE = Path(__file__).resolve().parent


def read(name):
    with (BASE/name).open(encoding='utf-8', newline='') as fp:
        return list(csv.DictReader(fp))


def check_associations():
    old = read('SHUIJING-THIRTEEN-REGION-GROUP-RELATIONS-R1.csv')
    rows = read('SHUIJING-ASSOCIATED-TERMS-SONG-LOCATORS-R1.csv')
    names = [(d['编号'], i, name) for d in old
             for i, name in enumerate(d['后接名目组'].split('／'), 1)]
    assert names == [(d['组'], int(d['组内序']), d['237检索词']) for d in rows]
    indexed = read('SHENXIANG-HY1392-SONG-TO-DIAGRAM-INDEX-R1.csv')
    lookup = {int(k): (i, int(pos)) for i,r in enumerate(indexed,1)
              for k,pos in zip(r['推定图序由内向外'].split(),r['对应歌内起字序零为未直中'].split())}
    assert Counter(d['证据'] for d in rows) == {'同词':9,'未直见':2,'异写':2,'合读候选':1}
    direct = []
    for d in rows:
        assert d['对读说明'] and d['10337复核页'] in ('16','17')
        if d['证据'] == '未直见':
            assert not any(d[k] for k in ('99042歌行','99042歌内起字','歌中所见','HY1392候选号'))
            continue
        n, p = int(d['99042歌行']), int(d['99042歌内起字'])
        assert 1 <= p <= 27 and len(d['歌中所见']) == 2
        h, start = lookup[int(d['HY1392候选号'])]
        assert n == h and (not start or start == p)
        if d['证据'] == '同词':
            assert d['237检索词'] == d['歌中所见']
        direct.append(n)
    assert direct == list(range(1,10)) + [11,12,13]
    assert [d['237检索词'] for d in rows[9:11]] == ['厨竈','井竈']
    anchors = tuple(direct[-3:])
    targets = set(range(10,14))
    surj = [r for r in product(sorted(targets), repeat=5) if set(r)==targets]
    ordered = [r for r in surj if tuple(sorted(r)) == r]
    assert len(ordered) == 4
    assert [r for r in ordered if r[2:] == anchors] == [(10,10,11,12,13), (10,11,11,12,13)]
    assert sum(r[2:] == anchors for r in surj) == 7
    skipped = []
    for i in range(5):
        trial = sorted(targets)
        trial.insert(i,None)
        if tuple(trial[2:]) == anchors:
            skipped.append(i+1)
    assert skipped == [1,2]
    # The additional hypotheses must never overwrite the original literal matches.
    ids = [list(map(int,d['推定图序由内向外'].split())) for d in indexed]
    hits = [list(map(int,d['对应歌内起字序零为未直中'].split())) for d in indexed]
    forced = [44,51,95,56]
    assert [lookup[k] for k in forced] == [(3,0),(13,0),(11,0),(4,0)]
    totals = []
    for upto in range(len(forced)+1):
        extra = set(forced[:upto])
        flags = [[pos or k in extra for k,pos in zip(row,loc)] for row,loc in zip(ids,hits)]
        totals.append(count_unanchored(ids,flags))
    assert totals == [65520,10080,3360,3360,2016]
    return len(rows)


def check_ages():
    old = {int(r['岁次']):r for r in read('GONGDU-AGE-INDEX-R1.csv')}
    data = read('GONGDU-AGE-CHART-AND-TEXT-EXCEPTIONS-R1.csv')
    years = [int(d['岁次']) for d in data]
    assert years == list(range(1,15)) + [15,16,19,22,25,28,41,44,45,48,51,60,61,70,71]
    chart_diffs, song_diffs = [], []
    for d,n in zip(data,years):
        base = old[n]
        assert base['编录依据'] in ('条列','未列')
        names = re.sub(r'[123]组','',base['组与名'])
        assert names == d['卷十三条列简名']
        chief = base['本段统率名'] if base['统率岁说明']=='列岁' else ''
        assert chief == d['十二卷统率明列']
        chart = d['第六页图候选']
        if chart != names:
            chart_diffs.append(n)
        if chart != d['59167流年歌名参照']:
            song_diffs.append(n)
        assert d['六页读者方位'] == ('中' if n>14 else ('右' if n<=7 else '左'))
    assert chart_diffs == [1,2,3,5,6,7,10,16,70,71]
    assert song_diffs == [3,10,70]
    assert data[-2]['59167流年歌名参照'] == '□堂'
    assert data[-1]['十二卷统率明列'] == data[-1]['第六页图候选'] == '地阁'
    assert data[-1]['卷十三条列简名'] == '颂阁'
    # Alternative reading at the two ear boundaries. Hold the other labels fixed.
    by_year = dict(zip(years,data))
    for revised in (False, True):
        values = {n:by_year[n]['第六页图候选'] for n in range(1,15)}
        if revised:
            values.update({3:'天城',10:'人轮'})
        missed_chiefs = [n for n,v in values.items()
                         if (x := by_year[n]['十二卷统率明列']) and x!=v]
        missed_names = [n for n,v in values.items() if by_year[n]['卷十三条列简名']!=v]
        assert missed_chiefs == ([] if revised else [3,10])
        assert missed_names == ([1,2,3,5,6,7] if revised else [1,2,3,5,6,7,10])
    return len(years)


if __name__ == '__main__':
    print(f'PASS: {check_associations()} related terms with conditional order tests, '
          f'{check_ages()} chart and text age checks. No alias or position merges.')
