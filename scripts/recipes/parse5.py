"""v5: stricter title rejection + contact sheet builder."""
import json
import re
import sys

import parse3 as P
import os
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
ROOT = _os.path.dirname(_os.path.dirname(HERE))
WORK = _os.environ.get('RECIPES_WORK') or _os.path.join(HERE, '.work')
GEN = _os.environ.get('RECIPES_GEN') or _os.path.join(HERE, 'gen')
PDF = _os.environ.get('RECIPES_PDF') or ''
_os.makedirs(WORK, exist_ok=True)


OUT = os.path.join(WORK, 'recipes_v5.json')

PAGE_OVERRIDES = {
    (80, 341): 'Hawaiianischer Thunfisch mit Sesam',
    64: 'Philadelphia-Cheesesteak',
}
TEXT_OVERRIDES = {
    'iladelphia-Cheesesteak': 'Philadelphia-Cheesesteak',
    'Chicagoer Deep-Dish-': 'Chicagoer Deep-Dish-Pizza',
    'Indiana-Schw': 'Indiana-Schweinefleisch-Sandwich',
    'Missour': 'Missouri-Burnt-Ends',
    'Hawaiianische Pok': 'Hawaiianische Poke-Bowl',
    'fisch mit Sesam': 'Hawaiianischer Thunfisch mit Sesam',
}
CHAPTER_FRAGMENT_RE = re.compile(r'^\d{1,2}\s+(USA|Europa|Asien|Afrika|Nordamerika|Lateinamerika|Australien|Internationale)\b')
INGREDIENT_OVERRIDES = {'Ribeye oder Beiried': 'Philadelphia-Cheesesteak'}
PERSONS_PARTIAL_RE = re.compile(r'^Für\s*\d*\s*[A-Za-zäöüÄÖÜ]{0,10}\s*$')
DANGLING = ('der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'und', 'oder', 'mit', 'bei',
            'bis', 'für', 'von', 'zu', 'auf', 'in', 'im', 'an', 'am', 'aus', 'nach', 'über', 'unter',
            'vor', 'hinter', 'neben', 'zwischen', 'durch', 'gegen', 'ohne', 'um', 'als', 'wie', 'dass',
            'ob', 'sowie', 'dann', 'danach', 'noch', 'nur', 'auch', 'sehr', 'gut', 'kurz', 'lange')


def title_reject(text):
    t = text.strip()
    if len(t) < 4 or len(t) > 70:
        return True
    if ',' in t:
        return True
    if t.endswith('.'):
        return True
    if t[0].islower():
        return True
    if '[[' in t or ']]' in t or '_IMG' in t:
        return True
    if re.match(r'^(Für|Zutaten|Zubereitung|Menge|Zutat)\b', t):
        return True
    if re.match(r'^\d+([.,]\d+)?\s*(g|kg|ml|l|TL|EL|Stk)', t):
        return True
    if '°C' in t or ' Minuten' in t or ' Stunden' in t:
        return True
    if P.is_chapter(t):
        return True
    last = re.findall(r'(\w+)$', t)
    if last and last[0].lower() in DANGLING:
        return True
    return False


def parse_zone_b():
    items = P.zone_b_stream()
    n = len(items)
    starts = []
    i = 0
    while i < n:
        it = items[i]
        if P.is_text(it):
            t = it['text'].strip()
            if P.PERSONS_RE.match(t) or PERSONS_PARTIAL_RE.match(t) or P.ZUTATEN_RE.match(t):
                starts.append(i)
                j = i + 1
                while j < n and P.is_text(items[j]) and (P.ZUTATEN_RE.match(items[j]['text'].strip())
                                                          or P.PERSONS_RE.match(items[j]['text'].strip())):
                    j += 1
                i = j
                continue
        i += 1
    titles = []
    for s in starts:
        title = None
        title_idx = None
        fallback_idx = None
        j = s - 1
        while j >= 0:
            it = items[j]
            if it['kind'] == 'img':
                j -= 1
                continue
            t = it['text'].strip()
            if P.IMG_PLACEHOLDER_RE.match(t):
                j -= 1
                continue
            if P.ZUBEREITUNG_RE.match(t):
                break
            if P.is_chapter(t):
                j -= 1
                continue
            if fallback_idx is None:
                fallback_idx = j
            if not title_reject(t):
                title = t
                title_idx = j
                break
            j -= 1
        if title is None:
            title_idx = fallback_idx
            key = (items[s]['page'], int(round(items[s]['y'])))
            title = PAGE_OVERRIDES.get(key) or PAGE_OVERRIDES.get(items[s]['page'])
        if title in TEXT_OVERRIDES:
            title = TEXT_OVERRIDES[title]
        titles.append((title, title_idx))
    chapter = {'top': None, 'sub': None}
    blocks = []
    for k, s in enumerate(starts):
        title, tidx = titles[k]
        prev_start = starts[k - 1] if k > 0 else 0
        for j in range(prev_start, (tidx if tidx is not None else s)):
            it = items[j]
            if P.is_text(it):
                t = it['text'].strip()
                if P.is_chapter(t):
                    fixed = P.CHAPTER_FIX.get(t, t)
                    if '.' in (P.is_chapter(t) or ''):
                        chapter = {'top': chapter['top'], 'sub': fixed}
                    else:
                        chapter = {'top': fixed, 'sub': None}
        ingredients = []
        steps_raw = []
        state = 'meta'
        end = titles[k + 1][1] if k + 1 < len(starts) and titles[k + 1][1] is not None else n
        for j in range(s, end):
            it = items[j]
            if not P.is_text(it):
                continue
            t = it['text'].strip()
            if P.IMG_PLACEHOLDER_RE.match(t) or P.PERSONS_RE.match(t) or PERSONS_PARTIAL_RE.match(t):
                continue
            if CHAPTER_FRAGMENT_RE.match(t):
                continue
            if P.ZUTATEN_RE.match(t):
                state = 'ingredients'
                continue
            if P.ZUBEREITUNG_RE.match(t):
                state = 'steps'
                continue
            if state == 'meta':
                state = 'ingredients'
            if P.CHAPTER_LINE_RE.match(t) or P.SOURCE_LINE_RE.match(t):
                # Kapitelueberschrift oder Quellenangabe — gehoert nicht zum Rezept.
                continue
            if state == 'ingredients':
                ingredients.append(t)
            elif state == 'steps':
                steps_raw.append(it)
        if title is None:
            for key, val in INGREDIENT_OVERRIDES.items():
                if any(key in ing for ing in ingredients):
                    title = val
                    break
        blocks.append({'title': title, 'title_idx': tidx, 'start_idx': s, 'servings': None,
                       'chapter': dict(chapter), 'ingredients': ingredients, 'steps_raw': steps_raw,
                       'zone': 'B'})
    for b in blocks:
        for j in range(b['start_idx'], min(b['start_idx'] + 4, n)):
            it = items[j]
            if P.is_text(it):
                m = P.PERSONS_RE.match(it['text'].strip())
                if m:
                    b['servings'] = int(m.group(1))
                    break
    images = []
    for j, it in enumerate(items):
        if it['kind'] != 'img':
            continue
        prev_block = None
        next_block = None
        for k, b in enumerate(blocks):
            if b['title_idx'] is not None and j > b['title_idx']:
                prev_block = k
            if b['start_idx'] > j:
                next_block = k
                break
        images.append({'xref': it['xref'], 'page': it['page'], 'y': it['y'], 'idx': j,
                       'prev_block': prev_block, 'next_block': next_block})
    for b in blocks:
        pages = set()
        for j in range(b['start_idx'], (b['title_idx'] if b['title_idx'] else b['start_idx'])):
            pages.add(items[j]['page'])
        for it in b['steps_raw']:
            pages.add(it['page'])
        b['pages'] = sorted(pages)
    return blocks, images


def build_sheets(data, prefix, per_sheet=20):
    import pymupdf
    from PIL import Image, ImageDraw
    doc = pymupdf.open(PDF)
    zb = data['zoneB']
    images = data['images']
    cols, tw, th, lab = 5, 300, 200, 46
    for sheet_no in range(0, len(images), per_sheet):
        chunk = images[sheet_no:sheet_no + per_sheet]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * (tw + 10), rows * (th + lab + 10)), 'white')
        draw = ImageDraw.Draw(sheet)
        for i, im in enumerate(chunk):
            idx = sheet_no + i
            pix = pymupdf.Pixmap(doc, im['xref'])
            if pix.n - pix.alpha > 3:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            img.thumbnail((tw, th))
            x = (i % cols) * (tw + 10) + 5
            y = (i // cols) * (th + lab + 10) + 5
            sheet.paste(img, (x + (tw - img.width) // 2, y))
            prev = zb[im['prev_block']]['title'] if im['prev_block'] is not None else '-'
            nxt = zb[im['next_block']]['title'] if im['next_block'] is not None else '-'
            draw.text((x, y + th + 2), '#%d p%d' % (idx, im['page']), fill='black')
            draw.text((x, y + th + 16), 'P: ' + (prev or '-')[:40], fill='black')
            draw.text((x, y + th + 30), 'N: ' + (nxt or '-')[:40], fill='black')
        path = '%s_%02d.png' % (prefix, sheet_no // per_sheet + 1)
        sheet.save(path)
        print('sheet', path, sheet.size)


if __name__ == '__main__':
    blocks, images = parse_zone_b()
    rc = P.parse_zone_c()
    zb = P.finalize_b(blocks)
    zc = P.finalize_c(rc)
    data = {'zoneB': zb, 'zoneC': zc, 'images': images}
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('zoneB:', len(zb), 'zoneC:', len(zc), 'images:', len(images))
    print('missing titles:', [(b['title'], b['pages']) for b in zb if not b['title']])
    if 'sheets' in sys.argv:
        build_sheets(data, os.path.join(WORK, 'sheetB'))
    if 'titles' in sys.argv:
        for k, b in enumerate(zb):
            print('%3d %s' % (k, b['title']))
