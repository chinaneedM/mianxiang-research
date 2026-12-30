"""Check that web readings are kept apart from the existing PDF label transcriptions."""
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHARTS = {177: '17-1', 223: '20-1', 239: '20-2', 241: '20-3', 253: '23-1'}


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify():
    baseline = {(p, r['id']): r for p in CHARTS for r in read(f'GONGDU-{p}-LABELS-R1.csv')}
    expected = {k for k, r in baseline.items() if r['relation'] in {'疑读','异字'}}
    rows = read('GONGDU-FIVE-WEB-CHARTS-READINGS-R1.csv')
    by_id = {(int(r['对应页']), r['键']): r for r in rows}
    assert len(baseline) == 184 and len(by_id) == len(rows) == 52
    assert len(expected) == 41 and {k for k,r in by_id.items() if r['选入']=='原表疑异'} == expected
    for (p, key), r in by_id.items():
        old = baseline[p, key]
        assert (r['画面侧'], r['旧录'], r['旧标记']) == (old['viewer_side'], old['reading'], old['relation'])
        assert r['来源'] == ('S-524' if p == 177 else 'S-202')
        assert r['图文件'] == CHARTS[p] + '.jpg'
        assert r['选入'] == ('原表疑异' if (p,key) in expected else '对照')
        assert r['网页读法'] and r['理由'] and r['辨识'] in {'可辨','暂读','存疑'}
    assert Counter(by_id[k]['辨识'] for k in expected) == {'可辨':24,'暂读':15,'存疑':2}

    def pair(page, prefix):
        return tuple(by_id[page,prefix+side]['网页读法'] for side in 'LR')

    assert pair(223,'P08') == ('肺管','肝管')
    assert pair(223,'P13') == ('膜','腸')
    assert pair(223,'P14') == ('小腸','大腸')
    assert pair(239,'P06') == pair(241,'P06') == ('樞','機')
    assert pair(239,'P08') == ('元后','元后')
    assert pair(241,'P10') == ('玄武','玄武') and pair(253,'P06') == ('元武','元武')
    assert pair(177,'P21') == ('懸□','懸□')
    assert by_id[177,'P05R']['旧录'] == '罗□' and by_id[177,'P05R']['辨识'] == '暂读'
    return len(expected), len(rows) - len(expected)


if __name__ == '__main__':
    n, m = verify()
    print(f'PASS: five web charts, {n} previously flagged labels, {m} comparison labels.')
