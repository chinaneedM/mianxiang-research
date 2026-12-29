"""Check or look up the first group of historical passages, with no person data."""
import argparse
import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
TABLE = BASE / 'HISTORICAL-TERM-CONTEXTS-R1.csv'
HEADER = '编号 检索词 来源 作品与篇章 版本或文本年代 幅页定位 层次 短句或词组 句法或结构 本处释读 异读及限制 对读编号 札记'.split()
GROUPS = {'X': 17, 'Q': 5, 'H': 3, 'L': 7, 'J': 4, 'S': 3, 'F': 6, 'B': 3, 'M': 5}
TERMS = {'X': '相', 'Q': '亲情', 'H': '寒', 'L': '露', 'J': '六害',
         'S': '山林', 'F': '分', 'B': '部位', 'M': '数学'}

def need(condition, label):
    if not condition:
        raise ValueError(label)

def verify(table=TABLE):
    with Path(table).open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        need(reader.fieldnames == HEADER, '历史术语表头异常')
        records = list(reader)
    db = {r['编号']: r for r in records}
    required = {f'{prefix}{i:02d}' for prefix, n in GROUPS.items() for i in range(1, n+1)}
    need(len(db) == len(records) and set(db) == required, '首批编号缺漏、重号或未登记')
    register = (BASE.parent/'sources'/'SOURCE-REGISTER.md').read_text(encoding='utf-8')
    source_ids = set(re.findall(r'^## (S-[0-9]{3})｜', register, re.M))
    for key, row in db.items():
        need(None not in row and all(v and v.strip() == v for v in row.values()), key + ' 字段不全')
        need(row['来源'] in source_ids, key + ' 无来源条目')
        term = '相' if key == 'Q05' else TERMS[key[0]]
        need(row['检索词'] == term, key + ' 检索词错位')
        target = row['对读编号']
        need(target in db and target != key and target[0] == key[0], key + ' 对读无效')
        n = row['札记']
        need(re.fullmatch(r'\d{3}', n) and len(list(BASE.glob('RESEARCH-NOTE-'+n+'-*.md'))) == 1,
             key + ' 札记缺失或重号')
    # Scope these controls to readings where a single change alters the argument.
    checks = {
        'X02': ('344', '695册144', '相形不如論心'),
        'X03': ('344', '695册144', '形相雖惡'),
        'X09': ('354', '244册499', '先生相李兌'),
        'X10': ('354', '244册500', '欲代我相秦'),
        'X13': ('351', '250册322', '令相者視之'),
        'X14': ('351', '250册322', '至遮虜鄣者相待'),
        'X15': ('351', '250册326', '虛心欲相待'),
        'X17': ('355', '69册246', '息亮反篇内同'),
        'Q01': ('279', '573册592–593', '親情凋落'),
        'Q02': ('280', '1348册200', '亦有親情滿故鄉'),
        'Q03': ('280', '1427册243', '亦有親情滿故鄉'),
        'Q04': ('001', '52', '更有亲情相不出'),
        'H01': ('001', '47', '面有寒毛止秀才'),
        'H02': ('146', '二册73', '面大眉寒止秀才'),
        'H03': ('001', '48', '寒虽形彩亦孤单'),
        'L01': ('189', '73', '不露光'),
        'L02': ('001', '214', '眼露神光'),
        'L03': ('197', '九册22–23', '眼凸鼻仰耳反唇掀喉結'),
        'L04': ('171', '卷二32', '目鼻口耳声'),
        'L05': ('253', '18', '神露'),
        'L06': ('339', '25', '神更露者'),
        'J01': ('189', '149–150', '六害眉新親又絕'),
        'J02': ('201', '9', '六害眉心親義絕'),
        'S01': ('298', '23册9', '重眉左右曰山林'),
        'S02': ('160', '五册29', '山林秀而法令正'),
        'F01': ('158', '42', '都計五分此也'),
        'F02': ('158', '42', '下輔每分即有五釐'),
        'F03': ('001', '217', '不过百分之二'),
        'F04': ('001', '217', '则损失十分之一'),
        'F05': ('001', '285', '气色与声音得二十五分'),
        'F06': ('001', '285', '气色与声音得二十分'),
    }
    for key, (src, loc, phrase) in checks.items():
        r = db[key]
        need((r['来源'], r['幅页定位'], r['短句或词组']) == ('S-'+src, loc, phrase),
             key + ' 重点校字、来源或位置有异')
    for key, layer in {'L02': '转述', 'L04': '次序摘记', 'L07': '自释',
                       'J03': '转述', 'J04': '平行词组', 'X12': '注文'}.items():
        need(db[key]['层次'] == layer, key + ' 误并层次')
    for key, src in zip(('B01', 'B02', 'B03'), ('S-336', 'S-160', 'S-356')):
        need(db[key]['来源'] == src and db[key]['短句或词组'] == '均部位三百六十而又六',
             key + ' 部位总数或版本误置')
    math_layers = {'M01': '目录定义', 'M02': '目录分类', 'M03': '术语史研究', 'M04': '作者自述数字旁证', 'M05': '运算话语对照'}
    math_sources = {'M01': 'S-485', 'M02': 'S-485', 'M03': 'S-487', 'M04': 'S-488', 'M05': 'S-488'}
    for key, layer in math_layers.items():
        need(db[key]['层次'] == layer and db[key]['来源'] == math_sources[key], key + ' 数学语境证据层次错置')
    need(db['M05']['短句或词组'] == '加减乘除' and '短句未出现数学二字' in db['M05']['异读及限制'], '运算话语不得充作数学原词证据')
    return db

def main():
    parser = argparse.ArgumentParser(description='核对术语表，或按编号、检索词、来源浏览对读条目。')
    parser.add_argument('query', nargs='?', help='相、露、Q04、S-001 等')
    q = parser.parse_args().query
    db = verify()
    if q is None:
        print(f'PASS {len(db)} historical contexts')
        return
    found = [r for r in db.values() if q in (r['编号'], r['检索词'], r['来源'])]
    if not found:
        parser.error('本表未收该检索项')
    for r in found:
        other = db[r['对读编号']]
        print(f"{r['编号']}  {r['短句或词组']}  〔{r['层次']}〕")
        print(f"  {r['作品与篇章']}  {r['版本或文本年代']}  {r['来源']}  {r['幅页定位']}  札记{r['札记']}")
        print(f"  {r['句法或结构']}。{r['本处释读']}。{r['异读及限制']}。")
        print(f"  对读 {other['编号']}  {other['短句或词组']}\n")

if __name__ == '__main__':
    main()
