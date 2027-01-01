"""Reconcile mouth rows and test three common denominators for ears + mouth."""
import csv
from fractions import Fraction
from pathlib import Path


def load(name):
    with Path(__file__).with_name('GONGDU-' + name + '-R1.csv').open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def main():
    old = load('VOLUME-7-NUMBERED-CLAUSE-SPANS')[:19]
    rows = load('V7-MOUTH-19')
    check(len(old)==len(rows)==19, 'count')
    for j, (a,b) in enumerate(zip(old,rows)):
        check([a[k] for k in ['编号','分组','条次','起页','止页']] ==
              [b[k] for k in ['旧表号','组','序','物页','物页']], a)
        check(b['题名'] and int(b['物页']) == (137 if j<6 else 138 if j<17 else 139), b)
    table = load('MEASUREMENT-WEIGHT-TRANSCRIPTION')
    for scheme,total in [('F4H',70),('F5',100)]:
        subset = [r for r in table if r['scheme']==scheme]
        check(sum(int(r['points']) for r in subset)==total, scheme)
        check(all(int(r['declared_total'])==total for r in subset), scheme)
    target = (3,4)
    matches = []
    for scheme, base in [('F4H',100),('F4H',70),('F5',100)]:
        values = []
        for name in ['两耳','水星']:
            item, = [r for r in table if r['scheme']==scheme and r['label']==name]
            values.append(Fraction(int(item['points'])*100, base))
        nearest = tuple(round(v) for v in values)
        print(scheme, base, [str(v) for v in values], nearest)
        matches.append((tuple(values)==target, nearest==target))
    check(matches==[(False, False)]*3, matches)
    print('PASS 19 rows and 3 denominator tests')


if __name__ == '__main__':
    main()
