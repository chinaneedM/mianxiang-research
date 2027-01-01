"""Test written orders in supplement IV, 10–14 against the 125 glosses.
No observations or scoring of people. Uses only historical text data.
"""
import csv
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CYCLE = '木火土金水'
SEASONS = dict(zip('春夏秋冬土', '木火金水土'))


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def verify(rows, glosses):
    # First recover the mapping from the gloss column alone. Do not use
    # the pair heading or assume the source data are sorted by season.
    groups = defaultdict(list)
    for r in glosses:
        season = r['时令原字']
        if season in ('三六九全月之土令', '三六九全月'):
            season = '土'
        relation = r['分释形'][0]
        groups[(r['色题原字'][0], SEASONS[season])].append(relation)
    assert len(groups) == 25
    assert all(len(v) == 5 and len(set(v)) == 1 for v in groups.values())
    table = {pair: v[0] for pair, v in groups.items()}
    # Second route, from the direction fixed in note 168.
    for (form, season), found in table.items():
        offset = (CYCLE.index(season) - CYCLE.index(form)) % 5
        assert found == '相旺废囚死'[offset]

    assert [r['条'] for r in rows] == list('10 11 12 13 14'.split())
    assert [r['令'] for r in rows] == list(SEASONS)
    assert [r['首引'] for r in rows] == ['旺者为','吉者为','吉者为','利者为','吉者为']
    assert [r['三引'] for r in rows] == ['不古者为'] + ['不吉者为'] * 4
    sequences = []
    pairs = []
    for r, expected in zip(rows, ['水木火金','木火金土','土金水木','金水木火','火土金水'], strict=True):
        season = r['令行']
        assert season == SEASONS[r['令']]
        forms = r['四形']
        assert forms == expected
        values = ''.join(table[f, season] for f in forms)
        assert values[:2] == '旺相' and len(set(values)) == 4
        sequences.append(values)
        pairs.append(values[2:])
    assert Counter(pairs) == {'死废': 1, '囚死': 1, '死囚': 3}
    # Weak version allows skipping any one term. Strong version keeps
    # the first two terms and omits only the last.
    orders = [''.join(p) for p in permutations('死废囚')]
    weak = {s: sum(s.index(a) < s.index(b) for a,b in pairs) for s in orders}
    strong = {s: pairs.count(s[:2]) for s in orders}
    assert weak == {'死废囚':4,'死囚废':4,'废死囚':3,'废囚死':1,'囚死废':2,'囚废死':1}
    assert max(strong.values()) == 3 and strong['死废囚'] == 1
    # The inverse pair survives even if the doubtful spring label is omitted.
    for j in range(5):
        remaining = pairs[:j] + pairs[j+1:]
        feasible = [s for s in orders if all(s.index(a) < s.index(b) for a,b in remaining)]
        assert bool(feasible) == (j == 1)
    # No forced prefix. Construct all four-item deletions of each
    # five-term order, independently of the pairwise index test.
    scores = {}
    for order in permutations('旺相死废囚'):
        word = ''.join(order)
        options = {word[:i] + word[i+1:] for i in range(5)}
        scores[word] = sum(seq in options for seq in sequences)
    assert {s for s,n in scores.items() if n == 4} == {'旺相死废囚','旺相死囚废'}
    assert max(scores.values()) == 4
    assert Counter(scores.values()) == {0:108, 1:6, 2:1, 3:3, 4:2}
    return weak, strong, Counter(scores.values())


if __name__ == '__main__':
    print(verify(read('GONGDU-V13-FIVE-ORDERS-R1.csv'),
                 read('GONGDU-FIVE-ELEMENT-SEASONAL-CLAUSES-R1.csv')))
