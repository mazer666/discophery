#!/usr/bin/env python3
"""Erzeugt die WebP-Bilder fuer alle Rezepte aus den KI-generierten Fotos.

Quelle ist je Rezept gen/<id>.jpg, das Ziel public/recipes/<id>.webp.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORK = os.environ.get('RECIPES_WORK') or os.path.join(HERE, '.work')
GEN = os.environ.get('RECIPES_GEN') or os.path.join(HERE, 'gen')
PLAN = os.path.join(WORK, 'image-plan.json')
OUT = os.environ.get('RECIPES_OUT') or os.path.join(ROOT, 'public', 'recipes')
MAX_W = 900
QUALITY = 72


def main():
    if not os.path.exists(PLAN):
        print('FEHLER: ' + PLAN + ' fehlt (erst build_dataset.py ausfuehren)')
        return 1
    os.makedirs(OUT, exist_ok=True)
    with open(PLAN, encoding='utf-8') as fh:
        plan = json.load(fh)

    total = 0
    made = 0
    wanted = set()
    for rid, img in sorted(plan.items()):
        if img['type'] != 'ai':
            print('FEHLER: Nicht-KI-Quelle im Plan: ' + rid)
            return 1
        wanted.add(img['file'])
        src = os.path.join(GEN, img['slug'] + '.jpg')
        if not os.path.exists(src):
            print('FEHLER: Quelldatei fehlt: ' + src)
            return 1
        im = Image.open(src).convert('RGB')
        if im.width > MAX_W:
            h = round(im.height * MAX_W / im.width)
            im = im.resize((MAX_W, h), Image.LANCZOS)
        target = os.path.join(OUT, img['file'])
        im.save(target, 'WEBP', quality=QUALITY, method=6)
        total += os.path.getsize(target)
        made += 1

    stale = [f for f in os.listdir(OUT) if f.endswith('.webp') and f not in wanted]
    for name in stale:
        os.remove(os.path.join(OUT, name))

    print('Bilder: %d | gesamt: %.1f MB | entfernt: %d'
          % (made, total / 1024 / 1024, len(stale)))
    missing = [f for f in wanted if not os.path.exists(os.path.join(OUT, f))]
    if missing:
        print('FEHLER: fehlende Dateien: ' + ', '.join(sorted(missing)[:10]))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
