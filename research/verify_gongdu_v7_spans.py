"""Compare focused indexes with the earlier page spans. No subject data."""
import csv
from pathlib import Path


def read(stem):
    path = Path(__file__).with_name('GONGDU-' + stem + '-R1.csv')
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def verify(rows, original, ids, titles, crossings):
    def check(condition, why):
        if not condition:
            raise ValueError(why)
    check([r['编号'] for r in rows] == ids, 'number or order')
    check([r['题名'] for r in rows] == titles.split(), 'heading')
    check([r['编号'] for r in rows if r['起页'] != r['止页']] == crossings, 'span')
    selected = [r for r in original if r['编号'] in ids]
    check(len(selected) == len(rows), 'old length')
    for new, old in zip(rows, selected):
        for key in ('编号', '分组', '条次', '起页', '止页'):
            check(new[key] == old[key], (key, new))
        check(None not in new and new['分辨条件'] and new['资料限制'], new)
    print('PASS', ids[0], ids[-1], len(rows), 'across pages', crossings)


if __name__ == '__main__':
    source = read('VOLUME-7-NUMBERED-CLAUSE-SPANS')
    verify(read('V7-HAIR-16'), source, [f'F{i:02d}' for i in range(1, 17)],
           '长发 短发 柔细 润泽 粗发 枯发 黑发 黄发 稀少 白发 浓发 落发 碎断 低下 杂花 发高', ['F11'])
    verify(read('V7-RENZHONG-16'), source, [f'P{i:02d}' for i in range(1, 17)],
           '深洫 平满 长洫 短洫 宽洫 窄洫 唇掀 人中痣 直纹 横纹 十字纹 偏左 偏右 上宽下窄 上窄下宽 双人中', [])
    verify(read('V7-TEETH-17'), source, [f'T{i:02d}' for i in range(1, 18)],
           '大瓣 小瓣 匀齐 坚固 暴齿 楞掀 尖峰 两角 露齿 天包地 地包天 漏痕 三十六颗 三十二颗 二十八颗 编齿 重城', [])
    verify(read('V7-BEARD-19'), source, [f'H{i:02d}' for i in range(1, 20)],
           '清秀 柔细 润泽 疎匀 枯燥 浊滞 焦乱 一色 杂花 黄色 白色 黑色 红碧 粗浓 海底松 不过沟 直如草 串腮胡 硬如铁', ['H02','H14'])
    verify(read('V7-FOOT-15'), source, [f'Z{i:02d}' for i in range(1, 16)],
           '方正 长厚 直纹 横纹 无纹 圆指 长指 短指 尖指 足踵 无肚 足心痣 井字纹 交叉纹 容龟', [])
