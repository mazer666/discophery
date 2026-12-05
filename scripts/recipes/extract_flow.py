"""Extract reading-order flow (text lines + images with geometry) from the recipe PDF."""
import json
import pymupdf
import os
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
ROOT = _os.path.dirname(_os.path.dirname(HERE))
WORK = _os.environ.get('RECIPES_WORK') or _os.path.join(HERE, '.work')
GEN = _os.environ.get('RECIPES_GEN') or _os.path.join(HERE, 'gen')
PDF = _os.environ.get('RECIPES_PDF') or ''
_os.makedirs(WORK, exist_ok=True)


OUT = os.path.join(WORK, 'flow.json')

doc = pymupdf.open(PDF)
flow = []
for pno in range(doc.page_count):
    page = doc[pno]
    items = []
    for img in page.get_images(full=True):
        xref = img[0]
        rects = page.get_image_rects(xref)
        if not rects:
            continue
        rect = rects[0]
        items.append({
            'kind': 'img',
            'page': pno + 1,
            'xref': xref,
            'y': round(rect.y0, 1),
            'x': round(rect.x0, 1),
            'w': round(rect.width, 1),
            'h': round(rect.height, 1),
        })
    d = page.get_text('dict')
    for block in d['blocks']:
        if block['type'] != 0:
            continue
        for line in block['lines']:
            text = ''.join(s['text'] for s in line['spans'])
            text = text.replace('\u200b', '').strip()
            if not text:
                continue
            items.append({
                'kind': 'txt',
                'page': pno + 1,
                'y': round(line['bbox'][1], 1),
                'x': round(line['bbox'][0], 1),
                'x1': round(line['bbox'][2], 1),
                'text': text,
            })
    items.sort(key=lambda it: (it['y'], it['x']))
    flow.append({'page': pno + 1, 'items': items})

with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(flow, fh, ensure_ascii=False)
print('pages', len(flow), 'items', sum(len(p['items']) for p in flow))
