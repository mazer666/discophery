#!/usr/bin/env python3
"""Katalog der Beilagen, die auch als eigenes Rezept existieren.

Jede Beilage aus einem Rezept wird auf einen Katalogeintrag abgebildet.
So zeigen die Rezepte immer die gleichen Beilagen, und jede davon verweist auf
ein eigenes Rezept mit Zutaten, Zubereitung und Foto.
"""

CATALOGUE = [
    'Grüner Salat mit Vinaigrette',
    'Blattsalat mit Kernöl',
    'Rucola mit Zitronenöl',
    'Kopfsalat mit Essig-Öl-Dressing',
    'Frischer Salat mit Dressing',
    'Tomatensalat mit Olivenöl',
    'Klassischer Kartoffelsalat',
    'Krautsalat',
    'Cole Slaw',
    'Krustige Bratkartoffeln',
    'Bratkartoffeln mit Rosmarin',
    'Kräuter-Kartoffeln aus dem Ofen',
    'Gebratene Süßkartoffelstreifen',
    'Rote Bete aus dem Ofen',
    'Rotkohl aus dem Topf',
    'Geröstetes Gemüse aus dem Ofen',
    'Gegrilltes Gemüse mit Kräuteröl',
    'Gebratener Bok-Choy mit Sesam',
    'Jasminreis',
    'Basmati-Reis',
    'Geröstetes Brot mit Kräutern',
    'Knoblauchbrot',
    'Fladenbrot aus dem Ofen',
    'Pommes frites',
    'Gepickelte Gurken',
    'Tsatsiki',
    'Cremiger Dip aus Joghurt und Kräutern',
    'Dip aus gerösteter Paprika',
    'Zitronen-Sauce mit Dill',
    'Süß-saure Chilisauce',
    'Erdnusssauce',
    'Kräuterquark',
    'Vanillesauce aus dem Topf',
    'Mangochutney',
    'Salsa',
    'Guacamole',
    'Hummus',
    'Kräuteröl',
    'Sangria mit Zitronen',
    'Kräuterbutter',
]

# Reihenfolge zaehlt: der erste passende Eintrag gewinnt.
_RULES = [
    (('kartoffelsalat',), 'Klassischer Kartoffelsalat'),
    (('bratkartoffel',), 'Bratkartoffeln mit Rosmarin'),
    (('kartoffel', 'ofen'), 'Kräuter-Kartoffeln aus dem Ofen'),
    (('kartoffel', 'pfanne'), 'Krustige Bratkartoffeln'),
    (('kartoffel',), 'Krustige Bratkartoffeln'),
    (('süßkartoffel',), 'Gebratene Süßkartoffelstreifen'),
    (('jasminreis',), 'Jasminreis'),
    (('basmati',), 'Basmati-Reis'),
    (('reis',), 'Jasminreis'),
    (('blatt', 'salat'), 'Blattsalat mit Kernöl'),
    (('rucola',), 'Rucola mit Zitronenöl'),
    (('kopfsalat',), 'Kopfsalat mit Essig-Öl-Dressing'),
    (('tomatensalat',), 'Tomatensalat mit Olivenöl'),
    (('salat', 'vinaigrette'), 'Grüner Salat mit Vinaigrette'),
    (('salat', 'kernöl'), 'Blattsalat mit Kernöl'),
    (('salat', 'dressing'), 'Frischer Salat mit Dressing'),
    (('salat',), 'Grüner Salat mit Vinaigrette'),
    (('krautsalat',), 'Krautsalat'),
    (('kohl', 'salat'), 'Krautsalat'),
    (('slaw',), 'Cole Slaw'),
    (('rote bete',), 'Rote Bete aus dem Ofen'),
    (('rotkohl',), 'Rotkohl aus dem Topf'),
    (('bok choy', 'bok-choy'), 'Gebratener Bok-Choy mit Sesam'),
    (('gemüse', 'grill'), 'Gegrilltes Gemüse mit Kräuteröl'),
    (('gemüse', 'ofen'), 'Geröstetes Gemüse aus dem Ofen'),
    (('gemüse',), 'Geröstetes Gemüse aus dem Ofen'),
    (('knoblauchbrot',), 'Knoblauchbrot'),
    (('fladenbrot',), 'Fladenbrot aus dem Ofen'),
    (('brot',), 'Geröstetes Brot mit Kräutern'),
    (('frites', 'pommes'), 'Pommes frites'),
    (('gurke',), 'Gepickelte Gurken'),
    (('tsatziki',), 'Tsatsiki'),
    (('dip', 'paprika'), 'Dip aus gerösteter Paprika'),
    (('dip',), 'Cremiger Dip aus Joghurt und Kräutern'),
    (('zitrone', 'dill'), 'Zitronen-Sauce mit Dill'),
    (('zitronen-sauce', 'zitronensauce'), 'Zitronen-Sauce mit Dill'),
    (('chili',), 'Süß-saure Chilisauce'),
    (('erdnuss',), 'Erdnusssauce'),
    (('quark',), 'Kräuterquark'),
    (('vanillesauce',), 'Vanillesauce aus dem Topf'),
    (('chutney',), 'Mangochutney'),
    (('salsa',), 'Salsa'),
    (('guacamole',), 'Guacamole'),
    (('hummus',), 'Hummus'),
    (('kräuteröl',), 'Kräuteröl'),
    (('krauteröl',), 'Kräuteröl'),
    (('singria',), 'Sangria mit Zitronen'),
    (('krauterbutter',), 'Kräuterbutter'),
]

_LOOKUP = {title.lower(): title for title in CATALOGUE}


def normalize(text):
    """Liefert den Katalogeintrag zu einer Beilagen-Angabe oder None."""
    raw = (text or '').strip().lower()
    if not raw:
        return None
    if raw in _LOOKUP:
        return _LOOKUP[raw]
    for words, title in _RULES:
        if all(word in raw for word in words):
            return title
    return None


def normalize_sides(sides):
    """Vereinheitlicht die Beilagen eines Rezepts auf den Katalog."""
    if not sides:
        return []
    out = []
    seen = set()
    for side in sides:
        items = []
        for item in side.get('items') or []:
            title = normalize(item)
            if title is None:
                title = item.strip()
            if not title or title.lower() in seen:
                continue
            seen.add(title.lower())
            items.append(title)
        if items:
            out.append({'label': side.get('label') or 'Dazu passt', 'items': items})
    return out
