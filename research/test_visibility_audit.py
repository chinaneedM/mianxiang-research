"""封闭的虚构符号测试。没有图像、身份或真实观察者。"""
import itertools
import unittest
from fractions import Fraction
from visibility_audit import Unit, Reading, pair, classify, agreement

A, B, C = ('甲', '初'), ('乙', '初'), ('甲', '复')
U = Unit('演示', '同次', '区甲', '候选色一', '试行一')


def two(u, panel, far, near, quality='可比'):
    return [Reading(u, *panel, d, v, quality) for d,v in zip(('远','近'), (far, near))]


def example():
    # 代码为预先编排的两距可见性，不代表任何实际人脸。
    units = [Unit(str(i), 'T', '区甲', '候选色一', '试行一') for i in range(1, 11)]
    data = []
    for unit, a, b in zip(units, ('有无','有无','无有','有有','有有','无无'),
                          ('有无','有有','无有','有有','无有','无无')):
        data.extend(two(unit, A, *a))
        data.extend(two(unit, B, *b))
    data.extend(two(units[6], A, '有', '遮挡'))
    data.extend(two(units[6], B, '有', '无'))
    data.extend(two(units[7], A, '无', '无'))
    data.extend(two(units[7], B, '难辨', '无'))
    # 第九项双方均未交；第十项仅乙方缺少可比条件。
    data.extend(two(units[9], A, '有', '有'))
    data.extend(two(units[9], B, '有', '有', '不可比'))
    return agreement(units, pair(units, [A,B], data), A, B)


class Audit(unittest.TestCase):
    def test_grid(self):
        expected = {('有','无'):'浮', ('无','有'):'沉', ('有','有'):'定', ('无','无'):'均未见'}
        options = ('有','无','未采','遮挡','难辨')
        for f,n,q in itertools.product(options,options,('可比','不可比','待核')):
            label, reasons = classify(f,n,q)
            self.assertEqual(label, expected.get((f,n)) if q=='可比' else None)
            self.assertEqual(label is None, bool(reasons))

    def test_no_borrowing(self):
        for field in U.__dict__:
            other = Unit(**{**vars(U), field:'另值'})
            mixed = [two(U,A,'有','有')[0], two(other,A,'有','有')[1]]
            out = pair([U,other], [A], mixed)
            self.assertEqual(out[U,*A], (None, ('近缺行',)))
            self.assertEqual(out[other,*A], (None, ('远缺行',)))
        for panel in [B,C]:
            out = pair([U], [A,panel], [two(U,A,'有','有')[0], two(U,panel,'有','有')[1]])
            self.assertEqual(agreement([U],out,A,panel)['usable'],0)

    def test_no_rows_or_no_variation(self):
        empty = agreement([U], pair([U], [A,B], []), A,B)
        self.assertIsNone(empty['observed'])
        self.assertIsNone(empty['kappa'])
        same = pair([U], [A,C], two(U,A,'无','无')+two(U,C,'无','无'))
        out = agreement([U],same,A,C)
        self.assertEqual(out['observed'],1)
        self.assertIsNone(out['kappa'])

    def test_denominators(self):
        stats = example()
        self.assertEqual((stats['planned'],stats['usable']),(10,6))
        self.assertEqual(stats['excluded'],{'甲':1,'乙':2,'双方':1})
        self.assertEqual(stats['matrix']['浮','定'],1)
        self.assertEqual(stats['matrix']['定','沉'],1)
        self.assertEqual(stats['matrix']['均未见','均未见'],1)
        self.assertEqual(stats['observed'],Fraction(2,3))
        self.assertEqual(stats['expected'],Fraction(1,4))
        self.assertEqual(stats['kappa'],Fraction(5,9))

    def test_reject_ambiguities(self):
        for bad in (['', 'L','R','A','B'], ['人','未知','R','A','B']):
            with self.assertRaises(ValueError):
                Unit(*bad)
        readings = two(U,A,'有','无')
        for bad in [readings*2, two(U,A,'有','猜测'), two(U,B,'有','无'),
                    [readings[0], two(U,A,'有','有','待核')[1]]]:
            with self.assertRaises(ValueError):
                pair([U],[A],bad)
        with self.assertRaises(ValueError):
            agreement([U],{},B,C)


if __name__ == '__main__':
    print('合成记录', example())
    unittest.main()
