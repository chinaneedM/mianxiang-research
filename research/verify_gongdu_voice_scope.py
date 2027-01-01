"""Verify textual comparisons, never score people or infer traits."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / f'GONGDU-{name}-R1.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def audit(anchors, voices, chart):
    assert [a['编号'] for a in anchors] == list('ABCDEFGHIJKL')
    assert [a['物页'] for a in anchors] == ['47'] + ['275']*3 + ['276']*5 + ['280','281','281']
    assert all(all(a.values()) for a in anchors)
    words = {a['编号']:a['原文短语'] for a in anchors}
    han = {(r['组'],r['项名']):r['定位短语'] for r in read('HAN-ZHUO-ELEVEN')}
    for key, pair in [('A',('卷二寒','声')),('D',('卷十二寒','声音')),('E',('卷十二浊','声音'))]:
        assert words[key] == han[pair]
    for term, keys in [('破锣','EGJ'),('漫散','GI'),('散漫','D'),('又名','J'),('先尽','K')]:
        assert ''.join(k for k,w in words.items() if term in w) == keys
    assert words['B'].endswith('嘶破') and words['F'].startswith('言语')
    assert words['H']=='豹声狼声' and words['L']=='字句含糊'
    forms = '木火土金水'
    pairs = {}
    for n, heading in [('6','撕破'), ('8','不聚'), ('9','浊杂')]:
        block = [v for v in voices if v['条序']==n]
        assert len(block)==5 and {v['形行'] for v in block}==set(forms)
        for v in block:
            assert v['小题']==heading
            if n=='6':
                assert v['承句']=='嘶破'
            end = v['结语']
            assert ('减少' in end) != ('得分数' in end)
            degree = end.split('之')[-1].removesuffix('也。')
            assert degree in {'最多','多','次','最少','少'}
            pairs[n,v['形行']] = ('减' if '减少' in end else '得') + degree
    def differing(a,b):
        return ''.join(f for f in forms if pairs[a,f][0] != pairs[b,f][0])
    assert differing('6','8')=='火水'
    assert differing('6','9')=='木火土金'
    assert differing('8','9')=='木土金水'
    assert all(pairs['6',f]!=pairs['8',f] for f in forms)
    for i,f in enumerate(forms,1):
        group = chart.find(f".//*[@id='form-{i}']")
        assert [t.text for t in group.findall('{*}text')] == [f]+[pairs[n,f] for n in '689']


if __name__=='__main__':
    audit(read('V12-VOICE-SCOPE'),read('VOICE-FORM-CLOSINGS'),
          ET.parse(HERE.parent/'assets/research/gongdu-v12-voice-scope-r1.svg'))
    print('12 anchors, 15 closures, 3 pair comparisons and 5 figure columns checked.')
