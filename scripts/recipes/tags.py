#!/usr/bin/env python3
"""Vergibt die Sonderkategorien (Tags) fuer alle Rezepte.

Neue Rezepte aus den Zonen G bringen ihre Tags mit. Fuer die aelteren Rezepte
werden sie aus Titel, Zutaten, Schritten und Zeitangabe abgeleitet.
"""
import re

# Erlaubtes Vokabular - Reihenfolge = Anzeigereihenfolge in der App.
TAG_ORDER = [
    'vegetarisch', 'vegan', 'suppe', 'curry', 'ein-topf', 'beilage', 'zubehör',
    'dessert', 'frühstück', 'snack', 'sauce', 'dip', 'backen', 'blechgericht', 'grill',
    'airfryer', 'slow-cooker', 'mikrowelle', 'pfanne', 'low-carb', 'protein',
    'gemüse', 'huhn', 'vorrat', 'fermentiert', 'schnell', 'sandwich', 'glas',
    'smoothie', 'rock-cook', 'chinesisch',
]

ALLOWED_TAGS = set(TAG_ORDER)

MEAT_PATTERNS = {
    # 'gehackt' enthaelt 'hack' - deshalb der Blick nach vorn.
    'hack': r'(?<!ge)hack',
    # 'Entenbraten' zaehlt, 'Zwiebel' nicht.
    'ente': r'\bente',
}

MEAT_TERMS = [
    'schwein', 'rind', 'hack', 'huhn', 'hähnchen', 'hahn',
    'kalb', 'lamm', 'ente', 'gans', 'truthahn', 'speck', 'schinken', 'salami',
    'wurst', 'würst', 'brät', 'bacon', 'fleisch', 'rippen', 'spareribs',
    'lachs', 'thunfisch', 'garnele', 'garnelen', 'shrimp', 'krebs', 'fisch',
    'scampi', 'zander', 'forelle', 'kabeljau', 'wolfsbarsch', 'seeteufel',
    'seelachs', 'tilapia', 'schellfisch', 'sardine', 'anchovis', 'hühner',
    'aal', 'calamarett', 'tintenfisch', 'wels', 'karpfen', 'butterfisch',
    'egelpfisch', 'scholle', 'pangasius',
]

DAIRY_TERMS = [
    'milch', 'sahne', 'rahm', 'butter', 'käse', 'joghurt', 'yogurt', 'quark',
    'creme', 'cremé', 'parmesan', 'mozzarella', 'feta', 'ricotta', 'mascarpone',
    'buttermilch', 'schlagobers', 'halloumi', 'gruyère', 'brie', 'camembert',
    'cheddar', 'gouda', 'ziger', 'tomme', 'pecorino', 'honig', 'gelatine',
    'brühe', 'bouillon', 'fond', 'stock',
]

EGG_PATTERN = re.compile(r'\b(ei|eier|eigelb|eiweiß|eiweiss)\b')

VEG_PATTERNS = {
    # 'Knoblauch' enthaelt 'lauch' - der Lauch muss eigenstaendig vorkommen.
    'lauch': r'(?<!b)lauch',
}

VEGETABLE_TERMS = [
    'tomate', 'zwiebel', 'karotte', 'paprika', 'gurke', 'zucchini', 'aubergine',
    'kartoffel', 'kohl', 'spinat', 'brokkoli', 'blumenkohl', 'sellerie',
    'petersilie', 'lauch', 'knoblauch', 'bohne', 'erbsen', 'kichererbsen',
    'linse', 'pilz', 'champignon', 'kürbis', 'mangold', 'okra', 'spargel',
    'weißkohl', 'rotkohl', 'wirsing', 'fenchel', 'kohlrabi', 'pastinake',
    'rübe', 'süßkartoffel', 'melone', 'salat',
]

# Kräuter zählen nicht als Gemüse.
HERB_TERMS = [
    'kräuter', 'basilikum', 'koriander', 'dill', 'minze', 'thymian', 'rosmarin',
    'oregano', 'majoran', 'kerbel', 'petersilie',
]

PROTEIN_TERMS = MEAT_TERMS + [
    'tofu', 'tempeh', 'bohne', 'kichererbsen', 'linse', 'quark', 'joghurt',
]

CARB_TERMS = [
    'reis', 'nudeln', 'pasta', 'spaghetti', 'kartoffel', 'brot', 'mehl',
    'grieß', 'polenta', 'couscous', 'bulgur', 'zucker', 'stärke', 'lasagne',
    'risotto', 'teig', 'semmel', 'panade', 'honig', 'sirup', 'süßung',
    'spätzle', 'spaetzle', 'klöße', 'kloesse', 'knödel', 'knoedel', 'püree',
    'nockerl',
]

TITLE_RULES = [
    ('suppe', ['suppe', 'soup', 'chowder', 'bisque', 'bouillon', 'shorba']),
    ('curry', ['curry']),
    ('ein-topf', ['eintopf', 'schmorbraten', 'gulasch', 'ragout',
                  'stew']),
    ('dessert', ['tiramisu', 'mousse', 'crème brûlée', 'creme brulee', 'pudding',
                 'kuchen', 'torte', 'brownie', 'cookie', 'crumble', 'dessert',
                 'panna cotta', 'tarte', 'tart', 'cheesecake', 'gâteau',
                 'soufflé', 'souffle', 'konfekt', 'eiscreme', 'schnitten',
                 'kipferl', 'roulade', 'gugelhupf', 'korte', 'bombe']),
    ('backen', ['kuchen', 'torte', 'brot', 'brötchen', 'brownie', 'cookie',
                'crumble', 'streusel', 'schnecke', 'muffin', 'scone', 'pie',
                'tarte', 'brioche', 'focaccia', 'fladenbrot', 'pizza',
                'schnitten', 'kipferl', 'roulade', 'gugelhupf', 'korte']),
    ('frühstück', ['pancake', 'porridge', 'overnight oats', 'toast', 'rührei',
                   'eierspeise', 'menemen', 'granola', 'müsli', 'breakfast',
                   'omelette', 'omelett', 'hash brown', 'brunch', 'waffel',
                   'waffle', 'muffin', 'scone', 'frühstück', 'egg benedict']),
    ('snack', ['snack', 'chips', 'popcorn', 'edamame', 'oliven', 'bruschetta',
               'nachos', 'riegel', 'cracker', 'biscuit', 'cookies',
               'frikadelle', 'gulaschchips']),
    ('sauce', ['sauce', 'soße', 'salsa', 'chutney', 'marinade', 'dressing',
               'pesto', 'mayonnaise', 'aioli', 'teriyaki', 'gremolata']),
    ('dip', ['dip', 'hummus', 'tzatziki', 'guacamole', 'baba ganoush',
             'hummous']),
    ('beilage', ['gratin', 'püree', 'puree', 'klöße', 'kloesse', 'spätzle',
                 'spaetzle', 'reis', 'nudeln', 'couscous', 'tabouleh', 'bulgur',
                 'polenta', 'rosti', 'roesti', 'kartoffelsalat', 'bratkartoffeln',
                 'pommes', 'frites', 'gemüsegratin']),
    ('vorrat', ['marmelade', 'konfitüre', 'chutney', 'einkochen', 'eingelegt',
                'gewürzgurken', 'vorrat']),
    ('grill', ['grill', 'gegrillt', 'barbecue', 'bbq', 'am rost']),
    ('blechgericht', ['blech', 'backblech', 'sheet pan', 'blechgerichte']),
    ('pfanne', ['pfanne']),
    ('huhn', ['huhn', 'hähnchen', 'chicken']),
    ('sandwich', ['sandwich', 'wrap', 'baguette']),
    ('glas', ['im glas', 'einmachglas', 'gläser', 'glas']),
    ('smoothie', ['smoothie', 'shake']),
    ('fermentiert', ['kimchi', 'sauerkraut', 'ferment', 'miso', 'kombucha']),
]

# Ausnahmen, bei denen ein Wort nicht fuer sich genommen wird.
TITLE_PATTERNS = {
    # 'Tortellini' ist keine Torte.
    'torte': r'torte(?!ll)',
    # 'Tarte' ist ein Dessert, 'Beef Tartar' dagegen ein Vorspeisengericht.
    'tart': r'\btart(?!e|ar)',
    'pie': r'\bpie\b',
    'rel': r'rels?\b',
    # 'Topfen' ist kein Topf, 'Tortellini' keine Torte.
    'topf': r'\btopf\b',
}

# Hauptgerichte: bei diesen Titeln ist die Beilage nur eine Beilage.
MAIN_MARKERS = [
    'braten', 'schnitzel', 'steak', 'gulasch', 'eintopf', 'curry', 'suppe',
    'huhn', 'hähnchen', 'rind', 'schwein', 'fisch', 'lachs', 'garnele', 'shrimp',
    'roulade', 'filet', 'hack', 'bällchen', 'pastrami', 'brat',
]

DEVICE_TAGS = [
    ('airfryer', ['airfryer', 'air fryer', 'heißluftfritteuse']),
    ('slow-cooker', ['slow cooker', 'slowcooker', 'schmorhocker']),
    ('mikrowelle', ['mikrowelle', 'microwave']),
    ('grill', ['holzkohlegrill', 'gasgrill', 'grill', 'rost']),
]


def _norm(text):
    return (text or '').lower()


def _has(text, terms):
    for term in terms:
        if term in text:
            return True
    return False


def _has_pattern(text, terms, patterns):
    """Wie _has, aber mit Sonderregeln fuer Woerter, die in anderen stecken."""
    for term in terms:
        pattern = patterns.get(term)
        if pattern:
            if re.search(pattern, text):
                return True
        elif term in text:
            return True
    return False


def _minutes_from_text(text):
    """Sucht Zeitangaben wie '20 Minuten' oder '1 Stunde 30'."""
    total = 0
    found = False
    for match in re.finditer(r'(\d+)\s*(?:[-–]|bis)?\s*(\d+)?\s*stunden?', text):
        total += int(match.group(1)) * 60
        if match.group(2):
            total += int(match.group(2))
        found = True
    for match in re.finditer(r'(\d+)\s*(?:[-–]|bis)?\s*(\d+)?\s*minuten?', text):
        total += int(match.group(1))
        found = True
    return total if found else None


def estimate_minutes(details, steps):
    """Geschaetzte Gesamtdauer in Minuten."""
    for detail in details or []:
        if str(detail.get('label', '')).lower() == 'zeit':
            value = _minutes_from_text(str(detail.get('value', '')))
            if value:
                return value
    text = ' '.join(_step_text(s) for s in (steps or []))
    mentioned = re.findall(r'(\d+)\s*(?:[-–]|bis)?\s*(\d+)?\s*minuten?', text)
    if mentioned:
        total = 0
        for first, second in mentioned:
            total += int(second) if second else int(first)
        return total + 10
    return 40


def _step_text(step):
    if isinstance(step, dict):
        return str(step.get('text', ''))
    return str(step)


def infer_tags(title, ingredients, steps, details, extra_tags=None):
    """Leitet die Sonderkategorien eines Rezepts ab."""
    title_text = _norm(title)
    item_text = ' | '.join(_norm(i.get('item', '')) for i in (ingredients or []))
    step_text = ' '.join(_step_text(s) for s in (steps or []))
    device_text = ' '.join(str(d.get('value', '')) for d in (details or [])).lower()

    tags = set()

    for tag, terms in TITLE_RULES:
        if not _has_pattern(title_text, terms, TITLE_PATTERNS):
            continue
        if tag == 'beilage' and _has(title_text, MAIN_MARKERS):
            continue
        tags.add(tag)

    for tag, terms in DEVICE_TAGS:
        if _has(device_text, terms):
            tags.add(tag)

    meat = _has_pattern(item_text, MEAT_TERMS, MEAT_PATTERNS)
    dairy = _has(item_text, DAIRY_TERMS) or bool(EGG_PATTERN.search(item_text))
    if not meat:
        tags.add('vegetarisch')
        if not dairy:
            tags.add('vegan')

    known = set(extra_tags or [])
    is_sweet = ('dessert' in tags or 'backen' in tags
               or 'dessert' in known or 'backen' in known)
    meat_like = _has_pattern(item_text, MEAT_TERMS, MEAT_PATTERNS)
    legume_like = _has(item_text, ['tofu', 'tempeh', 'kichererbsen', 'bohne', 'linse'])
    egg_like = bool(EGG_PATTERN.search(item_text))
    dairy_protein = _has(item_text, ['quark', 'joghurt'])
    if meat_like or legume_like or (egg_like and not is_sweet) or (dairy_protein and not is_sweet):
        tags.add('protein')

    vegetables = [t for t in VEGETABLE_TERMS
                  if (re.search(VEG_PATTERNS[t], item_text) if t in VEG_PATTERNS else t in item_text)]
    herbs = [t for t in HERB_TERMS if t in item_text]
    if len(vegetables) >= 3 and len(vegetables) > len(herbs):
        tags.add('gemüse')

    if not _has(item_text, CARB_TERMS):
        tags.add('low-carb')

    if estimate_minutes(details, steps) <= 30:
        tags.add('schnell')

    return tags


def tags_for(recipe, explicit=None):
    """Tags eines Rezepts: eigene Angaben plus Ableitung."""
    tags = set()
    for tag in (explicit if explicit is not None else (recipe.get('tags') or [])):
        if tag in ALLOWED_TAGS:
            tags.add(tag)
    tags |= infer_tags(
        recipe.get('title', ''),
        recipe.get('ingredients', []),
        recipe.get('steps', []),
        recipe.get('details', []),
        extra_tags=tags,
    )
    return [tag for tag in TAG_ORDER if tag in tags]
