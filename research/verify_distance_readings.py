"""核四条远近观察的主语、次序与两处有色之间的八字。不读取图像或人物。"""
import csv
from pathlib import Path
import xml.etree.ElementTree as ET

if __package__:
    from .visibility_audit import classify
else:
    from visibility_audit import classify

HERE = Path(__file__).resolve().parent
DATA = HERE / 'TIEGUANDAO-AND-GONGDU-DISTANCE-READINGS-R1.csv'
FIG = HERE.parent / 'assets' / 'research' / 'qi-or-color-at-two-distances-r1.svg'


def check_rows(rows):
    """末列依页录字。前列按「比疑此」核对所看对象与远近结果。"""
    assert [(r['出处'], r['物理幅'], r['所看对象']) for r in rows] == [
        ('S-137', '40', '气'), ('S-001', '180', '此色'),
        ('S-001', '180–181', '此色'), ('S-001', '181', '此色')]
    qi, *colors = rows
    assert (qi['近'], qi['远'], qi['按原文次序']) == ('无', '有', '近看無遠看有')
    assert (qi['本段用字'], qi['所配气色']) == ('旺气', '未另配')
    assert [r['本段用字'] for r in colors] == ['浮', '沉', '定']
    assert [r['所配气色'] for r in colors] == ['有色无气', '有气无色', '有气有色']
    printed = ['其远看有此色近看无比色', '远看无比色近看有此色', '其远看有此色近看有此色']
    for r, raw in zip(colors, printed):
        far, near = r['远'], r['近']
        assert r['按原文次序'] == raw
        reading = raw.removeprefix('其').replace('无比色', '无此色')
        assert reading == f'远看{far}此色近看{near}此色'
        assert classify(far, near, '可比') == (r['本段用字'], ())
    assert (qi['远'], qi['近']) == (colors[0]['远'], colors[0]['近'])
    assert qi['本段用字'] != colors[0]['本段用字']


def verify(data=DATA, fig=FIG):
    with data.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    check_rows(rows)
    # 图按远、近排，正文先近后远。两行下的简化排字只比较字序，忽略标点。
    texts = ET.parse(fig).getroot().findall('{http://www.w3.org/2000/svg}text')
    def line(y):
        return [e.text for e in sorted(texts, key=lambda e: int(e.get('x')))
                if e.get('y') == str(y)]
    for i, r in enumerate(rows):
        start = ('《铁关刀》印六' if i == 0 else '《公笃相法》' + r['物理幅'])
        target = '气从骨上起' if i == 0 else r['所看对象']
        label = r['本段用字'] if i == 0 else r['本段用字'] + '，' + r['所配气色']
        assert line(221 + 57*i) == [start, r['远'], r['近'], target, label]
    printed = ''.join(line(580)[1:]).replace(' ', '')
    web = ''.join(line(628)[1:])
    assert printed == '無氣有色即發即敗有氣有色永發不休'
    assert web == '無氣有色永發不休' and printed[:4]+printed[12:] == web
    return rows


if __name__ == '__main__':
    print(f'通过 {len(verify())} 条，陈氏色三条、秦本气一条。')
