#!/usr/bin/env python3
"""Leitet typische Beilagen und Saucen fuer Rezepte ab.

Fuer Rezepte ohne hinterlegte Beilagen (etwa aus aelteren Zonen) schlaegt das
Modul passende Beilagen vor: Salat, Beilage, Sauce oder Dip. Desserts,
Beilagen selbst, Snacks und Vor- und Nachspeisen bekommen nichts.
"""

FISH_WORDS = ['fisch', 'lachs', 'thunfisch', 'kabeljau', 'seeteufel', 'seezunge',
              'garnel', 'krabber', 'krabben', 'scampi', 'zander', 'forelle',
              'makrele', 'hecht', 'barsch', 'muschel', 'surimi', 'tintenfisch',
              'kalmar', 'wels']
DUCK_WORDS = ['ente', 'gans']
CHICKEN_WORDS = ['huhn', 'hühner', 'hähnchen', 'hahn', 'perlhuhn', 'geflügel']
BEEF_WORDS = ['rind', 'rinder', 'steak', 'entrecote']
MEAT_WORDS = ['hackfleisch', 'hackbrat', 'hacksteak', 'frikadelle', 'hamburger', 'burg']
PORK_WORDS = ['schwein', 'speck', 'schinken', 'salami', 'wurst', 'kotelett',
              'bratwurst', 'bacon', 'schweinebraten']
VEAL_WORDS = ['kalb', 'lamm', 'hammel']

# Titel, die fuer sich genommen keine Beilagen brauchen.
SKIP_TITLE_WORDS = ['salat', 'suppe', 'vinaigrette', 'marinade', 'dip', 'chutney',
                    'paste', 'sauce', 'brot', 'kuchen', 'torte', 'gebäck',
                    'croissant', 'plunder', 'strudel', 'pudding', 'creme', 'eis',
                    'pastetchen', 'tart', 'aufstrich', 'butter', 'likör', 'cocktail',
                    'saft', 'limonade', 'wasser', 'mochi', 'baklava', 'cobbler',
                    'sorbet', 'mousse', 'cookie', 'brownie', 'muffin', 'donut',
                    'waffel', 'pancake', 'tiramisu', 'cheesecake', 'streusel',
                    'crumble', 'smoothie', 'latte', 'milchshake', 'nugget',
                    'laibchen', 'palatschinken', 'spaetzle', 'nockerl', 'knoedel',
                    'konfitüre', 'marmelade', 'honig', 'konfekt', 'schokolade']

SOUP_TITLE_WORDS = ['suppe', 'soup', 'çorba', 'chorba', 'chowder', 'bisque', 'bouillon']

SKIP_TAGS = {'dessert', 'beilage', 'zubehör', 'snack', 'frühstück', 'backen',
              'fermentiert'}

CATEGORY_SIDES = {
    'Burger': ['Pommes frites', 'Gepickelte Gurken'],
    'Tapas': ['Sangria mit Zitronen', 'Oliven mit Kräutern'],
    'Fingerfood': ['Cremiger Dip aus Joghurt und Kräutern'],
}


def _text(recipe):
    items = ' | '.join((i.get('item') or '') for i in (recipe.get('ingredients') or []))
    return (items + ' ' + (recipe.get('title') or '')).lower()


def _has(text, words):
    return any(word in text for word in words)


def sides_for(recipe):
    """Liefert eine Liste von {'label': ..., 'items': [...]} fuer ein Rezept."""
    tags = set(recipe.get('tags') or [])
    if tags & SKIP_TAGS:
        return []

    title = (recipe.get('title') or '').lower()
    if _has(title, SKIP_TITLE_WORDS):
        return []

    text = _text(recipe)
    items = []

    if 'suppe' in tags or _has(title, SOUP_TITLE_WORDS):
        if not _has(text, ['nudel', 'reis', 'noodle']):
            items = ['Geröstetes Brot mit Kräutern']
    elif _has(text, FISH_WORDS):
        items = ['Klassischer Kartoffelsalat', 'Zitronen-Sauce mit Dill']
    elif _has(text, DUCK_WORDS):
        items = ['Röstgemüse aus dem Ofen', 'Klassischer Kartoffelsalat']
    elif _has(text, CHICKEN_WORDS):
        items = ['Kräuter-Kartoffeln aus dem Ofen', 'Grüner Salat mit Vinaigrette']
    elif _has(text, VEAL_WORDS):
        items = ['Ofengemüse', 'Grüner Salat mit Vinaigrette']
    elif _has(text, BEEF_WORDS):
        items = ['Krustige Bratkartoffeln', 'Blattsalat mit Kernöl']
    elif _has(text, MEAT_WORDS):
        items = ['Krustige Bratkartoffeln', 'Blattsalat mit Kernöl']
    elif _has(text, PORK_WORDS):
        items = ['Bratkartoffeln mit Rosmarin', 'Krautsalat']
    else:
        items = ['Geröstetes Gemüse aus dem Ofen', 'Frischer Salat mit Dressing']

    for entry in CATEGORY_SIDES.get(recipe.get('category') or '') or []:
        if entry not in items:
            items.append(entry)

    if 'chinesisch' in tags and 'reis' not in text:
        items.append('Jasminreis')
    if 'curry' in tags and 'reis' not in text:
        items.append('Basmati-Reis')
    if 'grill' in tags:
        items.append('Gegrilltes Gemüse mit Kräuteröl')

    unique = []
    for entry in items:
        if entry not in unique:
            unique.append(entry)
    unique = unique[:3]
    if not unique:
        return []
    return [{'label': 'Dazu passt', 'items': unique}]
