"""Rebuild an abstract layout comparison. Optional private input stays local."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

BASE = Path(__file__).resolve().parent / 'GONGDU-V13-SUPPLEMENT-LAYOUT-R1'
PAGES = {177: '气色总图', 305: '补遗第一、第二', 306: '补遗第三、第四', 307: '补遗第四续'}
FIELDS = 'page layer x0 y0 x1 y1 paths'.split()


def extract(path):
    import fitz

    with open(path, 'rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == (
            '7cdf73b639a8d995d3ad086d013ed70afa967a1e42b6bdd449b6c87ad35974ad')
    rows = []
    with fitz.open(path) as doc:
        for page in PAGES:
            p = doc[page - 1]
            bg, *parts = p.get_drawings()
            assert tuple(p.rect) == (0, 0, 521, 737)
            assert bg['rect'] == p.rect and bg['fill'] == (1, 1, 1)
            assert not list(p.annots() or ())
            assert len(p.get_images()) == (3 if page == 177 else 0)
            bands = []
            for part in sorted(parts, key=lambda a: a['rect'].y0):
                box = part['rect']
                if not bands or box.y0 > bands[-1][0].y1:
                    bands.append([fitz.Rect(box), False, 0])
                band = bands[-1]
                band[0].include_rect(box)
                band[1] |= part['fill'] == (1, 0, 0)
                band[2] += 1
            for box, red, count in bands:
                rows.append([page, 'red' if red else 'band', *box, count])
            for obj in p.get_image_info():
                rows.append([page, 'image', *obj['bbox'], 0])
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(FIELDS)
    for p, layer, *coords, n in rows:
        writer.writerow([p, layer, *(f'{v:.3f}' for v in coords), n])
    return buf.getvalue()


def render(data):
    table = csv.DictReader(io.StringIO(data))
    assert table.fieldnames == FIELDS
    rows = list(table)
    assert list(dict.fromkeys(int(r['page']) for r in rows)) == list(PAGES)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="680" viewBox="0 0 1320 680">',
           '<title>卷十三补遗附近的版面与物理页177对照</title>',
           '<desc>按相同比例绘制各行矢量外框和图像位置，不含字形。第177页图像在大间隔中，另三页行间连续。</desc>',
           '<rect width="1320" height="680" fill="#f4f2ec"/>',
           '<g fill="#17334a" font-family="Noto Sans CJK SC, sans-serif">']

    def label(x, y, s, size=20, weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{weight}">{s}</text>')

    label(660, 47, '“上列之图式”在本件哪里？', 33, 700)
    label(660, 86, 'S-001 物理页  ·  同比例投影  /  蓝灰为矢量行带，朱红为含红字行，青绿为图像范围', 21)
    colors = dict(band='#587087', red='#b5412f', image='#7cc6bd')
    for idx, page in enumerate(PAGES):
        rects = []
        images = []
        paths = reds = 0
        center = 183 + idx * 318
        label(center, 130, f'{page}   {PAGES[page]}', 23, 700)
        svg.append(f'<g transform="translate({center - 130.25} 150) scale(.5)">')
        svg.append('<rect width="521" height="737" fill="white" stroke="#bcc5c8" stroke-width="2"/>')
        for r in rows:
            if int(r['page']) != page:
                continue
            x, y, u, v = [float(r[k]) for k in FIELDS[2:6]]
            kind, n = r['layer'], int(r['paths'])
            assert 0 <= x < u <= 521 and 0 <= y < v <= 737
            if kind == 'image':
                assert n == 0
                images.append((x, y, u, v))
            else:
                assert n > 0 and (not rects or y > rects[-1][1])
                paths += n
                reds += (kind == 'red')
                rects.append((y, v))
            svg.append(f'<rect x="{x}" y="{y}" width="{u-x:.3f}" height="{v-y:.3f}" fill="{colors[kind]}"/>')
        svg.append('</g>')
        gaps = [b[0]-a[1] for a, b in zip(rects, rects[1:])]
        gap = round(max(gaps), 1)
        assert (paths, reds, len(images), gap) == [
            (70, 2, 2, 372.6), (266, 2, 0, 15.3), (222, 2, 0, 15.4), (232, 0, 0, 12.3)][idx]
        if page == 177:
            j = gaps.index(max(gaps))
            assert all(rects[j][1] <= y < v <= rects[j+1][0] for x, y, u, v in images)
            assert sorted(round(v-y, 1) for x, y, u, v in images) == [0.8, 352.8]
        else:
            assert len(rects) == 26
        if page == 306:
            assert round(gaps[0], 1) == 13.9
        label(center, 555, f'{len(rects)} 行带  /  {len(images)} 图像对象', 21)
        label(center, 587, f'最大带间空隙 {gap} pt')
    label(660, 646, '空隙按相邻矢量带计算，不计页边。物177另有一个不足 1 pt 的小对象，两个对象不代表两幅插图。', 20)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.write and not args.pdf:
        parser.error('--write requires --pdf')
    table = BASE.with_suffix('.csv')
    figure = BASE.with_suffix('.svg')
    data = extract(args.pdf) if args.pdf else table.read_text(encoding='utf-8')
    svg = render(data)
    if args.write:
        table.write_text(data, encoding='utf-8')
        figure.write_text(svg, encoding='utf-8')
    assert table.read_text(encoding='utf-8') == data
    assert figure.read_text(encoding='utf-8') == svg
    print('PASS S-001 layout', 'with source' if args.pdf else 'published geometry only')


if __name__ == '__main__':
    main()
