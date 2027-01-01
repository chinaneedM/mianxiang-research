"""Textual arithmetic only. Neither facial observations nor individual scores."""
import csv
from fractions import Fraction as Q
from pathlib import Path


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def proportions(table):
    for key, expected in [('F4H', (2, 4, 6)), ('F5', (4, 4, 8))]:
        subset = [r for r in table if r['scheme'] == key]
        weights = []
        for label in ('两耳', '水星', '两颧'):
            row, = [r for r in subset if r['label'] == label]
            weights.append(int(row['points']))
        require(tuple(weights) == expected, (key, weights))
        ear, mouth, cheek = weights
        # For any positive common factor k, k*cheek >= 9.5 rounded to 10,
        # k*mouth <= 4.5 rounded to 4 or less. Give both ends the tie.
        lower = Q(19, 2 * cheek)
        upper = min(Q(7, 2 * ear), Q(9, 2 * mouth))
        require(lower > upper, (key, lower, upper))
        print(key, 'k at least', lower, 'but at most', upper)
        print('exact cheeks imply ear and mouth', Q(10*ear, cheek), Q(10*mouth, cheek))
        for denominator in ([100, 70] if key == 'F4H' else [100]):
            values = [Q(100*w, denominator) for w in weights]
            require(round(values[-1]) != 10, (key, values))
            print(key, denominator, *values)


def fractions():
    # Hypothesis: both nouns for loss denote fractions of one initial stock.
    scenarios = {(axis, multiplier): amount * multiplier
                 for axis, amount in [('横', Q(1, 3)), ('直', Q(2, 3))]
                 for multiplier in (Q(1, 2), Q(1), Q(2))}
    overflow = {k: v for k, v in scenarios.items() if v > 1}
    require(overflow == {('直', 2): Q(4, 3)}, overflow)
    require(scenarios['直', 2] == 2 * scenarios['横', 2], scenarios)
    print('horizontal and vertical; half, base, double:', *scenarios.values())


if __name__ == '__main__':
    path = Path(__file__).with_name('GONGDU-MEASUREMENT-WEIGHT-TRANSCRIPTION-R1.csv')
    with path.open(encoding='utf-8', newline='') as f:
        proportions(list(csv.DictReader(f)))
    fractions()
    print('PASS')
