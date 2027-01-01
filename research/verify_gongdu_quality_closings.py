"""Check textual units and source joins. Optional input is the three numbered line extracts."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / ('GONGDU-' + name + '-R1.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def phrases():
    # Expand the first heading with two internal closures, leaving the register intact.
    endings = read('QUALITY-ENDINGS')
    rows = []
    for n in ('6460','6463'):
        rows.append(dict(收语='皆得分数之多也', S194行=n, S234行='21', S865行='77'))
    for r in endings:
        rows.append(dict(r, 收语=r['收束原文'].split('。')[0]))
    assert len(rows) == 17
    assert [r['收语'].count('得分数') for r in rows] == [1]*10 + [0]*7
    assert [r['收语'].count('减少分数') for r in rows] == [0]*10 + [1]*7
    return rows


def check(forms, svg):
    voices = [r for r in read('VOICE-FORM-CLOSINGS') if r['小题'] == '清秀']
    assert len(voices) == 5 and ''.join(r['形'] for r in forms) == '金木土水火'
    by_form = {v['形行']: v for v in voices}
    for f in forms:
        v = by_form[f['形']]
        match = re.fullmatch(r'此(得|为减少)分数之(最少|多|尤多)也。', v['结语'])
        assert match, v
        direction = '得' if match[1]=='得' else '减'
        assert v['结语页'] == '278'
        g = svg.find(".//*[@id='voice-" + v['段次'] + "']")
        assert [t.text for t in g if t.tag.endswith('}text')] == [f['形'], f['物274比声'].replace('而',''), '得多', direction+match[2]]
    assert Counter(v['形行'] for v in voices if '减少' in v['结语']) == Counter('水土')
    for key, label in [('cc','贵'),('cz','尤贵'),('zc','夭'),('zz','贱')]:
        assert svg.find(".//*[@id='cell-" + key + "']").text == label

def collate(rows, path):
    # Lnn: HTML line or Lnn@Pxx: PDF line. Only closing phrases are normalized.
    lines = {}
    for line in path.read_text(encoding='utf8').splitlines():
        num, body = line.split(': ', 1)
        lines[int(num[1:].split('@')[0])] = body
    convert = str.maketrans('數為減嚴勻濁殘陋惡','数为减严匀浊残陋恶')
    for key in ('S194行', 'S234行', 'S865行'):
        anchors = sorted({n for r in rows for n in map(int,r[key].split('–'))})
        last = 0
        full = ''.join(lines[n] for n in range(6458,6532)) if key=='S194行' else ''.join(lines[n] for n in anchors)
        full = full.translate(convert).replace(' ','')
        assert full.count('分数') == 17
        for r in rows:
            source = ''.join(lines[int(n)] for n in r[key].split('–')).translate(convert)
            assert r['收语'] in source, (key,r['范围'],r['品目'])
            last = full.index(r['收语'],last) + len(r['收语'])
        connectors = re.findall(r'([形神气氣音色肉骨血筋纹紋])([合含])([形神气氣音色肉骨血筋纹紋])不足',full.translate(str.maketrans('氣紋','气纹')))
        assert connectors == list(zip('形神气音色肉骨血筋纹','合合合合合含合合合合','神气音色肉骨血筋纹形'))
    print('Three digital texts checked in order, 17 closing phrases each.')

if __name__ == '__main__':
    data = phrases()
    chart = ElementTree.parse(ROOT.parent / 'assets/research/gongdu-v12-qing-r1.svg')
    check(read('QING-VOICE-PARALLELS'), chart)
    if len(sys.argv)>1:
        collate(data, Path(sys.argv[1]))
    print('15 headings, 17 phrases, 5 voice pairs and 4 cells verified.')
