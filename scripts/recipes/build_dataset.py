# Baut den finalen Rezeptdatensatz aus den Parser-Ergebnissen, den Reparaturen
# und den kuratierten Einzelrezepten.
import json
import os
import re
import sys
import unicodedata

from zone_a import ZONE_A
from zone_e1 import ZONE_E1
from zone_e2a import ZONE_E2A
from zone_e2b import ZONE_E2B
from zone_e3 import ZONE_E3
from zone_f1 import ZONE_F1
from tags import tags_for, ALLOWED_TAGS, TAG_ORDER
from side_dishes import sides_for
from side_catalogue import CATALOGUE, normalize_sides
from austrian import austrianize_recipe
import importlib

try:
    from zone_h1 import ZONE_H1
except ImportError:
    ZONE_H1 = []

# Zone I: Rezepte aus abfotografierten Seiten, ohne Quellenangabe.
ZONE_I = []
for _index in range(1, 4):
    try:
        _module = importlib.import_module('zone_i%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_I%d' % _index, []))

for _index in range(1, 5):
    try:
        _module = importlib.import_module('zone_j%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_J%d' % _index, []))

# Zone K: Rezepte der neuen Kategorie Rock & Cook.
for _index in range(1, 4):
    try:
        _module = importlib.import_module('zone_k%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_K%d' % _index, []))
# Zone L: chinesische Gerichte aus abfotografierten Seiten.
for _index in range(1, 4):
    try:
        _module = importlib.import_module('zone_l%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_L%d' % _index, []))

# Zone M: Wokgerichte, asiatische Klassiker und deutsche Gerichte.
for _index in range(1, 4):
    try:
        _module = importlib.import_module('zone_m%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_M%d' % _index, []))

# Zone N: Fingerfood, Tapas, Burger und die neue Gerichteauswahl.
for _index in range(1, 12):
    try:
        _module = importlib.import_module('zone_n%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_N%d' % _index, []))

# Zone R: Rock & Cook, neu formulierte Gerichte aus dem Kochbuch.
for _index in range(1, 3):
    try:
        _module = importlib.import_module('zone_r%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_R%d' % _index, []))

# Zone T: Beilagen, Saucen und Salate als eigene Rezepte.
for _index in range(1, 3):
    try:
        _module = importlib.import_module('zone_t%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_T%d' % _index, []))

# Zone U: Beef Tartar in fuenf Varianten fuer die Tapas-Kategorie.
try:
    from zone_u1 import ZONE_U1
except ImportError:
    ZONE_U1 = []
ZONE_I.extend(ZONE_U1)

# Zone V: eigene Kompositionen nach den Gerichten der eigenen Speisekarten.
for _index in range(1, 10):
    try:
        _module = importlib.import_module('zone_v%d' % _index)
    except ImportError:
        continue
    ZONE_I.extend(getattr(_module, 'ZONE_V%d' % _index, []))

# Zone S: Gerichte, die beim Abgleich der abfotografierten Seiten fehlten.
try:
    from zone_s1 import ZONE_S1
except ImportError:
    ZONE_S1 = []
ZONE_I.extend(ZONE_S1)

import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
ROOT = _os.path.dirname(_os.path.dirname(HERE))
WORK = _os.environ.get('RECIPES_WORK') or _os.path.join(HERE, '.work')
GEN = _os.environ.get('RECIPES_GEN') or _os.path.join(HERE, 'gen')
PDF = _os.environ.get('RECIPES_PDF') or ''
_os.makedirs(WORK, exist_ok=True)



# --- Zone G: die neuen Rezepte mit Sonderkategorien
ZONE_G = []
for _index in range(1, 11):
    try:
        _module = importlib.import_module('zone_g%d' % _index)
    except ImportError:
        continue
    ZONE_G.extend(getattr(_module, 'ZONE_G%d' % _index, []))


SRC = os.path.join(WORK, 'recipes_v6.json')
OUT = os.path.join(ROOT, 'public', 'data', 'recipes.json')
PLAN = os.path.join(WORK, 'image-plan.json')
GEN_DIR = GEN

data = json.load(open(SRC, encoding='utf-8'))
zb = data['zoneB']
zc = sorted(data['zoneC'], key=lambda r: r['number'])

UNIT_MAP = {
    'Stk': '', 'Stk.': '', 'St': '', 'St.': '', 'pcs': '',
    'Pck': 'Packung', 'Pck.': 'Packung', 'Packungen': 'Packung',
    'Msp': 'Msp', 'Msp.': 'Msp',
    'tsp': 'TL', 'tbsp': 'EL', 'cups': 'cup',
    'Zehe': 'Zehe', 'Zehen': 'Zehe', 'Blatt': 'Blatt', 'Blätter': 'Blatt',
    'Scheiben': 'Scheibe', 'Stangen': 'Stange', 'Zweige': 'Zweig',
    'Dosen': 'Dose', 'Gläser': 'Glas', 'Prisen': 'Prise', 'Tassen': 'Tasse',
    'Kugeln': 'Kugel', 'Ringe': 'Ring', 'Stiele': 'Stiel', 'Köpfe': 'Kopf',
    'Tropfen': 'Tropfen', 'Becher': 'Becher', 'Schuss': 'Schuss',
    'Flasche': 'Flasche', 'Bund': 'Bund', 'Glas': 'Glas', 'Dose': 'Dose',
    'Prise': 'Prise', 'Tasse': 'Tasse', 'Kugel': 'Kugel', 'Ring': 'Ring',
    'Stiel': 'Stiel', 'Kopf': 'Kopf', 'Stange': 'Stange', 'Zweig': 'Zweig',
    'Würfel': 'Würfel', 'Packerl': 'Packerl', 'Spritzer': 'Spritzer',
    'Scheibe': 'Scheibe', 'cm': 'cm', 'mm': 'mm',
}


def slugify(text):
    text = text.lower()
    text = text.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return text


def ing(amount, unit, item, note=None, group=None, estimated=False):
    return {'amount': amount, 'unit': unit, 'item': item, 'note': note,
            'group': group, 'estimated': estimated}


def norm_unit(unit):
    if unit is None:
        return ''
    u = unit.strip()
    return UNIT_MAP.get(u, u)


def round_amount(value):
    if value is None:
        return None
    return round(float(value), 2)


def find(zone, title):
    for r in zone:
        if r['title'] == title:
            return r
    raise SystemExit('Rezept nicht gefunden: %s' % title)


def notes(r, *texts):
    r.setdefault('dataNotes', [])
    for t in texts:
        if t not in r['dataNotes']:
            r['dataNotes'].append(t)


def set_steps(r, texts):
    r['steps'] = list(texts)


# ---------------------------------------------------------------- Reparaturen
def repair_range(r):
    """Bereichsangaben wie '90 -120 g Mehl' in amount/unit/note aufloesen."""
    pat = re.compile(r'^[–-]\s*(\d+(?:[.,]\d+)?(?:/\d+)?)\s*(\S+)\s+(.*)$')
    for i in r['ingredients']:
        item = i.get('item') or ''
        m = pat.match(item)
        if not m:
            continue
        upper, tail = m.group(1), m.group(3).strip()
        unit = ''
        parts = tail.split(' ', 1)
        if parts[0] in UNIT_MAP or parts[0] in ('g', 'kg', 'ml', 'l', 'EL', 'TL'):
            unit = parts[0]
            tail = parts[1].strip() if len(parts) > 1 else ''
        i['unit'] = unit
        i['item'] = tail
        base = ('%g' % round_amount(i['amount'])) if i['amount'] is not None else ''
        i['note'] = '%s–%s %s' % (base, upper, unit) if unit else '%s–%s' % (base, upper)


def repair_zone_b():
    # --- Schoko-Eclairs: Gruppen Brandteig / Fuellung / Glasur
    r = find(zb, 'Schoko-Eclairs')
    r['ingredients'] = [
        ing(100, 'ml', 'Wasser', group='Brandteig'),
        ing(40, 'g', 'Butter', group='Brandteig'),
        ing(60, 'g', 'Mehl', group='Brandteig'),
        ing(2, '', 'Eier', group='Brandteig'),
        ing(200, 'ml', 'Milch', group='Füllung'),
        ing(20, 'g', 'Vanillepuddingpulver', group='Füllung'),
        ing(20, 'g', 'Zucker', group='Füllung'),
        ing(60, 'g', 'Schokolade', group='Glasur'),
        ing(30, 'ml', 'Schlagobers', group='Glasur'),
    ]

    # --- Ungarisches Gulasch: getrennte Fragmente zusammenfuehren
    r = find(zb, 'Ungarisches Gulasch')
    ings = r['ingredients']
    merged = None
    for k, i in enumerate(ings):
        if i['item'].startswith('geräuchertes scharfes Paprikapulver'):
            merged = i
            rest = ings[k + 1]
            if rest['item'].strip() == 'dulce)':
                i['item'] = i['item'].rstrip() + ' dulce)'
                del ings[k + 1]
            break
    if merged is None:
        raise SystemExit('Gulasch-Fragment nicht gefunden')

    # --- Las-Vegas-Shrimp-Cocktail
    r = find(zb, 'Las-Vegas-Shrimp-Cocktail')
    for i in r['ingredients']:
        if i['item'] == 'große Garnelen, g':
            i['item'] = 'große Garnelen, geschält'
        if i['item'] == 'ml Wasser':
            i['amount'] = 250
            i['unit'] = 'ml'
            i['item'] = 'Wasser'
            i['note'] = 'Menge in der PDF verdeckt'
            i['estimated'] = True
    notes(r, 'In der PDF verdeckt: die Wassermenge zum Pochieren der Garnelen wurde auf 250 ml geschätzt.')

    # --- Maine-Hummerweckerl: Fragment 'en' ist bereits gefiltert

    # --- Maryland-Krabbenlaibchen
    r = find(zb, 'Maryland-Krabbenlaibchen')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i['item'] == 'g' and k + 1 < len(ings) and ings[k + 1]['item'] == 'Semmelbrösel':
            ings[k] = ing(1, 'EL', 'Semmelbrösel', note='Menge in der PDF verdeckt',
                          estimated=True)
            del ings[k + 1]
            break
    notes(r, 'In der PDF verdeckt: die Menge der Semmelbrösel wurde aus der US-Klassiker-Variante (1 EL) übernommen.')

    # --- Massachusetts-Muschelsuppe
    r = find(zb, 'Massachusetts-Muschelsuppe')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i['item'] == '6' and k + 1 < len(ings) and ings[k + 1]['item'] == 'kleine Zwiebel':
            ings[k] = ing(1, '', 'kleine Zwiebel', note='Menge in der PDF verdeckt', estimated=True)
            del ings[k + 1]
            break
    ings.insert(2, ing(60, 'g', 'Bauchspeck (gewürfelt)',
                       note='Zeile in der PDF verdeckt; Menge aus der US-Klassiker-Variante',
                       estimated=True))
    ings.append(ing(None, None, 'Pfeffer'))
    notes(r, 'In der PDF verdeckt: die Zeile für den Speck fehlt hinter dem Bild; Menge und Zwiebelmenge stammen aus der US-Klassiker-Variante.')

    # --- West-Virginia-Salamirolle
    r = find(zb, 'West-Virginia-Salamirolle')
    for i in r['ingredients']:
        if i['item'] == 'optional 50 g Provolone':
            i['amount'] = 50
            i['unit'] = 'g'
            i['item'] = 'Provolone'
            i['note'] = 'optional'

    # --- Buttermilch-Biscuits mit Wurstgravy
    r = find(zb, 'Buttermilch-Biscuits mit Wurstgravy')
    r['ingredients'] = [
        ing(150, 'g', 'Mehl', group='Biscuits'),
        ing(1, 'TL', 'Backpulver', group='Biscuits'),
        ing(45, 'g', 'kalte Butter', group='Biscuits'),
        ing(90, 'ml', 'Buttermilch', group='Biscuits'),
        ing(None, None, 'Salz', group='Biscuits'),
        ing(160, 'g', 'Bratwurstbrät', group='Sauce'),
        ing(15, 'g', 'Mehl', group='Sauce'),
        ing(220, 'ml', 'Milch', group='Sauce'),
        ing(None, None, 'Pfeffer', group='Sauce'),
    ]
    set_steps(r, [
        'Mehl, Backpulver, Salz und Butter krümelig mischen, Buttermilch kurz einarbeiten, ausstechen und bei 220 °C 12–15 Minuten backen.',
        'Wurstbrät braten, Mehl einrühren, Milch angießen und dicklich kochen; kräftig pfeffern und über die Biscuits geben.',
    ])
    notes(r, 'In der PDF verdeckt: der letzte Schritt wurde aus den Fragmenten „kräftig pfeffer" und „die Biscuits geben." zusammengeführt.')

    # --- Huhn mit Waffeln
    r = find(zb, 'Huhn mit Waffeln')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i.get('group') == 'Öl zum Braten. Waffeln':
            i['group'] = 'Waffeln'
            ings.insert(k, ing(None, None, 'Öl zum Braten'))
            for j in range(k + 1, len(ings)):
                if ings[j]['group'] is None and ings[j]['item'] != 'Ahornsirup':
                    ings[j]['group'] = 'Waffeln'
            break
    set_steps(r, [
        'Huhn in Buttermilch ziehen lassen, würzen, mehlieren und knusprig braten.',
        'Aus Mehl, Backpulver, Ei, Milch und Butter Waffelteig rühren und zwei große Waffeln backen.',
        'Huhn darauf anrichten und mit Ahornsirup servieren.',
    ])
    notes(r, 'In der PDF verdeckt: der letzte Schritt wurde aus den Fragmenten „Huhn darauf anrichten un" und „Ahornsirup servieren." zusammengeführt.')

    # --- Louisiana-Gumbo
    r = find(zb, 'Louisiana-Gumbo')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i['item'] == '50' and k + 1 < len(ings) and ings[k + 1]['item'].startswith('g Hühneroberkeule'):
            ings[k] = ing(50, 'g', 'Hühneroberkeule ohne Knochen')
            del ings[k + 1]
            break

    # --- Mississippi-Mud-Pie
    r = find(zb, 'Mississippi-Mud-Pie')
    for i in r['ingredients']:
        if i['item'] == 'g' and i['amount'] == 120:
            i['unit'] = 'g'
            i['item'] = 'Keksbrösel'
    notes(r, 'In der PDF verdeckt: die Zutat hinter „120 g" wurde aus dem Zubereitungstext („Keksbrösel mit Butter") ergänzt.')

    # --- Tennessee-Nashville-Hot-Chicken
    r = find(zb, 'Tennessee-Nashville-Hot-Chicken')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i['item'] == '400' and k + 1 < len(ings) and ings[k + 1]['item'] == 'rkeulenfilet':
            ings[k] = ing(400, 'g', 'Hühneroberkeulenfilet')
            del ings[k + 1]
            break

    # --- Tres-Leches-Kuchen
    r = find(zb, 'Tres-Leches-Kuchen')
    r['ingredients'] = [
        ing(120, 'g', 'Mehl'),
        ing(1, 'TL', 'Backpulver'),
        ing(3, '', 'Eier'),
        ing(90, 'g', 'Zucker'),
        ing(60, 'ml', 'Milch'),
        ing(100, 'ml', 'Kondensmilch', group='Tränke'),
        ing(100, 'ml', 'Milch', group='Tränke'),
        ing(80, 'ml', 'Schlagobers', group='Tränke'),
        ing(100, 'ml', 'Schlagobers', group='Topping'),
    ]

    # --- Arepas mit Huhn und Avocado
    r = find(zb, 'Arepas mit Huhn und Avocado')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i['item'].startswith('vorgekochtes weißes Maismehl'):
            i['item'] = 'vorgekochtes weißes Maismehl (z. B. Harina PAN)'
        if i['item'] == 'ml warmes' and k + 1 < len(ings) and ings[k + 1]['item'] == 'Wasser':
            ings[k] = ing(240, 'ml', 'warmes Wasser', note='Menge in der PDF verdeckt',
                          estimated=True)
            del ings[k + 1]
            break
    notes(r, 'In der PDF verdeckt: die Wassermenge wurde auf 240 ml geschätzt (Verhältnis 1 : 1,5 zum Maismehl).')

    # --- Argentinisches Asado
    r = find(zb, 'Argentinisches Asado')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i['item'].startswith('grobes Salz'):
            i['item'] = 'grobes Salz'
            for j in range(k + 1, len(ings)):
                ings[j]['group'] = 'Chimichurri'
            break
    notes(r, 'In der PDF verdeckt: die Zutaten ab „Petersilie" gehören zur Chimichurri-Gruppe.')

    # --- Pierogi mit Erdäpfeln und Topfen
    r = find(zb, 'Pierogi mit Erdäpfeln und Topfen')
    r['ingredients'] = [
        ing(180, 'g', 'Mehl', group='Teig'),
        ing(90, 'ml', 'warmes Wasser', group='Teig'),
        ing(1, 'TL', 'Öl', group='Teig'),
        ing(None, None, 'Salz', group='Teig'),
        ing(250, 'g', 'Erdäpfel', group='Füllung'),
        ing(100, 'g', 'Topfen', group='Füllung'),
        ing(0.5, '', 'Zwiebel', group='Füllung'),
        ing(15, 'g', 'Butter', group='Füllung'),
        ing(None, None, 'Pfeffer', group='Füllung'),
    ]

    # --- Gulab Jamun
    r = find(zb, 'Gulab Jamun')
    ings = r['ingredients']
    for k, i in enumerate(ings):
        if i.get('group') == 'Öl. Sirup':
            i['group'] = 'Sirup'
            ings.insert(k, ing(None, None, 'Öl zum Frittieren'))
            for j in range(k + 2, len(ings)):
                ings[j]['group'] = 'Sirup'
            break

    # --- Weitere Schritte mit abgeschnittenem Text (hinter Bildern verborgen)
    r = find(zb, 'New-York-Bagels')
    set_steps(r, [
        'Mehl, Germ, Wasser, Zucker und Salz 8 Minuten kneten und 45 Minuten gehen lassen.',
        'Zwei große oder vier kleine Ringe formen, kurz in Wasser mit Honig je Seite in Wasser kochen, '
        'bestreuen und bei 220 °C 18–22 Minuten backen.',
    ])
    notes(r, 'In der PDF verdeckt: der Schritt wurde aus den Fragmenten „je Seite" und „n kochen," '
             'zu „je Seite in Wasser kochen" ergänzt.')

    r = find(zb, 'New-York-Cheesecake')
    set_steps(r, [
        'Keksboden in eine 16–18-cm-Form drücken.',
        'Frischkäse mit Zucker, Ei, Sauerrahm, Vanille und Zitrone glatt rühren, einfüllen und '
        'bei 160 °C etwa 40 Minuten backen.',
        'Langsam auskühlen und mehrere Stunden kühlen.',
    ])
    notes(r, 'In der PDF verdeckt: die Backzeit wurde aus dem Fragment „etwa 40 M" zu '
             '„etwa 40 Minuten backen" ergänzt.')

    r = find(zb, 'West-Virginia-Salamirolle')
    set_steps(r, [
        'Hefeteig kneten und 45 Minuten gehen lassen.',
        'In vier Stücke teilen, mit Salami und optional Käse füllen, verschließen und '
        '15 Minuten ruhen lassen.',
        'Bei 180 °C 18–22 Minuten backen.',
    ])
    r['tip'] = 'US-„pepperoni“ bedeutet würzige Salami.'
    notes(r, 'In der PDF verdeckt: die Backzeit wurde aus dem Fragment „B 8–22 Minuten backen." '
             'zu „Bei 180 °C 18–22 Minuten backen." ergänzt.')

    r = find(zb, 'Alabama-Bananenpudding')
    set_steps(r, [
        'Pudding aus Milch, Pulver und Zucker kochen und abkühlen lassen.',
        'Kekse, Bananenscheiben und Pudding in Gläsern schichten.',
        'Mit geschlagenem Obers abschließen und mindestens 1 Stunde kühlen.',
    ])
    notes(r, 'In der PDF verdeckt: das Ende des Schritts wurde aus dem Fragment „und Pudding in" '
             'zu „und Pudding in Gläsern schichten" ergänzt.')

    r = find(zb, 'South-Carolina-Garnelen mit Maisgrieß')
    set_steps(r, [
        'Polenta in Milch und Wasser cremig kochen, Butter und Käse einrühren.',
        'Speck knusprig braten, Knoblauch und Garnelen kurz mitbraten, würzen und mit '
        'Zitronensaft abschmecken.',
        'Auf dem Teller anrichten und servieren.',
    ])
    notes(r, 'In der PDF verdeckt: der letzte Schritt wurde aus dem Fragment „Auf de" zu '
             '„Auf dem Teller anrichten und servieren." ergänzt.')

    r = find(zb, 'Hawaiianische Poke-Bowl')
    set_steps(r, [
        'Reis garen und mit Reisessig würzen.',
        'Lachs würfeln und kurz mit Sojasauce und Sesamöl marinieren.',
        'Mit Avocado, Gurke, Edamame und Sesam auf Reis anrichten.',
        'Für Rohverzehr geeigneten Fisch verwenden.',
    ])
    notes(r, 'In der PDF verdeckt: das Ende des letzten Schritts wurde aus dem Fragment „Für Rohver" '
             'zu „Für Rohverzehr geeigneten Fisch verwenden." ergänzt.')

    # --- Schritte mit abgeschnittenem Text
    r = find(zb, 'New-Hampshire-Apfelmost-Donuts')
    set_steps(r, [
        'Apfelsaft auf etwa 60 ml einkochen und abkühlen.',
        'Mit Ei, Butter und Milch verrühren, trockene Zutaten unterheben und in gefettete Donutform füllen.',
        'Bei 180 °C 12–15 Minuten backen und noch warm in Zimtzucker wenden.',
    ])
    notes(r, 'In der PDF verdeckt: der letzte Schritt wurde aus den Fragmenten „in Zim" und „den." zu „in Zimtzucker wenden." ergänzt.')

    r = find(zb, 'New-York-Pizza')
    set_steps(r, [
        'Teig sehr dünn und groß ausziehen, Tomaten dünn aufstreichen und Käse verteilen.',
        'Auf vorgeheiztem Blech oder Pizzastein bei 250 °C 7–10 Minuten backen, bis der Boden knusprig, aber noch faltbar ist.',
    ])
    notes(r, 'In der PDF verdeckt: das Ende des letzten Schritts wurde zu „noch faltbar ist." ergänzt.')

    r = find(zb, 'Philadelphia-Cheesesteak')
    set_steps(r, [
        'Zwiebel und Paprika kräftig anbraten, Fleisch sehr heiß und kurz mitbraten.',
        'Mit Salz und Pfeffer würzen, Käse darauf schmelzen lassen und in warmen Weckerln servieren.',
    ])
    notes(r, 'In der PDF verdeckt: der letzte Schritt wurde aus den Fragmenten „in war" und „n servieren." zu „in warmen Weckerln servieren." ergänzt.')

    r = find(zb, 'Mississippi-Mud-Pie')
    r['steps'] = [
        'Keksbrösel mit Butter in eine kleine Form drücken und 8 Minuten bei 175 °C backen.',
        'Schokolade mit 80 ml Obers schmelzen, abkühlen und mit Frischkäse und Zucker verrühren.',
        'Auf den Boden geben, mindestens 2 Stunden kühlen und mit geschlagenem Obers servieren.',
    ]

    r = find(zb, 'Chicagoer Deep-Dish-Pizza')
    r['steps'] = [
        'Teig kneten und 45 Minuten gehen lassen.',
        'Eine 20-cm-Form einölen und Teig mit hohem Rand einlegen.',
        'Zuerst Mozzarella, dann Salsiccia, dick eingekochte Tomaten und Parmesan einschichten; bei 220 °C 25–30 Minuten backen.',
    ]
    notes(r, 'In der PDF verdeckt: der dritte Schritt wurde aus zwei Fragmenten zusammengeführt.')

    r = find(zb, 'Indiana-Schweinefleisch-Sandwich')
    r['steps'] = [
        'Filet in zwei Stücke schneiden, sehr flach klopfen, salzen und klassisch in Mehl, Ei und Brösel panieren.',
        'In Öl goldbraun braten. In Weckerl mit Gurkerl, Salat und Senf servieren; das Schnitzel darf typisch deutlich über den Rand des Weckerls hinausragen.',
    ]
    notes(r, 'In der PDF verdeckt: das Ende des letzten Schritts wurde zu „über den Rand des Weckerls hinausragen." ergänzt.')

    r = find(zb, 'Hawaiianischer Thunfisch mit Sesam')
    r['steps'] = [
        'Thunfisch trocken tupfen, in Sesam drücken und in sehr heißem Öl je Seite 30–45 Sekunden anbraten, innen roh lassen. In Scheiben schneiden, mit Sojasauce, Sesamöl und Limette servieren.',
        'Für vollständig gegarte Variante länger braten.',
    ]
    notes(r, 'In der PDF verdeckt: der erste Schritt wurde aus zwei Fragmenten zusammengeführt.')

    r = find(zb, 'Alaska-Königslachs')
    r['steps'] = [
        'Öl, Senf, Honig und Zitronensaft verrühren und auf den Lachs streichen.',
        'Bei 190 °C je nach Dicke 10–14 Minuten garen.',
        'Mit Dill und Pfeffer servieren.',
    ]
    notes(r, 'In der PDF verdeckt: der letzte Schritt wurde zu „Mit Dill und Pfeffer servieren." ergänzt.')

    for r in zb:
        repair_range(r)


# ------------------------------------------------------------------ Aufbau
def clean_ingredient(i):
    return {
        'amount': round_amount(i.get('amount')),
        'unit': norm_unit(i.get('unit')),
        'item': (i.get('item') or '').strip(),
        'note': i.get('note'),
        'group': i.get('group'),
        'estimated': bool(i.get('estimated')),
    }


def strip_number(text):
    return re.sub(r'^\d+(?:\.\d+)*\.?\s*', '', text or '').strip()


# Die Sammlung "Weltkueche" ist nach Regionen aufgeteilt, damit die Auswahl
# in der App kleinteiliger ist.
REGION_COLLECTIONS = {
    'Europa': 'europa',
    'Asien': 'asien',
    'Afrika südlich der Sahara': 'afrika',
    'Naher Osten & Nordafrika': 'naher-osten',
    'Lateinamerika & Karibik': 'lateinamerika',
    'Nordamerika': 'nordamerika',
    'Australien & Ozeanien': 'australien',
    'Internationale Klassiker': 'klassiker',
}


def collection_for(region):
    """Leitet die Sammlung aus der Region ab."""
    return REGION_COLLECTIONS.get(strip_number(region), 'klassiker')



def build():
    repair_zone_b()

    recipes = []
    plan = {}
    ids = set()
    missing_photos = []

    def add_id(base):
        slug = base or 'rezept'
        n = 2
        while slug in ids:
            slug = '%s-%d' % (base, n)
            n += 1
        ids.add(slug)
        return slug

    # --- Zone B (Weltkueche)
    for idx, r in enumerate(zb):
        rid = add_id(slugify(r['title']))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        servings_note = None
        if r['servingsInferred']:
            servings_note = ('Die PDF nennt keine Personenzahl; 2 Portionen sind der Standard '
                             'dieser Sammlung.')
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': collection_for(r['chapter']['top']),
            'region': strip_number(r['chapter']['top']),
            'category': strip_number(r['chapter']['sub']) or None,
            'servings': r['servings'],
            'servingsEstimated': bool(r['servingsInferred']),
            'servingsNote': servings_note,
            'image': image['file'],
            'imageSource': image['source'],
            'description': None,
            'tip': None,
            'details': [],
            'dataNotes': r.get('dataNotes', []),
            'origin': 'pdf',
            'sourcePages': r['pages'],
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s, 'group': None} for s in r['steps']],
        })

    # --- Zone C (US-Klassiker)
    zb_by_title = {r['title']: idx for idx, r in enumerate(zb)}
    for r in zc:
        rid = add_id(slugify(r['title']))
        num = r['number']
        note_list = list(r.get('dataNotes', []))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': 'us-klassiker',
            'region': 'US-Klassiker',
            'category': None,
            'servings': r['servings'],
            'servingsEstimated': bool(r['servingsInferred']),
            'servingsNote': None,
            'image': image['file'],
            'imageSource': image['source'],
            'description': None,
            'tip': None,
            'details': [],
            'dataNotes': note_list,
            'origin': 'pdf',
            'sourcePages': r['pages'],
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s, 'group': None} for s in r['steps']],
        })

    # --- Zone A (Einzelrezepte)
    for r in ZONE_A:
        rid = add_id(slugify(r['title']))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': 'einzelrezepte',
            'region': r['top'],
            'category': r['sub'],
            'servings': r['servings'],
            'servingsEstimated': bool(r['servingsEstimated']),
            'servingsNote': r.get('servingsNote'),
            'image': image['file'],
            'imageSource': image['source'],
            'description': r.get('description'),
            'tip': r.get('tip'),
            'details': r.get('details', []),
            'dataNotes': r.get('dataNotes', []),
            'origin': 'pdf',
            'sourcePages': r['pages'],
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s['text'], 'group': s.get('group')} for s in r['steps']],
        })

    # --- Zone E (eigene Ergaenzungen): schliessen die Unterregionen auf je zehn Rezepte
    for r in ZONE_E1 + ZONE_E2A + ZONE_E2B + ZONE_E3 + ZONE_F1:
        rid = add_id(slugify(r['id']))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': collection_for(r['region']),
            'region': r['region'],
            'category': r['category'],
            'servings': r['servings'],
            'servingsEstimated': bool(r.get('servingsEstimated', True)),
            'servingsNote': r.get('servingsNote'),
            'image': image['file'],
            'imageSource': image['source'],
            'description': r.get('description'),
            'tip': r.get('tip'),
            'details': r.get('details', []),
            'dataNotes': r.get('dataNotes', []),
            'origin': 'eigen',
            'sourcePages': [],
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s['text'], 'group': s.get('group')} for s in r['steps']],
        })

    # --- Zone G: Rezepte mit Sonderkategorien (Airfryer, vegetarisch, Suppen ...)
    for r in ZONE_G:
        rid = add_id(slugify(r['id']))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': collection_for(r['region']),
            'region': r['region'],
            'category': r['category'],
            'servings': r['servings'],
            'servingsEstimated': bool(r.get('servingsEstimated', True)),
            'servingsNote': r.get('servingsNote'),
            'image': image['file'],
            'imageSource': image['source'],
            'description': r.get('description'),
            'tip': r.get('tip'),
            'details': r.get('details', []),
            'tags': list(r.get('tags', [])),
            'dataNotes': r.get('dataNotes', []),
            'origin': 'eigen',
            'sourcePages': [],
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s['text'], 'group': s.get('group')} for s in r['steps']],
        })

    # --- Zone H: weitere Einzelrezepte
    for r in ZONE_H1:
        rid = add_id(slugify(r['id']))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': 'einzelrezepte',
            'region': r['region'],
            'category': r['category'],
            'servings': r['servings'],
            'servingsEstimated': bool(r.get('servingsEstimated', True)),
            'servingsNote': r.get('servingsNote'),
            'image': image['file'],
            'imageSource': image['source'],
            'description': r.get('description'),
            'tip': r.get('tip'),
            'details': r.get('details', []),
            'tags': list(r.get('tags', [])),
            'dataNotes': r.get('dataNotes', []),
            'origin': 'eigen',
            'sourcePages': [],
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s['text'], 'group': s.get('group')} for s in r['steps']],
        })

    # --- Zone I: Rezepte aus abfotografierten Seiten (ohne Quellenangabe)
    for r in ZONE_I:
        rid = add_id(slugify(r['id']))
        path = os.path.join(GEN_DIR, rid + '.jpg')
        if not os.path.exists(path):
            missing_photos.append((rid, r['title']))
            continue
        image = {'type': 'ai', 'slug': rid, 'file': rid + '.webp', 'source': 'ai'}
        plan[rid] = image
        recipes.append({
            'id': rid,
            'title': r['title'],
            'collection': collection_for(r['region']),
            'region': r['region'],
            'category': r['category'],
            'servings': r['servings'],
            'servingsEstimated': bool(r.get('servingsEstimated', True)),
            'servingsNote': r.get('servingsNote'),
            'image': image['file'],
            'imageSource': image['source'],
            'description': r.get('description'),
            'tip': r.get('tip'),
            'details': r.get('details', []),
            'tags': list(r.get('tags', [])),
            'dataNotes': [],
            'origin': 'eigen',
            'sourcePages': [],
            'sourceLabel': None,
            'ingredients': [clean_ingredient(i) for i in r['ingredients']],
            'steps': [{'text': s['text'], 'group': s.get('group')} for s in r['steps']],
            'sides': list(r.get('sides') or []),
        })

    # --- Sonderkategorien vergeben (eigene Angaben plus Ableitung aus dem Text)
    for r in recipes:
        r['tags'] = tags_for(r)
        # Jedes Rezept, das eine Beilage des Katalogs ist, traegt 'zubehoer'.
        if r['title'] in CATALOGUE and 'zubehör' not in r['tags']:
            r['tags'].append('zubehör')
            r['tags'].sort(key=lambda t: TAG_ORDER.index(t) if t in TAG_ORDER else 99)
        if 'sourceLabel' not in r:
            if r['origin'] == 'pdf':
                r['sourceLabel'] = ('Quelle: Meine Rezeptsammlung 2026, Seite '
                                    + ', '.join(str(p) for p in r['sourcePages']))
            else:
                r['sourceLabel'] = 'Quelle: eigene Rezeptsammlung (Discophery)'

    # --- Beilagen und Saucen: eigene Angaben, sonst eine passende Vorschlagsliste.
    # Einzelne Zubehoer-Rezepte, die sonst nirgends als Beilage auftauchen.
    EXTRA_SIDES = {
        'pulled-pork-burger-mit-coleslaw': ['Cole Slaw'],
        'jalapeno-burger': ['Guacamole'],
        'hummus-burger-mit-granatapfel': ['Hummus'],
        'griechischer-salat': ['Tsatsiki'],
        'steak-airfryer-kraeuterbutter': ['Kräuterbutter'],
        'gemuese-vom-grill': ['Kräuteröl'],
        'beef-tartar-klassisch': ['Geröstetes Brot mit Kräutern'],
        'beef-tartar-mit-avocado': ['Geröstetes Brot mit Kräutern'],
        'beef-tartar-mit-parmesan-und-rucola': ['Geröstetes Brot mit Kräutern'],
        'beef-tartar-mit-grillgemuese': ['Geröstetes Brot mit Kräutern'],
        'beef-tartar-mit-chilisauce-und-ei': ['Geröstetes Brot mit Kräutern'],
    }
    for r in recipes:
        if not r.get('sides'):
            r['sides'] = sides_for(r)
        extra = EXTRA_SIDES.get(r['id'])
        if extra:
            known = {i for side in r['sides'] for i in side['items']}
            items = [e for e in extra if e not in known]
            if items:
                r['sides'] = list(r['sides']) + [{'label': 'Dazu passt', 'items': items}]
        # Die Beilagen auf die Katalognamen bringen, damit sie als Links
        # auf das jeweilige Beilagen-Rezept funktionieren.
        r['sides'] = normalize_sides(r.get('sides'))

    # --- Oesterreichische Begriffe
    # Die Umstellung kommt bewusst am Ende: Sonderkategorien und Beilagen
    # werden aus den deutschen Ausgangstexten abgeleitet. Beilagen-Namen und
    # Titel der Beilagen-Rezepte stammen dabei aus derselben Quelle und
    # bleiben nach der Umstellung gleich, damit die Verlinkung stimmt.
    for r in recipes:
        austrianize_recipe(r)

    # --- Validierung
    problems = []
    for r in recipes:
        if not r['title']:
            problems.append('Titel fehlt: %s' % r['id'])
        if not r['ingredients']:
            problems.append('Keine Zutaten: %s' % r['id'])
        if not r['steps']:
            problems.append('Keine Schritte: %s' % r['id'])
        if not r['image']:
            problems.append('Kein Bild: %s' % r['id'])
        if r['servings'] is None or r['servings'] < 1:
            problems.append('Portionen ungueltig: %s' % r['id'])
        for i in r['ingredients']:
            if not i['item']:
                problems.append('Leere Zutat: %s' % r['id'])
            if i['amount'] is not None and i['amount'] <= 0:
                problems.append('Menge <= 0: %s (%s)' % (r['id'], i['item']))
        for s in r['steps']:
            if not s['text'].strip():
                problems.append('Leerer Schritt: %s' % r['id'])
        if not r.get('tags'):
            problems.append('Keine Sonderkategorie: %s' % r['id'])
        for tag in r.get('tags', []):
            if tag not in ALLOWED_TAGS:
                problems.append('Unbekannte Sonderkategorie %s: %s' % (tag, r['id']))
    files = {}
    for rid, img in plan.items():
        files.setdefault(img['file'], []).append(rid)
    for f, owners in files.items():
        xrefs = {plan[o].get('xref') for o in owners if plan[o]['type'] == 'pdf'}
        slugs = {plan[o].get('slug') for o in owners if plan[o]['type'] == 'ai'}
        if len(xrefs) > 1 or len(slugs) > 1:
            problems.append('Bilddatei mit mehreren Quellen: %s' % f)

    out = {
        'version': 1,
        'generated': '2026-12-05',
        'source': 'Meine_Rezeptsammlung_2026.pdf',
        'counts': dict(
            [('total', len(recipes))]
            + [(name, sum(1 for r in recipes if r['collection'] == name))
               for name in sorted({r['collection'] for r in recipes})]
        ),
        'recipes': recipes,
    }
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(plan, open(PLAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print('Rezepte:', len(recipes), out['counts'])
    print('Bilddateien:', len(files), '| PDF:', sum(1 for i in plan.values() if i['type'] == 'pdf'),
          '| KI:', sum(1 for i in plan.values() if i['type'] == 'ai'))
    if missing_photos:
        print('Vorgemerkte Rezepte ohne KI-Foto: %d' % len(missing_photos))
        for rid, title in missing_photos:
            print('  -', rid, '|', title)
    print('Rezepte mit Datenhinweis:', sum(1 for r in recipes if r['dataNotes']))
    tag_counts = {}
    for r in recipes:
        for tag in r['tags']:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    print('Sonderkategorien:', ', '.join('%s %d' % (t, tag_counts[t])
                                         for t in sorted(tag_counts, key=lambda k: -tag_counts[k])))
    print('Einheiten:', sorted({i['unit'] for r in recipes for i in r['ingredients']}))
    print('Probleme:', len(problems))
    for p in problems:
        print('  -', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(build())
