"""v6: Zone-C-Titelerkennung mit Warteschlange, Fusszeilen- und URL-Filter."""
import json
import re

import parse3 as P
import parse5 as P5
import os
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
ROOT = _os.path.dirname(_os.path.dirname(HERE))
WORK = _os.environ.get('RECIPES_WORK') or _os.path.join(HERE, '.work')
GEN = _os.environ.get('RECIPES_GEN') or _os.path.join(HERE, 'gen')
PDF = _os.environ.get('RECIPES_PDF') or ''
_os.makedirs(WORK, exist_ok=True)


OUT = os.path.join(WORK, 'recipes_v6.json')

# Fuelltext der PDF (Hinweiszeilen zwischen den Kapiteln) gehoeren nicht zu den Schritten.
FILLER_RE = re.compile(r'Weitere ausgewählte Rezepte|für dieses Kapitel vorgemerkt')
URL_RE = re.compile(r'(https?://|www\.|\.html?$|\.de/|\.com/|goo\.gl|youtu\.be|youtube\.com)')
MARKER_ITEMS = {'en', 'aten', 'taten', 'für', 'f', 'zutaten', ']]', 'zubereitung', 'zubereitung:'}
BARE_TOP = {'Nordamerika', 'Asien', 'Lateinamerika & Karibik', 'Naher Osten & Nordafrika',
            'Afrika südlich der Sahara', 'Australien & Ozeanien', 'Internationale Klassiker',
            'Europa', 'Afrika'}
EXTRA_FOOTERS = {'4 USA – Westen & Hawa'}
TITLE_LINE_RE = re.compile(r'^(\d{1,2})\.\s*(\S.*)$')
NOT_TITLE_CONT_RE = re.compile(r'^(Zutaten|Menge|Zutat|Zubereitung|\d{1,2}\.)', re.I)


def new_recipe(number, title, page):
    return {'title': title, 'number': number, 'servings': 2, 'ingredients': [],
            'steps_raw': [], 'images': [], 'pages': {page}, 'zone': 'C',
            'chapter': {'top': 'US-Klassiker', 'sub': None}}


def parse_zone_c():
    """Zone C: Titel sind nummerierte Zeilen bei x <= 76; Zutaten folgen nicht immer direkt."""
    items = []
    for pno in range(160, 190):
        items.extend(P.by_page.get(pno, []))
    n = len(items)
    recipes = []
    pending = []          # Titel, deren Zutatenzeile noch nicht gesehen wurde
    cur = None
    state = None
    i = 0
    while i < n:
        it = items[i]
        if it['kind'] == 'img':
            i += 1
            continue
        text = it['text'].strip()
        if re.match(r'^(Menge|Zutat)$', text):
            i += 1
            continue
        if P.ZUBEREITUNG_RE.match(text):
            state = 'steps'
            if cur is not None:
                cur['pages'].add(it['page'])
            i += 1
            continue
        if P.ZUTATEN_RE.match(text):
            direct = bool(pending) and items[i - 1] is pending[-1]['item']
            chosen = None
            if pending:
                chosen = pending.pop() if direct else pending.pop(0)
            if chosen is not None and (cur is None or state == 'steps'):
                if cur is not None and (cur['ingredients'] or cur['steps_raw']):
                    recipes.append(cur)
                cur = new_recipe(chosen['number'], chosen['title'], it['page'])
            elif chosen is None and state == 'steps' and cur is not None:
                recipes.append(cur)
                cur = new_recipe(None, None, it['page'])
            state = 'ingredients'
            if cur is not None:
                cur['pages'].add(it['page'])
            i += 1
            continue
        m = TITLE_LINE_RE.match(text)
        if m and it.get('x', 0) <= 76:
            j2 = i + 1
            title_lines = [m.group(2).strip()]
            while j2 < n and P.is_text(items[j2]) and items[j2].get('x', 0) <= 76 \
                    and items[j2]['page'] == items[j2 - 1]['page'] \
                    and 0 < (items[j2]['y'] - items[j2 - 1]['y']) < 30 \
                    and not NOT_TITLE_CONT_RE.match(items[j2]['text'].strip()):
                title_lines.append(items[j2]['text'].strip())
                j2 += 1
            pending.append({'number': int(m.group(1)), 'title': ' '.join(title_lines).strip(),
                            'item': items[j2 - 1]})
            i = j2
            continue
        if cur is not None:
            cur['pages'].add(it['page'])
            if P.CHAPTER_LINE_RE.match(text) or P.SOURCE_LINE_RE.match(text):
                # Kapitelueberschrift oder Quellenangabe — gehoert nicht zum Rezept.
                i += 1
                continue
            if state == 'ingredients':
                cur['ingredients'].append(it)
            elif state == 'steps':
                cur['steps_raw'].append(it)
        i += 1
    if cur is not None and (cur['ingredients'] or cur['steps_raw']):
        recipes.append(cur)
    return recipes


def footer_set(zone_b):
    out = set(BARE_TOP) | set(EXTRA_FOOTERS)
    for r in zone_b:
        for key in ('top', 'sub'):
            val = r['chapter'].get(key)
            if val:
                out.add(re.sub(r'^\d+\.\s*', '', val).strip())
    return out


def is_footer(step, footers):
    s = step.strip()
    if s in footers:
        return True
    if s.endswith(('.', '!', '?', ':')):
        return False
    return any(len(s) >= 10 and f.startswith(s) for f in footers)



# Abkuerzungen, nach deren Punkt NICHT getrennt wird.
ABBREV = {'z', 'b', 'ca', 'bzgl', 'ggf', 'inkl', 'exkl', 'usw', 'bzw', 'evtl',
          'vgl', 'nr', 'u', 'a', 'm', 's', 'st', 'tl', 'el', 'g', 'kg', 'ml',
          'min', 'std', 'dr', 'prof', 'sog', 'max', 'bspw', 'etc', 'abs'}

MIN_STEP = 15


def split_sentences(text):
    """Teilt einen Fliesstext in Saetze.

    Die PDF schreibt die Zubereitung als fortlaufenden Absatz. Ohne diese
    Aufteilung bekommt jedes Rezept nur einen einzigen Schritt.
    """
    parts = []
    buf = ''
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        buf += ch
        if ch in '.!?':
            j = i + 1
            while j < n and text[j] == ' ':
                j += 1
            if j < n and (text[j].isupper() or text[j].isdigit()):
                word = re.split(r'[\s(]', buf.strip())[-1].rstrip('.!?')
                short = bool(re.fullmatch(r'[A-Za-zÄÖÜäöü]', word))
                dotted = '.' in word
                if word.lower() not in ABBREV and not short and not dotted:
                    parts.append(buf.strip())
                    buf = ''
        i += 1
    if buf.strip():
        parts.append(buf.strip())

    merged = []
    for part in parts:
        if len(part) < MIN_STEP and merged:
            merged[-1] = merged[-1] + ' ' + part
        else:
            merged.append(part)
    return merged

def clean_recipe(r, footers):
    steps = []
    for s in r['steps']:
        st = s.strip()
        if not st or URL_RE.search(st) or FILLER_RE.search(st) or is_footer(st, footers):
            continue
        steps.append(st)
    r['steps'] = steps
    r['steps'] = [s for part in steps for s in split_sentences(part)]
    r['ingredients'] = [i for i in r['ingredients']
                        if (i.get('item') or '').strip().lower() not in MARKER_ITEMS]
    return r


if __name__ == '__main__':
    blocks, images = P5.parse_zone_b()
    rc = parse_zone_c()
    zb = P.finalize_b(blocks)
    zc = P.finalize_c(rc)
    footers = footer_set(zb)
    zb = [clean_recipe(r, footers) for r in zb]
    zc = [clean_recipe(r, footers) for r in zc]
    data = {'zoneB': zb, 'zoneC': zc, 'images': images}
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('zoneB:', len(zb), 'zoneC:', len(zc), 'images:', len(images))
    print('zoneC Nummern:', [r['number'] for r in zc])
    for r in zc:
        print('%2s %-62s Z=%2d S=%2d' % (r['number'], (r['title'] or '???')[:62],
                                          len(r['ingredients']), len(r['steps'])))
    print('Fusszeilen:', len(footers))
    print('fehlende Titel Zone B:', [r['title'] for r in zb if not r['title']])
    print('fehlende Titel Zone C:', [r['number'] for r in zc if not r['title']])
