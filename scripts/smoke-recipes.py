#!/usr/bin/env python3
"""Optionaler Browser-Smoke-Test fuer den Rezepte-Bereich.

Kein CI-Gate: der Test braucht Playwright und einen laufenden Server.

Voraussetzungen:
    pip install playwright && playwright install chromium
    npm run build && npm run preview

Aufruf:
    python3 scripts/smoke-recipes.py

Umgebungsvariablen:
    SMOKE_BASE    Basis-URL (Standard: http://localhost:4173/discophery/)
    SMOKE_SHOTS   Ordner fuer Screenshots (optional)
    SMOKE_RESULT  Datei fuer das Ergebnis-JSON (optional)
"""
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get('SMOKE_BASE') or 'http://localhost:4173/discophery/'
SHOTS = os.environ.get('SMOKE_SHOTS') or ''
RESULT = os.environ.get('SMOKE_RESULT') or ''

with open(os.path.join(ROOT, 'public', 'data', 'recipes.json'), encoding='utf-8') as fh:
    DATA = json.load(fh)
TOTAL = len(DATA['recipes'])
US = sum(1 for r in DATA['recipes'] if r['collection'] == 'us-klassiker')

# Unterregionen und ihre Mindestzahl an Rezepten.
TARGET_CATEGORIES = {
    'Benelux': 10,
    'Griechenland': 10,
    # Vier spanische Gerichte sind in die neue Kategorie 'Tapas' gewandert.
    'Spanien': 9,
    'Tapas': 10,
    'Fingerfood': 20,
    'Burger': 25,
    'Großbritannien & Irland': 10,
    'Polen & Osteuropa': 10,
    'Türkei & östliches Mittelmeer': 10,
    'Ungarn': 10,
    'Österreich & Deutschland': 10,
    'Skandinavien': 10,
    'China & Hongkong': 10,
    'Dim Sum': 4,
    'Donburi & Bowls': 3,
    'Thailand': 5,
    'Indien & Südasien': 10,
    'Korea': 10,
    'Philippinen': 10,
    'Südostasien': 10,
    'Mittel- & Südamerika': 15,
    'Westafrika': 6,
    'Ostafrika': 6,
    'Australien & Neuseeland': 15,
    'USA – Westen & Hawaii': 15,
}
CATEGORY_COUNTS = {}
for _r in DATA['recipes']:
    if _r.get('category'):
        CATEGORY_COUNTS[_r['category']] = CATEGORY_COUNTS.get(_r['category'], 0) + 1

results = []
console_errors = []
page_errors = []


def check(name, ok, info=''):
    results.append({'name': name, 'ok': bool(ok), 'info': info})
    print(('OK   ' if ok else 'FAIL ') + name + ((' — ' + str(info)) if info else ''))


def shot(page, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        page.screenshot(path=os.path.join(SHOTS, name), full_page=False)


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1280, 'height': 900}, accept_downloads=True)
    page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append(str(e)))

    page.goto(BASE + '#rezepte')
    page.wait_for_selector('.recipe-card', timeout=20000)

    # 1) Rezept des Tages
    daily_title = page.inner_text('.recipe-daily__title').strip()
    check('Tagesrezept vorhanden', bool(daily_title), daily_title)
    daily_img_ok = page.eval_on_selector('.recipe-daily__img', 'i => i.complete && i.naturalWidth > 0')
    check('Tagesrezept-Foto geladen', daily_img_ok)

    # 2) Karten
    cards = page.locator('.recipe-card').count()
    check('%d Karten' % TOTAL, cards == TOTAL, cards)

    # 3) Stichprobe Bilder
    srcs = page.eval_on_selector_all('.recipe-card__img', 'els => els.slice(0, 12).map(e => e.src)')
    bad = [(src, page.request.get(src).status) for src in srcs if page.request.get(src).status != 200]
    check('Kartenfotos erreichbar (Stichprobe 12)', not bad, bad)

    shot(page, '01-rezepte.png')

    # 4) Suche
    page.fill('#recipe-search', 'schnitzel')
    page.wait_for_timeout(200)
    filtered = page.locator('.recipe-card').count()
    check('Suche filtert', 0 < filtered < TOTAL, page.inner_text('#recipe-count'))

    # 5) Sammlung
    page.fill('#recipe-search', '')
    page.click('.recipe-chip[data-collection="us-klassiker"]')
    page.wait_for_timeout(200)
    us = page.locator('.recipe-card').count()
    check('Sammlung US-Klassiker = %d' % US, us == US, us)

    page.click('.recipe-chip[data-collection="all"]')
    page.wait_for_timeout(200)
    check('Filter zurueckgesetzt', page.locator('.recipe-card').count() == TOTAL)

    # 5b) Sonderkategorien (Tags)
    VEG = sum(1 for r in DATA['recipes'] if 'vegetarisch' in (r.get('tags') or []))
    tag_chips = page.locator('#recipe-tag-chips .recipe-chip--tag')
    check('Sonderkategorien werden angezeigt', tag_chips.count() >= 5, tag_chips.count())
    page.click('#recipe-tag-chips .recipe-chip[data-tag="vegetarisch"]')
    page.wait_for_timeout(250)
    veg_cards = page.locator('.recipe-card').count()
    check('Sonderkategorie vegetarisch filtert', veg_cards == VEG,
          '%d von %d' % (veg_cards, VEG))
    page.click('#recipe-tag-chips .recipe-chip[data-tag="vegetarisch"]')
    page.wait_for_timeout(250)
    check('Sonderkategorie abwaehlbar', page.locator('.recipe-card').count() == TOTAL,
          page.locator('.recipe-card').count())
    ROCK = sum(1 for r in DATA['recipes'] if 'rock-cook' in (r.get('tags') or []))
    page.click('#recipe-tag-chips .recipe-chip[data-tag="rock-cook"]')
    page.wait_for_timeout(250)
    rock_cards = page.locator('.recipe-card').count()
    check('Kategorie Rock & Cook filtert', rock_cards == ROCK and ROCK > 0,
          '%d von %d' % (rock_cards, ROCK))
    page.click('#recipe-tag-chips .recipe-chip[data-tag="rock-cook"]')
    page.wait_for_timeout(250)
    check('Kategorie Rock & Cook abwaehlbar',
          page.locator('.recipe-card').count() == TOTAL)
    CN = sum(1 for r in DATA['recipes'] if 'chinesisch' in (r.get('tags') or []))
    page.click('#recipe-tag-chips .recipe-chip[data-tag="chinesisch"]')
    page.wait_for_timeout(250)
    cn_cards = page.locator('.recipe-card').count()
    check('Kategorie Chinesisch filtert', cn_cards == CN and CN > 0,
          '%d von %d' % (cn_cards, CN))
    cn_titles = page.locator('.recipe-card__title').all_inner_texts()
    DIACRITICS = 'āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü'
    check('Chinesische Rezepte tragen den Originalnamen',
          all(any(ch in t.lower() for ch in DIACRITICS) for t in cn_titles),
          cn_titles[:3])
    page.click('#recipe-tag-chips .recipe-chip[data-tag="chinesisch"]')
    page.wait_for_timeout(250)
    check('Kategorie Chinesisch abwaehlbar',
          page.locator('.recipe-card').count() == TOTAL)
    mode_text = page.inner_text('#recipe-tag-mode')
    check('Umschalter fuer Tag-Logik vorhanden', mode_text.strip() != '', mode_text)
    page.click('#recipe-tag-mode')
    page.wait_for_timeout(200)
    check('Umschalter wechselt die Logik',
          page.inner_text('#recipe-tag-mode').strip() != mode_text.strip(),
          page.inner_text('#recipe-tag-mode'))
    page.click('#recipe-tag-mode')
    page.wait_for_timeout(200)

    # 6) Detail oeffnen
    first_title = page.locator('.recipe-card__title').first.inner_text()
    page.locator('.recipe-card').first.click()
    page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
    detail_title = page.inner_text('#recipe-detail-title')
    check('Detail zeigt Rezept', detail_title.strip() == first_title.strip(), detail_title)

    ing_count = page.locator('.recipe-ingredient').count()
    step_count = page.locator('.recipe-step').count()
    check('Zutaten und Schritte vorhanden', ing_count > 0 and step_count > 0,
          '%d Zutaten, %d Schritte' % (ing_count, step_count))

    detail_img_ok = page.eval_on_selector('.recipe-detail__img', 'i => i.complete && i.naturalWidth > 0')
    check('Detail-Foto geladen', detail_img_ok)

    # Abhakbare Zutaten
    ing_boxes = page.locator('.recipe-ingredient__checkbox').count()
    check('Jede Zutat ist abhakbar', ing_boxes == ing_count, '%d von %d' % (ing_boxes, ing_count))
    ing_progress_before = page.inner_text('.recipe-ingredients__progress')
    page.locator('.recipe-ingredient__checkbox').first.check()
    page.wait_for_timeout(150)
    ing_progress_after = page.inner_text('.recipe-ingredients__progress')
    check('Zutat abhaken zaehlt hoch',
          ing_progress_before != ing_progress_after,
          '%s -> %s' % (ing_progress_before, ing_progress_after))

    ai_badge = page.locator('.recipe-badge--ai').count()
    check('Foto als KI-generiert gekennzeichnet', ai_badge == 1, ai_badge)

    tag_badges = page.locator('.recipe-badge--tag').count()
    check('Sonderkategorien im Detail sichtbar', tag_badges >= 1, tag_badges)

    # 7) Portionen
    before = page.locator('.recipe-ingredient__amount').first.inner_text()
    page.click('.recipe-servings__btn >> text=+')
    page.wait_for_timeout(150)
    after = page.locator('.recipe-ingredient__amount').first.inner_text()
    check('Portionen skalieren', after != before or before == '',
          '%s -> %s (%s)' % (before, after, page.inner_text('.recipe-servings__value')))

    # 7b) Mengen in der Anleitung
    amounts = page.locator('.recipe-step__amount')
    check('Menge in der Anleitung in Klammern', amounts.count() > 0, amounts.count())
    amount_before = amounts.first.inner_text()
    page.click('.recipe-servings__btn >> text=+')
    page.wait_for_timeout(300)
    amount_after = page.locator('.recipe-step__amount').first.inner_text()
    check('Menge in der Anleitung folgt der Portionszahl', amount_before != amount_after,
          '%s -> %s' % (amount_before, amount_after))

    # 8) Schritt abhaken
    page.locator('.recipe-step__checkbox').first.check()
    page.wait_for_timeout(150)
    progress = page.inner_text('.recipe-steps__progress')
    check('Schritt abgehakt', progress.startswith('1 von'), progress)

    recipe_id = page.eval_on_selector('.recipe-card', 'e => e.dataset.recipeId')
    shot(page, '02-detail.png')

    # 9) Persistenz nach Reload
    page.reload()
    page.wait_for_selector('.recipe-card', timeout=20000)
    page.goto(BASE + '#rezept/' + recipe_id)
    page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
    page.wait_for_timeout(300)
    persisted = page.locator('.recipe-step--done').count()
    check('Abgehakte Schritte ueberleben Reload', persisted >= 1, persisted)

    ing_persisted = page.locator('.recipe-ingredient--done').count()
    check('Abgehakte Zutaten ueberleben Reload', ing_persisted >= 1, ing_persisted)

    # 9b) Beilagen-Schalter: nur im Rezeptdetail, nicht in der Filterleiste
    check('Kein Beilagen-Schalter in der Filterleiste',
          page.locator('.recipes-toolbar #recipe-sides-toggle').count() == 0)
    page.keyboard.press('Escape')
    page.wait_for_timeout(250)
    page.fill('#recipe-search', 'Fish & Chips')
    page.wait_for_timeout(500)
    page.locator('.recipe-card').first.click()
    page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
    page.wait_for_timeout(300)
    sides_before = page.locator('.recipe-sides__item').count()
    check('Beilagen stehen im Rezeptdetail', sides_before > 0, sides_before)
    check('Beilagen-Schalter sitzt im Rezept',
          page.locator('#recipe-detail-body #recipe-sides-toggle').count() == 1)
    page.click('#recipe-detail-body #recipe-sides-toggle')
    page.wait_for_timeout(250)
    check('Beilagen-Schalter blendet die Beilagen aus',
          page.locator('.recipe-sides__item').count() == 0,
          page.locator('.recipe-sides__item').count())
    check('Beilagen-Schalter bleibt erreichbar',
          page.locator('#recipe-detail-body #recipe-sides-toggle').count() == 1)
    page.click('#recipe-detail-body #recipe-sides-toggle')
    page.wait_for_timeout(250)
    check('Beilagen-Schalter blendet sie wieder ein',
          page.locator('.recipe-sides__item').count() == sides_before,
          page.locator('.recipe-sides__item').count())
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    page.fill('#recipe-search', '')
    page.wait_for_timeout(300)

    # 9c) Beilagen sind anklickbar und fuehren zum Beilagen-Rezept
    page.goto(BASE + '#rezepte')
    page.wait_for_selector('.recipe-card', timeout=20000)
    page.fill('#recipe-search', 'Fish & Chips')
    page.wait_for_timeout(500)
    page.locator('.recipe-card').first.click()
    page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
    page.wait_for_timeout(300)
    parent_title = page.inner_text('#recipe-detail-title').strip()
    link = page.locator('.recipe-sides__link').first
    check('Beilagen sind anklickbar', link.count() == 1, link.count())
    if link.count() == 1:
        side_title = link.inner_text().strip()
        link.click()
        page.wait_for_timeout(400)
        detail_title = page.inner_text('#recipe-detail-title').strip()
        check('Klick auf Beilage oeffnet das Beilagen-Rezept',
              detail_title == side_title, '%s != %s' % (detail_title, side_title))
        back = page.locator('#btn-recipe-back')
        check('Zurueck-Knopf ist sichtbar', back.count() == 1 and back.is_visible())
        if back.count() == 1 and back.is_visible():
            back.click()
            page.wait_for_timeout(400)
            back_title = page.inner_text('#recipe-detail-title').strip()
            check('Zurueck-Knopf fuehrt zum vorherigen Rezept',
                  back_title == parent_title, '%s != %s' % (back_title, parent_title))
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    page.fill('#recipe-search', '')
    page.wait_for_timeout(300)

    # 9d) Zubehoer-Rezepte zeigen, wo sie verwendet werden
    accessory = next((r for r in DATA['recipes']
                      if 'zubeh' in ' '.join(r.get('tags') or [])), None)
    check('Zubehoer-Rezepte vorhanden', accessory is not None)
    if accessory:
        page.goto(BASE + '#rezept/' + accessory['id'])
        page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
        page.wait_for_timeout(300)
        check('Zubehoer-Rezept zeigt "Wird verwendet in"',
              page.locator('.recipe-usedin__link').count() >= 1,
              page.locator('.recipe-usedin__link').count())
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)

    # 9e) Kategorie-Auswahl: eigene Kategorien wie Burger sind waehlbar
    page.goto(BASE + '#rezepte')
    page.wait_for_selector('.recipe-card', timeout=20000)
    page.select_option('#recipe-category', 'Burger')
    page.wait_for_timeout(500)
    burger_cards = page.locator('.recipe-card').count()
    check('Kategorie Burger liefert Rezepte', burger_cards >= 20, burger_cards)
    check('Burger-Rezepte sind in der Liste',
          page.locator('.recipe-card__title:has-text("Burger")').count() >= 20,
          page.locator('.recipe-card__title:has-text("Burger")').count())
    page.select_option('#recipe-category', 'all')
    page.wait_for_timeout(400)

    # 10) Neu wuerfeln
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    page.goto(BASE + '#rezepte')
    page.wait_for_selector('.recipe-daily__title')
    t1 = page.inner_text('.recipe-daily__title').strip()
    page.click('text=Neu würfeln')
    page.wait_for_timeout(300)
    t2 = page.inner_text('.recipe-daily__title').strip()
    check('Neu wuerfeln aendert das Tagesrezept', t1 != t2, '%s -> %s' % (t1, t2))

    # 10b) Das Tagesrezept muss eine Mahlzeit sein, keine Torte
    daily_title = page.inner_text('.recipe-daily__title').strip()
    daily_recipe = next((r for r in DATA['recipes'] if r['title'] == daily_title), None)
    check('Tagesrezept ist eine Mahlzeit statt Dessert',
          daily_recipe is not None and 'dessert' not in (daily_recipe.get('tags') or []),
          daily_title)
    check('Tagesrezept ist kein Zubehoer (Beilage, Sauce, Salat)',
          daily_recipe is not None
          and not any('zubeh' in t for t in (daily_recipe.get('tags') or [])),
          daily_title)

    # 11) Fehler
    check('Keine Seitenfehler', not page_errors, page_errors[:3])
    recipe_errors = [e for e in console_errors
                     if 'recipe' in e.lower() or 'rezept' in e.lower()]
    check('Keine Konsolenfehler im Rezepte-Bereich', not recipe_errors, recipe_errors[:3])

    # 12) Eigene Rezepte: Herkunft und Quellenzeile
    own = [r for r in DATA['recipes'] if r.get('origin') == 'eigen']
    check('Eigene Rezepte vorhanden', len(own) >= 100, len(own))
    check('Eigene Rezepte ohne PDF-Seiten', all(not r['sourcePages'] for r in own))
    if own:
        page.goto(BASE + '#rezept/' + own[0]['id'])
        page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
        page.wait_for_timeout(200)
        source_text = page.inner_text('.recipe-source')
        check('Quellenzeile eigener Rezepte',
              'eigene Rezeptsammlung' in source_text, source_text)
        page.keyboard.press('Escape')

    # Rezepte ohne Quellenangabe
    without_source = [r for r in DATA['recipes'] if r.get('sourceLabel') is None]
    check('Rezepte ohne Quellenangabe vorhanden', len(without_source) >= 8, len(without_source))
    if without_source:
        page.goto(BASE + '#rezept/' + without_source[0]['id'])
        page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
        page.wait_for_timeout(200)
        has_source = page.locator('.recipe-source').count()
        check('Rezept ohne Quellenangabe zeigt keine Quelle', has_source == 0, has_source)
        page.keyboard.press('Escape')

    # 13) PDF und Teilen
    page.goto(BASE + '#rezept/peking-ente')
    page.wait_for_selector('#recipe-detail-backdrop.modal-backdrop--open')
    page.wait_for_timeout(300)
    pdf_button = page.locator('.recipe-actions button:has-text("Als PDF speichern")')
    share_button = page.locator('.recipe-actions button:has-text("Teilen")')
    check('Aktionen fuer PDF und Teilen vorhanden',
          pdf_button.count() == 1 and share_button.count() == 1)

    share_button.click()
    page.wait_for_timeout(200)
    menu_items = page.locator('.recipe-share__item').all_inner_texts()
    check('Teilen-Menue zeigt Wege',
          'WhatsApp' in menu_items and 'E-Mail' in menu_items
          and 'Text kopieren' in menu_items and 'PDF teilen' in menu_items,
          menu_items)
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)

    with page.expect_download(timeout=120000) as download_info:
        page.locator('.recipe-actions button:has-text("Als PDF speichern")').click()
    download = download_info.value
    pdf_path = os.path.join(SHOTS or '/tmp', 'smoke-rezept.pdf')
    download.save_as(pdf_path)
    with open(pdf_path, 'rb') as fh:
        head = fh.read(5)
    size = os.path.getsize(pdf_path)
    check('PDF wird erzeugt', head == b'%PDF-' and size > 20000,
          '%s, %d Bytes' % (head.decode('latin-1'), size))

    browser.close()

# 14) Datenebene: oesterreichische Begriffe
GERMAN_LEFTOVERS = re.compile(
    r'\bHack\b|\bHackfleisch\b|\bHähnchen\b|\bSahne\b|\bBrötchen\b'
    r'|\bKartoffeln?\b|\bTomaten?\b|\bQuark\b|\bSpätzle\b|\bPflaumen?\b'
    r'|\bAubergine\b|\bAprikose\b|\bMöhren?\b|\bPoulet\b')


def recipe_texts(recipe):
    texts = [recipe.get('title'), recipe.get('description'), recipe.get('tip')]
    for ingredient in recipe.get('ingredients') or []:
        texts.extend([ingredient.get('item'), ingredient.get('note'),
                      ingredient.get('group')])
    for step in recipe.get('steps') or []:
        texts.extend([step.get('text'), step.get('group')])
    for side in recipe.get('sides') or []:
        texts.extend(side.get('items'))
        texts.append(side.get('label'))
    return [t for t in texts if t]


leftovers = []
for recipe in DATA['recipes']:
    for text in recipe_texts(recipe):
        if GERMAN_LEFTOVERS.search(text):
            leftovers.append('%s: %s' % (recipe['title'], text[:80]))
check('Keine deutschen Begriffe mehr im Datensatz', not leftovers, leftovers[:5])

all_text = ' '.join(t for recipe in DATA['recipes'] for t in recipe_texts(recipe))
for term in ['Faschiertes', 'Erdäpfel', 'Paradeiser', 'Obers', 'Semmel', 'Nockerl']:
    check('Oesterreichischer Begriff "%s" kommt vor' % term, term in all_text)

# 15) Datenebene: Ziel zehn Rezepte je Unterregion
for name, minimum in TARGET_CATEGORIES.items():
    count = CATEGORY_COUNTS.get(name, 0)
    check('Unterregion %s hat mindestens %d Rezepte' % (name, minimum), count >= minimum, count)

failed = [r for r in results if not r['ok']]
print()
print('Ergebnis: %d von %d Pruefungen bestanden' % (len(results) - len(failed), len(results)))
if RESULT:
    with open(RESULT, 'w', encoding='utf-8') as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
sys.exit(1 if failed else 0)
