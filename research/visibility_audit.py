"""卷八远近判据的文字复算。输入是人工可见性记录，不读图、不估测人生结果。"""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

# 保留可判未见这一对照类，不把它算作第四种古法。
RULE = {
    ('有', '无'): '浮', ('无', '有'): '沉',
    ('有', '有'): '定', ('无', '无'): '均未见',
}
UNCERTAIN = {'未采', '遮挡', '难辨'}
QUALITIES = {'可比', '不可比', '待核'}


@dataclass(frozen=True)
class Unit:
    subject: str
    session: str
    site: str
    color: str
    protocol: str

    def __post_init__(self):
        if not all(isinstance(x, str) and x.strip() and x != '未知'
                   for x in (self.subject, self.session, self.site, self.color, self.protocol)):
            raise ValueError('缺少配对依据，不能以未知值配对')


@dataclass(frozen=True)
class Reading:
    unit: Unit
    observer: str
    repeat: str
    distance: str
    seen: str
    quality: str = '可比'


def classify(far, near, quality):
    """返回判据结果和不能判读的各项原因。"""
    if quality not in QUALITIES or not {far, near} <= ({'有', '无'} | UNCERTAIN):
        raise ValueError('观察词或可比性未定义')
    reasons = [d + v for d, v in (('远', far), ('近', near)) if v in UNCERTAIN]
    if quality != '可比':
        reasons.append(quality)
    return RULE.get((far, near)) if not reasons else None, tuple(reasons)


def pair(planned, panels, readings):
    """完整计划是分母。未交记录、提交了未采和两距均未见分别保存。"""
    planned, panels = tuple(planned), tuple(panels)
    if len(set(planned)) != len(planned) or len(set(panels)) != len(panels):
        raise ValueError('计划单位或评阅轮次重复')
    slots = {}
    for unit in planned:
        for observer, repeat in panels:
            if not observer or not repeat:
                raise ValueError('观察者及轮次须明确')
            slots[unit, observer, repeat] = {}
    for r in readings:
        key = r.unit, r.observer, r.repeat
        if key not in slots or r.distance not in ('远', '近'):
            raise ValueError('计划外条目或距离错误')
        if r.distance in slots[key]:
            raise ValueError('同一单位、观察者、轮次和距离不得重复')
        classify(r.seen, r.seen, r.quality)
        slots[key][r.distance] = r

    result = {}
    for key, bundle in slots.items():
        missing = tuple(d + '缺行' for d in ('远', '近') if d not in bundle)
        qualities = {r.quality for r in bundle.values()}
        if len(qualities) > 1:
            raise ValueError('同一对的可比性标志矛盾')
        if missing:
            other = tuple(r.distance+r.seen for r in bundle.values() if r.seen in UNCERTAIN)
            result[key] = None, missing + other + tuple(qualities - {'可比'})
        else:
            result[key] = classify(bundle['远'].seen, bundle['近'].seen, qualities.pop())
    return result


def agreement(planned, results, panel_a, panel_b):
    """同一次两名观察者，或同一人两轮盲评。以四类计算未加权 Cohen κ。"""
    if (panel_a[0] == panel_b[0]) == (panel_a[1] == panel_b[1]):
        raise ValueError('比较时只能改变观察者或轮次之一')
    units = tuple(planned)
    if len(set(units)) != len(units):
        raise ValueError('分母中有重复单位')
    counts, excluded = Counter(), Counter()
    for unit in units:
        a, b = (results[unit, *panel][0] for panel in (panel_a, panel_b))
        if a is None or b is None:
            excluded['双方' if a is b else ('甲' if a is None else '乙')] += 1
        else:
            counts[a, b] += 1
    n = sum(counts.values())
    out = dict(planned=len(units), usable=n, matrix=counts, excluded=excluded,
               observed=None, expected=None, kappa=None)
    if not n:
        return out
    labels = tuple(RULE.values())
    po = Fraction(sum(counts[x,x] for x in labels), n)
    pe = Fraction(sum(sum(counts[x,y] for y in labels) *
                      sum(counts[y,x] for y in labels) for x in labels), n*n)
    out.update(observed=po, expected=pe, kappa=None if pe == 1 else (po-pe)/(1-pe))
    return out
