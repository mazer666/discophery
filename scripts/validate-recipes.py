#!/usr/bin/env python3
"""Validiert public/data/recipes.json und die zugehoerigen Bilddateien.

Wird als Gate in scripts/local-ci.sh ausgefuehrt und braucht keine Abhaengigkeiten.

Prueft unter anderem:
  - Pflichtfelder und Wertebereiche jedes Rezepts
  - eindeutige IDs
  - keine Fragmente oder abgeschnittenen Saetze aus der PDF-Extraktion
  - jede referenzierte Bilddatei existiert, ist ein echtes WebP und wird auch benutzt
  - alle Fotos sind KI-generiert (keine Fotos aus der PDF)
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'public', 'data', 'recipes.json')
IMAGES = os.path.join(ROOT, 'public', 'recipes')

COLLECTIONS = {
    'einzelrezepte', 'europa', 'asien', 'afrika', 'naher-osten',
    'lateinamerika', 'nordamerika', 'australien', 'klassiker', 'us-klassiker',
}
# Alle Fotos der App sind KI-generiert; PDF-Fotos sind bewusst ausgeschlossen.
IMAGE_SOURCES = {'ai'}
ORIGINS = {'pdf', 'eigen'}
# Erlaubte Sonderkategorien (müssen mit scripts/recipes/tags.py übereinstimmen).
TAGS = {
    'vegetarisch', 'vegan', 'suppe', 'curry', 'ein-topf', 'beilage', 'zubehör',
    'dessert', 'frühstück', 'snack', 'sauce', 'dip', 'backen', 'blechgericht', 'grill',
    'airfryer', 'slow-cooker', 'mikrowelle', 'pfanne', 'low-carb', 'protein',
    'gemüse', 'huhn', 'vorrat', 'fermentiert', 'schnell', 'sandwich', 'glas',
    'smoothie', 'rock-cook', 'chinesisch',
}
MIN_IMAGE_BYTES = 2000
MARKER_ITEMS = {'en', 'aten', 'taten', 'fur', 'f', 'zutaten', ']]', 'zubereitung', 'g', 'ml'}
URL_RE = re.compile(r'(https?://|www\.|\.html?$|\.de/|\.com/|goo\.gl|youtu)')
NUMBER_RE = re.compile(r'^[\d.,/ ]+$')


def fail(problems, message):
    problems.append(message)


def is_webp(path):
    """Prueft die Dateisignatur, damit abgeschnittene Downloads auffallen."""
    try:
        with open(path, 'rb') as fh:
            head = fh.read(12)
    except OSError:
        return False
    return head[:4] == b'RIFF' and head[8:12] == b'WEBP'


def main():
    if not os.path.exists(DATA):
        print('FEHLER: ' + DATA + ' fehlt')
        return 1

    with open(DATA, encoding='utf-8') as fh:
        data = json.load(fh)

    recipes = data.get('recipes')
    if not isinstance(recipes, list) or not recipes:
        print('FEHLER: keine Rezepte in der Datei')
        return 1

    problems = []
    ids = set()
    used_images = set()

    for r in recipes:
        rid = r.get('id') or '?'
        if not r.get('id'):
            fail(problems, rid + ': ID fehlt')
        elif rid in ids:
            fail(problems, rid + ': ID doppelt')
        else:
            ids.add(rid)

        if not (r.get('title') or '').strip():
            fail(problems, rid + ': Titel fehlt')
        if r.get('collection') not in COLLECTIONS:
            fail(problems, rid + ': unbekannte Sammlung ' + str(r.get('collection')))
        if r.get('imageSource') not in IMAGE_SOURCES:
            fail(problems, rid + ': unbekannte Bildquelle ' + str(r.get('imageSource')))
        origin = r.get('origin')
        if origin not in ORIGINS:
            fail(problems, rid + ': unbekannte Herkunft ' + str(origin))
        elif origin == 'eigen' and r.get('sourcePages'):
            fail(problems, rid + ': eigenes Rezept mit PDF-Seiten')
        elif origin == 'pdf' and not r.get('sourcePages'):
            fail(problems, rid + ': PDF-Rezept ohne Seitenangabe')

        tags = r.get('tags')
        if not isinstance(tags, list) or not tags:
            fail(problems, rid + ': keine Sonderkategorie')
            tags = []
        for tag in tags:
            if tag not in TAGS:
                fail(problems, rid + ': unbekannte Sonderkategorie ' + repr(tag))

        servings = r.get('servings')
        if not isinstance(servings, int) or not 1 <= servings <= 24:
            fail(problems, rid + ': Portionenzahl ungueltig: ' + str(servings))
        if r.get('servingsEstimated') and not (r.get('servingsNote') or '').strip():
            fail(problems, rid + ': geschaetzte Portionen ohne Hinweis')

        image = r.get('image')
        if not image:
            fail(problems, rid + ': Bild fehlt')
        else:
            used_images.add(image)
            path = os.path.join(IMAGES, image)
            if not os.path.exists(path):
                fail(problems, rid + ': Bilddatei fehlt: ' + image)
            elif not is_webp(path):
                fail(problems, rid + ': Bilddatei ist kein WebP: ' + image)
            elif os.path.getsize(path) < MIN_IMAGE_BYTES:
                fail(problems, rid + ': Bilddatei zu klein: ' + image)

        ingredients = r.get('ingredients')
        if not isinstance(ingredients, list) or not ingredients:
            fail(problems, rid + ': keine Zutaten')
            ingredients = []

        for index, ing in enumerate(ingredients):
            item = (ing.get('item') or '').strip()
            where = rid + '[' + str(index) + ']'
            if not item:
                fail(problems, where + ': leere Zutat')
                continue
            if item.lower() in MARKER_ITEMS:
                fail(problems, where + ': Fragment ' + repr(item))
            if NUMBER_RE.match(item):
                fail(problems, where + ': reine Zahl ' + repr(item))
            if item.count('(') != item.count(')'):
                fail(problems, where + ': ungleiche Klammern ' + repr(item))
            amount = ing.get('amount')
            if amount is not None and (not isinstance(amount, (int, float)) or amount <= 0):
                fail(problems, where + ': Menge ungueltig: ' + str(amount))
            if ing.get('estimated') and not (ing.get('note') or '').strip():
                fail(problems, where + ': Schaetzung ohne Notiz')

        sides = r.get('sides')
        if sides is not None:
            if not isinstance(sides, list):
                fail(problems, rid + ': Beilagen kein Array')
            else:
                for side in sides:
                    if not isinstance(side, dict) or not (side.get('label') or '').strip():
                        fail(problems, rid + ': Beilage ohne Label')
                        continue
                    items = side.get('items')
                    if not isinstance(items, list) or not items:
                        fail(problems, rid + ': Beilage ohne Eintraege')
                        continue
                    for item in items:
                        if not isinstance(item, str) or not item.strip():
                            fail(problems, rid + ': leere Beilage')
                        elif len(item.split()) > 10:
                            fail(problems, rid + ': Beilage zu lang: ' + item)

        steps = r.get('steps')
        if not isinstance(steps, list) or not steps:
            fail(problems, rid + ': keine Schritte')
            steps = []

        for index, step in enumerate(steps):
            text = (step.get('text') or '').strip()
            where = rid + '[' + str(index) + ']'
            if len(text) < 10:
                fail(problems, where + ': Schritt zu kurz ' + repr(text))
            if URL_RE.search(text):
                fail(problems, where + ': URL im Schritt')
            if not text.endswith(('.', '!', '?', ':', ')')):
                fail(problems, where + ': Schritt ohne Satzende')

    # Bilddateien, die kein Rezept mehr benutzt
    if os.path.isdir(IMAGES):
        for name in sorted(os.listdir(IMAGES)):
            if name.startswith('.'):
                continue
            if name not in used_images:
                fail(problems, 'verwaiste Bilddatei: ' + name)

    tag_counts = {}
    for r in recipes:
        for tag in r.get('tags') or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    total_ingredients = sum(len(r.get('ingredients') or []) for r in recipes)
    total_steps = sum(len(r.get('steps') or []) for r in recipes)
    print('Rezepte: %d | Zutaten: %d | Schritte: %d | Bilder: %d | Sonderkategorien: %d'
          % (len(recipes), total_ingredients, total_steps, len(used_images), len(tag_counts)))

    if problems:
        print('FEHLER: %d Probleme' % len(problems))
        for problem in problems[:50]:
            print('  - ' + problem)
        if len(problems) > 50:
            print('  ... und %d weitere' % (len(problems) - 50))
        return 1

    print('Rezeptdaten sind gueltig.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
