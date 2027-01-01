"""按卷十三的原列次序整理岁次，并与卷十二、卷一已核图签分栏。仅核文本。"""
import argparse
import csv
import io
from collections import defaultdict
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE / 'GONGDU-AGE-INDEX-R1.csv'

# 第295–298页。每行三组按书上次序，简称连列者展开复用名称，保留重复岁数。
GROUPS = [
    (1, 14, '两耳', '295–296',
     '天城2 天城4 人轮10 人轮11', '天廓1 天廓2 天轮8 天轮9',
     '地廓5 地廓6 地廓7 地轮12 地轮13 地轮14'),
    (15, 28, '南岳', '296',
     '南岳16 天庭19 司空22 中正25 印堂28', '火星15 日角17 辅角20 边城23 丘陵26',
     '月角18 辅角21 边城24 冢墓27'),
    (29, 34, '两眉', '296',
     '山林29 繁霞33', '紫炁32 彩霞34', '山林30 凌云31'),
    (35, 40, '两目', '296–297',
     '中阳37 中阴38', '太阳35 少阳39', '太阴36 少阴40'),
    (41, 50, '中岳', '297',
     '山根41 寿上45 准头48', '光殿43 年上44 左颧46 廷尉50',
     '精舍42 右颧47 兰台49'),
    (51, 60, '人中', '297',
     '人中51 食仓54 水星60', '仙库52 禄仓55 法令56 法令57', '仙库53 虎耳58 虎耳59'),
    (61, 68, '承浆', '297–298',
     '承浆61 地库63 金缕66', '地库62 鹅鸭65 归来68', '陂池64 金缕67'),
    (69, 75, '归来', '298',
     '地阁70 颂阁71', '归来69 奴仆72 腮颐74', '奴仆73 腮颐75'),
]
# 这是拟读。底本两处的可见字形和有条件的推导见札记732。
BRANCH_GROUPS = ('子午卯酉', '辰戌丑未', '寅申巳亥')
BRANCHES = '子丑寅卯辰巳午未申酉戌亥'

# 页289–291。按统率词登记。天中、天庭在各自小段中的单岁不在此处推算。
LEADS = [
    (1, 7, '289', '天城', (3, 4)), (8, 14, '289', '人轮', (10, 11)),
    (15, 18, '289', '天中', ()), (19, 21, '289', '天庭', ()),
    (22, 24, '289', '司空', (22,)), (25, 27, '289', '中正', (25,)),
    (28, 30, '289', '印堂', (28,)), (31, 34, '289', '繁霞', (33,)),
    (35, 37, '289–290', '太阴', (36,)), (38, 40, '290', '中阴', (38,)),
    (41, 45, '290', '山根', (41,)), (46, 50, '290', '准头', (48,)),
    (51, 55, '290', '人中', (51,)), (56, 60, '290', '虎耳', (58,)),
    (61, 68, '290', '陂池', (64,)), (69, 75, '290', '地阁', (71,)),
    (76, 99, '291', '子卯午酉', (76, 77, 82, 83, 88, 89, 94, 95)),
]


def branch_options(raw):
    """只设十二支各一次，已能识别的支名不动。"""
    unknown = [c for c in raw if c not in BRANCHES]
    missing = sorted(set(BRANCHES) - set(raw))
    assert len(raw) == len(BRANCHES) and len(set(raw)) == len(raw)
    return [dict(zip(unknown, p)) for p in permutations(missing)]


def check_branch_readings():
    # 物291取四正列岁次序及其后八支，物298取三组，均不录标点和虚词。
    a, b = '子卯午酉丑寅辰已末申戌亥', '子午卯酉辰戍丑末寅申巳亥'
    x, y = branch_options(a), branch_options(b)
    assert len(x) == len(y) == 2
    assert set(x[0]) & set(y[0]) == {'末'}
    joint = [(i, j) for i in x for j in y if i['末'] == j['末']]
    assert joint == [({'已':'巳','末':'未'}, {'戍':'戌','末':'未'})]
    i, j = joint[0]
    assert a.translate(str.maketrans(i)) == BRANCHES[::3] + ''.join(
        c for n, c in enumerate(BRANCHES) if n % 3)
    assert b.translate(str.maketrans(j)) == ''.join(BRANCH_GROUPS)


def check_chin(groups, leads):
    # 札记731。暂借五个外围岁次。两项同组，即使交换，组号也不变。
    outer = {69:'归来', 72:'奴仆', 73:'奴仆', 74:'腮颐', 75:'腮颐'}
    assert all(groups[a][0][1] == s for a, s in outer.items())
    remaining = sorted(set(range(69, 76)) - set(outer))
    assert remaining == [70, 71]
    assert [groups[a] for a in remaining] == [[(1,'地阁')], [(1,'颂阁')]]
    named = {a:leads[a][1] for a in range(69, 76) if leads[a][2]=='列岁'}
    assert named == {71:'地阁'}
    possible = [dict(zip(remaining, order)) for order in permutations(('地阁','颂阁'))]
    assert [d for d in possible if named.items() <= d.items()] == [{70:'颂阁',71:'地阁'}]


def assemble():
    groups = defaultdict(list)
    segments = {}
    for start, end, name, page, *lists in GROUPS:
        assert len(lists) == 3
        for age in range(start, end + 1):
            assert age not in segments
            segments[age] = name, page
        for group, items in enumerate(lists, 1):
            for word in items.split():
                label = word.rstrip('0123456789')
                age = int(word[len(label):])
                assert label and start <= age <= end
                groups[age].append((group, label))
    assert set(segments) == set(range(1, 76))
    assert sum(map(len, groups.values())) == 75
    assert set(segments) - set(groups) == {3}
    assert {k:v for k,v in groups.items() if len(v)>1} == {2:[(1,'天城'),(2,'天廓')]}
    # 地支一位占两岁是待证模型。第298页并未逐岁明列。
    assert sorted(''.join(BRANCH_GROUPS)) == sorted(BRANCHES)
    for age in range(76, 100):
        segments[age] = '地支', '298'
        label = BRANCHES[(age - 76) // 2]
        group, = [i for i, block in enumerate(BRANCH_GROUPS, 1) if label in block]
        groups[age].append((group, label))

    leads = {}
    for start, end, page, name, points in LEADS:
        assert all(start <= age <= end for age in points)
        for age in range(start, end + 1):
            assert age not in leads
            leads[age] = page, name, '列岁' if age in points else ('仅列名' if not points else '段内')
    assert set(leads) == set(segments) == set(range(1, 100))
    assert {i for i in range(76, 100) if groups[i][0][0] == 1} == set(LEADS[-1][-1])
    assert [sum(groups[i][0][0] == g for i in range(76, 100)) for g in (1,2,3)] == [8,8,8]
    with (HERE / 'GONGDU-06-AGE-LABEL-WINDOWS.csv').open(encoding='utf-8') as src:
        chart = {int(x['age']):x['label'] for x in csv.DictReader(src)}
    for age, label in chart.items():
        assert [x for _, x in groups[age]] == [label]
    # 额中、颏部另两处对照窗见札记072。两处都与卷十三同岁异名。
    chart.update({16: "天中", 71: "地阁"})
    assert all(groups[i][0][1] != chart[i] for i in (16, 71))
    assert [groups[i][0][0] for i in (29, 30)] == [1, 3]
    assert [i for i in range(4, 76) if leads[i][2] == '列岁' and groups[i][0][0] != 1] == [36, 58, 64]
    assert [i for i in range(4, 76) if leads[i][2] == '列岁' and groups[i][0][1] != leads[i][1]] == [71]
    check_chin(groups, leads)
    check_branch_readings()
    return groups, segments, leads, chart


def render():
    groups, segments, leads, chart = assemble()
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator='\n')
    out.writerow(['岁次','卷十三段','卷十三页','组与名','编录依据','卷十二页','本段统率名','统率岁说明','卷一图签抽核','校记'])
    notes = {2:'同岁两列', 3:'空位。卷十二天城三四', 16:'图签天中。卷十二前四年统率天中',
             29:'段首作二十九成。下文明列岁', 30:'同为山林而异组',
             36:'统率列第三组', 58:'在虎耳与左虎耳互校。统率列第三组',
             64:'统率列第三组', 70:'卷十二地阁在七十一', 71:'卷十二统率地阁。此处颂阁'}
    for age in range(1, 100):
        evidence = '条列' if age <= 75 else '按支序推排'
        if age == 3:
            evidence = '未列'
        block = '／'.join(f'{g}组{label}' for g,label in groups.get(age, []))
        out.writerow([age, *segments[age], block, evidence, *leads[age], chart.get(age,''), notes.get(age,'')])
    return buf.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='重新生成逐岁表')
    args = parser.parse_args()
    result = render()
    if args.write:
        TARGET.write_bytes(result.encode('utf-8'))
    if TARGET.read_text(encoding='utf-8') != result:
        raise SystemExit('岁次表与分组不一致。请先对校原页。')
    print('1–75 岁重二缺三。统率岁在第三组有 36、58、64，71 同岁异名。地支试排 3×8。')
