"""Reconcile ten numbered runs. Use --list to display an index without changing the source tables."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# source, subset, section, title column, counts of new entries by physical page
RUNS = [
    ('EYE-CLAUSE-INDEX', '', '目形', '术语候选', {115:2,116:5,117:5}),
    ('V6-EYE-AND-LIGHT-CROSSWALK','E','目相','heading',{117:2,118:10,119:2}),
    ('V6-EYE-AND-LIGHT-CROSSWALK','L','四露','heading',{119:4}),
    ('V6-SHEN-34','','相神','题',{121:8,122:10,123:9,124:7}),
    ('V6-BROW-31','部位','眉部位','排本名',{125:7}),
    ('V6-BROW-31','形式','眉形式','排本名',{125:1,126:11,127:9,128:3}),
    ('V6-NOSE-29','十则','鼻十则','排本题',{131:4,132:6}),
    ('V6-NOSE-29','形式','鼻形式','排本题',{132:3,133:10,134:6}),
    ('V6-EAR-17','六则','耳六则','题',{135:6}),
    ('V6-EAR-17','形式','耳形式','题',{135:3,136:8}),
]
SPANS = {('目形',2), ('目相',2), ('目相',12), ('相神',18), ('眉形式',1),
         ('眉形式',12), ('眉形式',21), ('鼻形式',13), ('耳形式',3)}


def require(test, msg):
    if not test:
        raise ValueError(msg)


def read(source):
    with (ROOT / ('GONGDU-' + source + '-R1.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def audit(loader=read):
    loaded = {s:loader(s) for s in dict.fromkeys(r[0] for r in RUNS)}
    unclaimed = {(s,i) for s, rows in loaded.items() for i in range(len(rows))}
    spans = set()
    result = []
    for source, subset, section, title, pages in RUNS:
        seq = [page for page, count in pages.items() for _ in range(count)]
        n = 0
        for i, r in enumerate(loaded[source]):
            if r.get('组', r.get('v6_id','')[:1]) != subset:
                continue
            n += 1
            if 'v6_id' in r:
                require(r['v6_id'] == f'{subset}{n:02}', section)
                first, last = int(r['first_page']), int(r['last_page'])
            else:
                require(int(r.get('条次', r.get('序'))) == n, section)
                if '起页' in r:
                    first, last = int(r['起页']), int(r['止页'])
                else:
                    pp = [int(p) for p in r['物页'].split('–')]
                    require(len(pp) in (1,2), section)
                    first, last = pp[0], pp[-1]
            require(n <= len(seq) and first == seq[n-1] and last-first in (0,1), (section,n))
            require(r[title].strip() and (source,i) in unclaimed, (source,i))
            unclaimed.remove((source,i))
            if first != last:
                spans.add((section,n))
            result.append((section,n,r[title],first,last))
        require(n == len(seq), section)
    require(not unclaimed and len(result) == 141 and spans == SPANS, (unclaimed, spans))
    # The earlier 129-row table is keyed independently of the new headings.
    legacy = loader('VOLUME-6-NUMBERED-CLAUSE-SPANS')
    require(len(legacy)==129, 'legacy length')
    codes = dict(zip([r[2] for r in RUNS[1:]], 'ELSBMNPAH'))
    names = ['目相条解','目光有四露','相神条解','眉相前段','眉相后段','鼻相前段','鼻相后段','耳相前段','耳相后段']
    labels = dict(zip(codes, names))
    for (section,n,_,start,stop), item in zip(result[12:],legacy):
        require(item['编号'] == f'{codes[section]}{n:02}' and item['分组'] == labels[section], (section,n))
        require([int(item[k]) for k in ('条次','起页','止页')] == [n,start,stop], (section,n))
    return result


if __name__ == '__main__':
    entries = audit()
    if '--list' in sys.argv:
        writer = csv.writer(sys.stdout)
        writer.writerow(['组','序','原表名或候选','起页','止页'])
        writer.writerows(entries)
    else:
        print(f'PASS {len(entries)} numbered contexts / {len(RUNS)} runs / {len(SPANS)} page joins')
