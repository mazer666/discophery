"""Parse recipe PDF flow into structured recipes (zones B and C) - v3 with title repair."""
import json
import re
import os
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
ROOT = _os.path.dirname(_os.path.dirname(HERE))
WORK = _os.environ.get('RECIPES_WORK') or _os.path.join(HERE, '.work')
GEN = _os.environ.get('RECIPES_GEN') or _os.path.join(HERE, 'gen')
PDF = _os.environ.get('RECIPES_PDF') or ''
_os.makedirs(WORK, exist_ok=True)


FLOW = os.path.join(WORK, 'flow.json')
OUT = os.path.join(WORK, 'recipes_v3.json')

flow = json.load(open(FLOW, encoding='utf-8'))
by_page = {p['page']: p['items'] for p in flow}

ABBREV = {'ca', 'z', 'b', 'bzw', 'evtl', 'd', 'h', 'u', 'a', 'stk', 'el', 'tl', 'min', 'std', 'mio', 'dr',
          'prof', 'sog', 'inkl', 'ggf', 'max', 'nr', 'vgl', 'usw', 'etc', 'bspw'}
CHAPTER_RE = re.compile(r'^(?:(\d+(?:\.\d+)+)\s+|(\d+)\.\s+)([A-ZÄÖÜ][^\d]{2,60})$')
IMG_PLACEHOLDER_RE = re.compile(r'^\[\[IMG_\d+\]\]$')
PERSONS_RE = re.compile(r'^Für (?:ca\. )?(\d+)(?:[–-](\d+))? (?:Personen|Portionen)$', re.I)
ZUTATEN_RE = re.compile(r'^Zutaten:?$', re.I)
# Kapitelzeilen der PDF (z. B. "1.8 Balkan") sehen wie nummerierte Schritte aus.
CHAPTER_LINE_RE = re.compile(r'^\d+\.\d+\s+[A-ZÄÖÜ]')
# Quellenangaben der PDF (Link am Ende eines Rezepts).
SOURCE_LINE_RE = re.compile(r'^(https?://|www\.|Quelle)')
ZUBEREITUNG_RE = re.compile(r'^Zubereitung:?$', re.I)

TITLE_OVERRIDES = {
    'iladelphia-Cheesesteak': 'Philadelphia-Cheesesteak',
    'Chicagoer Deep-Dish-': 'Chicagoer Deep-Dish-Pizza',
    'Indiana-Schw': 'Indiana-Schweinefleisch-Sandwich',
    'andwich': 'Indiana-Schweinefleisch-Sandwich',
    'Missour': 'Missouri-Burnt-Ends',
    'fisch mit Sesam': 'Hawaiianischer Thunfisch mit Sesam',
    '2.4 USA – Westen & Hawa': 'Hawaiianischer Thunfisch mit Sesam',
}
CHAPTER_FIX = {'2.4 USA – Westen & Hawa': '2.4 USA – Westen & Hawaii'}

UNITS = ['kg', 'g', 'mg', 'l', 'ml', 'cl', 'dl', 'TL', 'EL', 'Stk\.', 'Stk', 'St\.', 'St', 'Pck\.', 'Pck',
         'Packung(?:en)?', 'Prise(?:n)?', 'Tasse(?:n)?', 'Bund', 'Zehe(?:n)?', 'Blatt', 'Blätter', 'Scheibe(?:n)?',
         'Dose(?:n)?', 'Glas', 'Gläser', 'Tropfen', 'cm', 'mm', 'Msp\.', 'Msp', 'Kugel(?:n)?', 'Ring(?:e)?',
         'Stange(?:n)?', 'Kopf', 'Köpfe', 'Stiel(?:e)?', 'Zweig(?:e)?', 'Flasche', 'Becher', 'Schuss', 'cup', 'cups',
         'tsp', 'tbsp', 'oz', 'lb', 'pcs', 'cloves', 'pinch']
UNIT_RE = '|'.join(sorted(UNITS, key=len, reverse=True))
NUM_RE = r'(?:\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?|[¼½¾⅓⅔⅛⅜⅝⅞])'
FRACTIONS = {'¼': 0.25, '½': 0.5, '¾': 0.75, '⅓': 1 / 3, '⅔': 2 / 3, '⅛': 0.125, '⅜': 0.375, '⅝': 0.625, '⅞': 0.875}
AMOUNT_RE = re.compile(r'^\s*(?:(ca\.|etwa|ungefähr|rd\.|rund)\s+)?(' + NUM_RE + r')\s*(?:[x×]\s*)?('
                       + UNIT_RE + r')?\b\.?\s*(.*)$', re.I)


def to_number(raw):
    raw = raw.strip()
    if raw in FRACTIONS:
        return FRACTIONS[raw]
    if '/' in raw:
        total = 0.0
        for part in raw.split():
            if '/' in part:
                a, b = part.split('/')
                total += float(a) / float(b)
            else:
                total += float(part.replace(',', '.'))
        return total
    return float(raw.replace(',', '.'))


def parse_ingredient(line):
    raw = line.strip().lstrip('●•').strip()
    group = None
    m = re.match(r'^(.{2,28}?):\s*(.+)$', raw)
    if m and not re.match(r'^\d', m.group(1)):
        group = m.group(1).strip()
        raw = m.group(2).strip()
    note = None
    m = re.match(r'^(.*?)\s*\(([^()]{3,80})\)\s*$', raw)
    if m and m.group(1).strip():
        raw_main, note = m.group(1).strip(), m.group(2).strip()
    else:
        raw_main = raw
    m = AMOUNT_RE.match(raw_main)
    if m and m.group(2):
        amount = to_number(m.group(2))
        unit = (m.group(3) or '').strip()
        item = m.group(4).strip()
        approx = bool(m.group(1))
        if not item and unit:
            item, unit = unit, ''
        if not item:
            return {'amount': None, 'unit': None, 'item': raw_main, 'note': note, 'group': group}
        return {'amount': amount, 'unit': unit, 'item': item, 'note': note, 'group': group, 'approx': approx}
    return {'amount': None, 'unit': None, 'item': raw_main, 'note': note, 'group': group}


def split_sentences(text):
    text = re.sub(r'\s+', ' ', text).strip()
    tokens = re.split(r'(?<=[.!?])\s+', text)
    parts = []
    buf = ''
    for tok in tokens:
        buf = (buf + ' ' + tok).strip() if buf else tok
        last = re.findall(r'(\w+)\.?$', buf)
        if last and last[0].lower() in ABBREV:
            continue
        parts.append(buf)
        buf = ''
    if buf:
        parts.append(buf)
    merged = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if merged and (len(merged[-1]) < 28 or len(p) < 18):
            merged[-1] = merged[-1] + ' ' + p
        else:
            merged.append(p)
    return merged


def merge_lines(lines):
    paras = []
    cur = None
    prev_y = None
    for it in lines:
        text = it['text']
        if cur is not None and prev_y is not None and (it['y'] - prev_y) > 24:
            paras.append(cur)
            cur = None
        cur = text if cur is None else cur + ' ' + text
        prev_y = it['y']
    if cur:
        paras.append(cur)
    return [re.sub(r'\s+', ' ', p).strip() for p in paras if p.strip()]


def build_steps(steps_raw):
    numbered = []
    buf = None
    for it in steps_raw:
        text = it['text'].strip()
        m = re.match(r'^(\d{1,2})[.)]\s*(.*)$', text)
        if m and it['x'] < 120:
            if buf is not None:
                numbered.append(buf)
            buf = m.group(2).strip()
        else:
            buf = text if buf is None else buf + ' ' + text
    if buf is not None:
        numbered.append(buf)
    if len(numbered) >= 2:
        return [re.sub(r'\s+', ' ', s).strip() for s in numbered if s.strip()]
    steps = []
    for p in merge_lines(steps_raw):
        steps.extend(split_sentences(p))
    return steps


def is_text(it):
    return it['kind'] == 'txt'


def is_chapter(text):
    t = text.strip()
    if t.endswith('.'):
        return None
    m = CHAPTER_RE.match(t)
    if not m:
        return None
    return m.group(1) or m.group(2)


def title_is_valid(text):
    t = text.strip()
    if len(t) < 5:
        return False
    if t.endswith('.'):
        return False
    if t[0].islower():
        return False
    if re.match(r'^(Für|Zutaten|Zubereitung|Menge|Zutat)\b', t):
        return False
    if re.match(r'^\[\[', t):
        return False
    if re.match(r'^\d+([.,]\d+)?\s*(g|kg|ml|l|TL|EL|Stk)', t):
        return False
    return True


def zone_b_stream():
    items = []
    for pno in range(33, 159):
        items.extend(by_page.get(pno, []))
    start = 0
    for idx, it in enumerate(items):
        if is_text(it) and it['text'].strip().startswith('Hinweis:'):
            start = idx + 1
            break
    return items[start:]


def parse_zone_b():
    items = zone_b_stream()
    n = len(items)
    starts = []
    i = 0
    while i < n:
        it = items[i]
        if is_text(it):
            t = it['text'].strip()
            if PERSONS_RE.match(t) or ZUTATEN_RE.match(t):
                starts.append(i)
                j = i + 1
                while j < n and is_text(items[j]) and (ZUTATEN_RE.match(items[j]['text'].strip())
                                                       or PERSONS_RE.match(items[j]['text'].strip())):
                    j += 1
                i = j
                continue
        i += 1
    titles = []
    for s in starts:
        title = None
        title_idx = None
        j = s - 1
        while j >= 0:
            it = items[j]
            if it['kind'] == 'img' or (is_text(it) and IMG_PLACEHOLDER_RE.match(it['text'].strip())):
                j -= 1
                continue
            if is_text(it):
                t = it['text'].strip()
                if is_chapter(t):
                    j -= 1
                    continue
                if title is None and title_is_valid(t):
                    title = t
                    title_idx = j
                    break
                if it['x'] > 300:
                    j -= 1
                    continue
                if title is None:
                    title = t
                    title_idx = j
                    break
            j -= 1
        titles.append((title, title_idx))
    chapter = {'top': None, 'sub': None}
    blocks = []
    for k, s in enumerate(starts):
        title, tidx = titles[k]
        if title in TITLE_OVERRIDES:
            title = TITLE_OVERRIDES[title]
        prev_start = starts[k - 1] if k > 0 else 0
        for j in range(prev_start, (tidx if tidx is not None else s)):
            it = items[j]
            if is_text(it):
                t = it['text'].strip()
                if is_chapter(t):
                    fixed = CHAPTER_FIX.get(t, t)
                    if '.' in (is_chapter(t) or ''):
                        chapter = {'top': chapter['top'], 'sub': fixed}
                    else:
                        chapter = {'top': fixed, 'sub': None}
        ingredients = []
        steps_raw = []
        state = 'meta'
        end = titles[k + 1][1] if k + 1 < len(starts) and titles[k + 1][1] is not None else n
        for j in range(s, end):
            it = items[j]
            if not is_text(it):
                continue
            t = it['text'].strip()
            if IMG_PLACEHOLDER_RE.match(t) or PERSONS_RE.match(t):
                continue
            if ZUTATEN_RE.match(t):
                state = 'ingredients'
                continue
            if ZUBEREITUNG_RE.match(t):
                state = 'steps'
                continue
            if CHAPTER_LINE_RE.match(t) or SOURCE_LINE_RE.match(t):
                # Kapitelueberschrift oder Quellenangabe — gehoert nicht zum Rezept.
                continue
            if state == 'ingredients':
                ingredients.append(t)
            elif state == 'steps':
                steps_raw.append(it)
        blocks.append({'title': title, 'title_idx': tidx, 'start_idx': s, 'servings': None,
                       'chapter': dict(chapter), 'ingredients': ingredients, 'steps_raw': steps_raw,
                       'zone': 'B'})
    for b in blocks:
        for j in range(b['start_idx'], min(b['start_idx'] + 4, n)):
            it = items[j]
            if is_text(it):
                m = PERSONS_RE.match(it['text'].strip())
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


def parse_zone_c():
    items = []
    for pno in range(160, 190):
        items.extend(by_page.get(pno, []))
    n = len(items)
    recipes = []
    cur = None
    state = None
    i = 0
    while i < n:
        it = items[i]
        if it['kind'] == 'img':
            if cur is not None:
                cur['images'].append({'xref': it['xref'], 'page': it['page']})
            i += 1
            continue
        text = it['text'].strip()
        if re.match(r'^(Menge|Zutat)$', text):
            i += 1
            continue
        if ZUTATEN_RE.match(text):
            state = 'ingredients'
            if cur is not None:
                cur['pages'].add(it['page'])
            i += 1
            continue
        if ZUBEREITUNG_RE.match(text):
            state = 'steps'
            if cur is not None:
                cur['pages'].add(it['page'])
            i += 1
            continue
        m = re.match(r'^(\d{1,2})\.\s+(.+)$', text)
        if m and it['x'] < 100:
            j2 = i + 1
            title_lines = [text]
            while j2 < n and is_text(items[j2]) and items[j2]['x'] < 100 \
                    and items[j2]['page'] == items[j2 - 1]['page'] \
                    and 0 < (items[j2]['y'] - items[j2 - 1]['y']) < 30 \
                    and not re.match(r'^(Zutaten|Menge|Zutat|Zubereitung)', items[j2]['text'].strip(), re.I):
                title_lines.append(items[j2]['text'].strip())
                j2 += 1
            followed = j2 < n and is_text(items[j2]) and ZUTATEN_RE.match(items[j2]['text'].strip())
            if followed:
                if cur is not None and (cur['ingredients'] or cur['steps_raw']):
                    recipes.append(cur)
                title = re.sub(r'^\d{1,2}\.\s*', '', ' '.join(title_lines)).strip()
                cur = {'title': title, 'number': int(m.group(1)), 'servings': 2, 'ingredients': [],
                       'steps_raw': [], 'images': [], 'pages': {it['page']}, 'zone': 'C',
                       'chapter': {'top': 'US-Klassiker', 'sub': None}}
                state = 'title'
                i = j2
                continue
        if cur is not None:
            cur['pages'].add(it['page'])
            if state == 'ingredients':
                cur['ingredients'].append(it)
            elif state == 'steps':
                cur['steps_raw'].append(it)
        i += 1
    if cur is not None and (cur['ingredients'] or cur['steps_raw']):
        recipes.append(cur)
    return recipes


def build_zone_c_ingredients(rows):
    out = []
    cur = None
    for it in rows:
        if it['x'] < 200:
            if cur:
                out.append(cur)
            cur = {'amount_raw': it['text'].strip(), 'item_lines': []}
        else:
            if cur is None:
                cur = {'amount_raw': '', 'item_lines': []}
            cur['item_lines'].append(it['text'].strip())
    if cur:
        out.append(cur)
    result = []
    for row in out:
        amount_raw = row['amount_raw']
        item = ' '.join(row['item_lines']).strip()
        if not item and not amount_raw:
            continue
        m = AMOUNT_RE.match(amount_raw)
        if m and m.group(2):
            result.append({'amount': to_number(m.group(2)), 'unit': (m.group(3) or '').strip(),
                           'item': item, 'note': None, 'group': None})
            continue
        result.append({'amount': None, 'unit': None, 'item': (amount_raw + ' ' + item).strip(),
                       'note': None, 'group': None})
    return result


def finalize_b(blocks):
    out = []
    for b in blocks:
        out.append({'title': b['title'], 'servings': b['servings'] or 2, 'servingsInferred': b['servings'] is None,
                    'chapter': b['chapter'], 'zone': 'B', 'pages': b['pages'],
                    'ingredients': [parse_ingredient(x) for x in b['ingredients']],
                    'steps': build_steps(b['steps_raw'])})
    return out


def finalize_c(recipes):
    out = []
    for r in recipes:
        out.append({'title': r['title'], 'number': r['number'], 'servings': 2, 'servingsInferred': False,
                    'chapter': r['chapter'], 'zone': 'C', 'pages': sorted(r['pages']),
                    'ingredients': build_zone_c_ingredients(r['ingredients']),
                    'steps': build_steps(r['steps_raw'])})
    return out


if __name__ == '__main__':
    blocks, images = parse_zone_b()
    rc = parse_zone_c()
    zb = finalize_b(blocks)
    zc = finalize_c(rc)
    data = {'zoneB': zb, 'zoneC': zc, 'images': images}
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('zoneB:', len(zb), 'zoneC:', len(zc), 'images:', len(images))
    bad = [b for b in zb if not b['title'] or not title_is_valid(b['title'])]
    print('invalid titles:', [(b['title'], b['pages']) for b in bad])
    print()
    print('--- image candidates (idx, xref, page, prev, next) ---')
    for k, im in enumerate(images):
        prev = zb[im['prev_block']]['title'] if im['prev_block'] is not None else '-'
        nxt = zb[im['next_block']]['title'] if im['next_block'] is not None else '-'
        print('%3d | xref %3d | p%-3d | prev: %-42s | next: %s' % (k, im['xref'], im['page'],
                                                                 (prev or '')[:42], nxt or '-'))
