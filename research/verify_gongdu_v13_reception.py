"""卷十三年限篇。默认查录表，可另传S-194和S-559两份无标题正文复验字位。"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORD = '一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 廿一 廿二 廿三'.split()


def read(key):
    with (ROOT / f'GONGDU-{key}-R1.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(rows):
    old = read('AGE-BASES-AND-ENDPOINTS')
    assert len(rows) == len(old) == 23
    offset = 222
    for n, (r, base) in enumerate(zip(rows, old), 1):
        assert str(n) == r['序'] == base['卷十三序'] and r['条'] == base['条']
        assert int(r['起字']) == offset and int(r['字数']) > 0
        offset += int(r['字数'])
        assert r['两端后'] == ('五受' if n == 3 else '正受')
        assert r['结语'] == '应受'
        assert r['加形句名'] == ('合其厄' if 8 <= n <= 11 else '傍厄')
        assert r['顺词'] == {1:'未列',2:'顺应',3:'顺应',17:'顶加'}.get(n, '顺加')
        assert r['反词'] == ('反应' if n <= 3 else '反加' if n <= 14 else '反用')
        assert r['见重厄'] == str(int(5 <= n <= 11))
    assert offset == 2438


def verify_texts(rows, paths):
    pdf, web = (''.join(Path(p).read_text(encoding='utf-8-sig').split()) for p in paths)
    assert len(pdf) == len(web) == 2695
    assert [(i,a,b) for i,(a,b) in enumerate(zip(pdf,web),1) if a!=b] == [
        (570,'干','乾'), (1831,'干','乾'), (2018,'干','乾')]
    assert pdf[:221].count('傍受') == 1 and '正受其气候。应受其形质' in pdf[2437:]
    for text in (pdf, web):
        assert text.startswith('公笃曰。年限者') and text[2437:].startswith('公笃曰。正厄')
        for ordinal, r in zip(ORD, rows):
            start = int(r['起字']) - 1
            part = text[start:start+int(r['字数'])]
            assert part.startswith(ordinal+'．') and part.endswith('应受之厄年也。')
            early, late = part.split(r['两端后']+'之厄年也。')
            assert early.count('为应厄') == 2 and '提前' in early and '提后' in early
            assert r['加形句名'] in late and late.count('应受') == 1
            assert re.findall('顺应|顺加|顶加', late) == ([] if r['顺词']=='未列' else [r['顺词']])
            assert re.findall('反应|反加|反用', late) == [r['反词']]
            assert late.count('重厄') == int(r['见重厄'])


if __name__ == '__main__':
    data = read('V13-RECEPTION')
    check(data)
    if len(sys.argv) == 3:
        verify_texts(data, sys.argv[1:])
        print('两份正文2695字位、三处异文及各条用词核合。')
    elif len(sys.argv) != 1:
        raise SystemExit('传入两份正文，或省略参数只查表。')
    print('年限篇23条与原端点表条序吻合，22正受、1五受，结句23应受。')
