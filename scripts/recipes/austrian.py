#!/usr/bin/env python3
"""Oesterreichische Begriffe fuer die Rezepte.

Die App spricht Oesterreichisch: Hackfleisch heisst Faschiertes, Haehnchen heisst
Huhn, Sahne heisst Obers, Broetchen heisst Semmel, Kartoffel heisst Erdapfel,
Tomate heisst Paradeiser, Aubergine heisst Melanzani, Aprikose heisst Marille,
Moehre heisst Karotte, Quark heisst Topfen, Spaetzle heisst Nockerl und
Pflaume heisst Zwetschke.

Die Regeln greifen auf Rezepttitel, Zutaten, Schritte, Beschreibungen, Tipps
und Beilagen. Sie laufen im Build, damit alle Zonen und die PDF-Auswertung
einheitlich behandelt werden.

Wichtig:
  - "gehackt", "hacken" und "hackte" bleiben unveraendert; nur die Zutat
    "Hack" wird zu "Faschiertes".
  - "Süsskartoffel" bleibt, weil der Begriff auch in Oesterreich ueblich ist.
  - Komposita werden mitgefuehrt: Kartoffelsalat wird Erdapfelsalat,
    Bratkartoffeln werden Braterdaepfel, Burgerbroetchen wird Burgersemmel.
  - Die Gross-/Kleinschreibung bleibt erhalten: in "Rinderhack" wird nur der
    Teil "hack" ersetzt, das Ergebnis lautet "Rinderfaschiertes".
"""

import re

# Begriffe, die unveraendert bleiben. Sie werden vor den Regeln durch einen
# Platzhalter geschuetzt und danach wiederhergestellt.
PROTECTED = [
    'Süßkartoffel',
]


def _rx(pattern, ignore_case=True):
    flags = re.IGNORECASE if ignore_case else 0
    return re.compile(pattern, flags)


# Regeltabelle. Jede Regel ist (Muster, Ersetzung) und laeuft in dieser
# Reihenfolge. Komposita stehen vor ihren Stammformen.
#
# Die Ersetzungen stehen mit kleinem Anfangsbuchstaben in der Datei. Die
# Grossschreibung regelt austrianize(): steht das Wort am Satzanfang oder
# nach einem Leerzeichen, wird der erste Buchstabe gross, sonst bleibt er
# klein. So entsteht aus "Rinderhack" das richtige "Rinderfaschiertes".
RULES = [
    # --- Hack und Faschiertes ---------------------------------------------
    # Faelle mit Artikel oder Praeposition zuerst: "mit Hack" heisst
    # "mit Faschiertem", "das Hack" heisst "das Faschierte".
    (_rx(r'(?<=mit )Hackfleisch(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=mit )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=dem )Hackfleisch(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=dem )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=den )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=aus )Hackfleisch(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=aus )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=von )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=zu )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=in )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=bei )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=vor )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=nach )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'(?<=ohne )Hack(?![a-zöüß])'), 'Faschiertem'),
    (_rx(r'(?<=das )Hackfleisch(?![a-zäöüß])'), 'Faschierte'),
    (_rx(r'(?<=das )Hack(?![a-zäöüß])'), 'Faschierte'),
    (_rx(r'(?<=des )Hack(?![a-zäöüß])'), 'Faschierten'),
    (_rx(r'(?<=der )Hack(?![a-zäöüß])'), 'Faschiertem'),
    (_rx(r'Hackfleischsauce'), 'faschiertesaue'),
    (_rx(r'Rinderhackscheiben'), 'rinderfaschiertes-Scheiben'),
    (_rx(r'Lammhackklopse'), 'lammfaschiertes-Klopse'),
    (_rx(r'Hackchen'), 'faschiertes'),
    (_rx(r'Hackfleisch'), 'faschiertes'),
    (_rx(r'Hackfüllung'), 'faschiertesfüllung'),
    (_rx(r'Hackmasse'), 'faschiertesmasse'),
    (_rx(r'Hackbällchen'), 'faschiertsbällchen'),
    (_rx(r'Hacksteakscheiben'), 'faschiertessteakscheiben'),
    (_rx(r'Hacksauce'), 'faschiertesaue'),
    (_rx(r'Hackfrikadellen'), 'faschiertesfrikadellen'),
    (_rx(r'Hackbraten'), 'faschiertesbraten'),
    (_rx(r'Hacksteak'), 'faschiertessteak'),
    # "Hack" als Zutat, auch als Endung wie in "Rinderhack".
    # (?<!ge) laesst "gehackt" und "Gehacktes" unangetastet,
    # (?![a-zäöüß]) laesst "hacken" und "hackte" unangetastet.
    (_rx(r'(?<!ge)hack(?![a-zäöüß])'), 'faschiertes'),

    # --- Geflügel ----------------------------------------------------------
    (_rx(r'Hähnchenbrustfilet'), 'hühnerbrustfilet'),
    (_rx(r'Hähnchenbrust'), 'hühnerbrust'),
    (_rx(r'Hähnchenschenkel'), 'hühnerschenkel'),
    (_rx(r'Hähnchenkeulen'), 'hühnerkeulen'),
    (_rx(r'Hähnchenkeule'), 'hühnerkeule'),
    (_rx(r'Hähnchenflügel'), 'hühnerflügel'),
    (_rx(r'Hähnchenstreifen'), 'hühnerstreifen'),
    (_rx(r'Hähnchenstücke'), 'huhnstücke'),
    (_rx(r'Hähnchenstück'), 'huhnstück'),
    (_rx(r'Hähnchenwürfel'), 'hühnerwürfel'),
    (_rx(r'Hähnchenscheiben'), 'hühnerscheiben'),
    (_rx(r'Hähnchenfilet'), 'hühnerfilet'),
    (_rx(r'Hähnchenwings'), 'hühnerflügel'),
    (_rx(r'Hähnchenklein'), 'hühnerklein'),
    (_rx(r'Hähnchen'), 'huhn'),
    (_rx(r'\bPoulet\b'), 'huhn'),

    # --- Milchprodukte ------------------------------------------------------
    (_rx(r'Schlagsahne'), 'schlagobers'),
    (_rx(r'Vanillesahne'), 'vanilleobers'),
    (_rx(r'Kaffeesahne'), 'kaffeeobers'),
    (_rx(r'Sahne-Sauce'), 'obers-Sauce'),
    (_rx(r'Sahnesauce'), 'oberssauce'),
    (_rx(r'Sahnecreme'), 'oberscreme'),
    (_rx(r'Sahneiger'), 'obers-Ei'),
    (_rx(r'Sahnesteif'), 'obers steif'),
    (_rx(r'Sahne'), 'obers'),
    (_rx(r'Kräuterquark'), 'kräutertopfen'),
    (_rx(r'Knoblauchquark'), 'knoblauchtopfen'),
    (_rx(r'Quarkcreme'), 'topfencreme'),
    (_rx(r'Quarkfüllung'), 'topfenfüllung'),
    (_rx(r'Quark'), 'topfen'),

    # --- Brot ---------------------------------------------------------------
    (_rx(r'Burgerbrötchen'), 'burgersemmel'),
    (_rx(r'Brioche-Brötchen'), 'brioche-Semmel'),
    (_rx(r'Pizzabrötchen'), 'pizzasemmel'),
    (_rx(r'Brötchen'), 'semmel'),

    # --- Gemüse und Obst ----------------------------------------------------
    # Komposita zuerst, damit "Bratkartoffeln" nicht zu "Braterdäpfel" wird.
    (_rx(r'Bratkartoffeln'), 'braterdäpfel'),
    (_rx(r'Kartoffelsalat'), 'erdapfelsalat'),
    (_rx(r'Kartoffelpüree'), 'erdapfelpüree'),
    (_rx(r'Kartoffelgratin'), 'erdapfelgratin'),
    (_rx(r'Kartoffelklöße'), 'erdapfelklöße'),
    (_rx(r'Kartoffelpuffer'), 'erdapfpuffer'),
    (_rx(r'Kartoffelknödel'), 'erdapfelknödel'),
    (_rx(r'Kartoffelsuppe'), 'erdapfelsuppe'),
    (_rx(r'Kartoffelchips'), 'erdapfelchips'),
    (_rx(r'Kartoffelwedges'), 'erdapfelwedges'),
    (_rx(r'Kartoffelstücke'), 'erdapfelstücke'),
    (_rx(r'Kartoffelstück'), 'erdapfelstück'),
    (_rx(r'Kartoffeln'), 'erdäpfel'),
    (_rx(r'Kartoffel'), 'erdapfel'),

    (_rx(r'Tomatensauce'), 'paradeisersauce'),
    (_rx(r'Tomatenmark'), 'paradeisermark'),
    (_rx(r'Tomatenpaste'), 'paradeiserpaste'),
    (_rx(r'Tomatensalat'), 'paradeisersalat'),
    (_rx(r'Tomatensuppe'), 'paradeisersuppe'),
    (_rx(r'Tomatensaft'), 'paradeisersaft'),
    (_rx(r'Tomatenketchup'), 'paradeiserketchup'),
    (_rx(r'Tomatenpassata'), 'paradeiserpassata'),
    (_rx(r'Tomatenscheiben'), 'paradeiserscheiben'),
    (_rx(r'Tomatenwürfel'), 'paradeiserwürfel'),
    (_rx(r'Kirschtomaten'), 'kirschparadeiser'),
    (_rx(r'Cherrytomaten'), 'cherryparadeiser'),
    (_rx(r'Strauchtomaten'), 'strauchparadeiser'),
    (_rx(r'Tomaten'), 'paradeiser'),
    (_rx(r'Tomate'), 'paradeiser'),

    (_rx(r'Auberginenscheiben'), 'melzanischeiben'),
    (_rx(r'Auberginen'), 'melanzani'),
    (_rx(r'Aubergine'), 'melanzani'),

    (_rx(r'Dörraprikosen'), 'dörmarillen'),
    (_rx(r'Aprikosen'), 'marillen'),
    (_rx(r'Aprikose'), 'marille'),

    (_rx(r'Möhrensalat'), 'karottensalat'),
    (_rx(r'Möhren'), 'karotten'),
    (_rx(r'Möhre'), 'karotte'),

    (_rx(r'Pflaumensauce'), 'zwetschkensauce'),
    (_rx(r'Pflaumenkonfitüre'), 'zwetschkenkonfitüre'),
    (_rx(r'Pflaumenstücke'), 'zwetschkenstücke'),
    (_rx(r'Pflaumen'), 'zwetschken'),
    (_rx(r'Pflaume'), 'zwetschke'),

    (_rx(r'Spätzle'), 'nockerl'),

    # --- Wienerische Feinheiten --------------------------------------------
    (_rx(r'Rahmpflaume'), 'rahmzwetschke'),
    (_rx(r'Rinderbrust'), 'rindsbrust'),
    (_rx(r'Rinderfilet'), 'rindsfilet'),
    (_rx(r'Rindersteak'), 'rindssteak'),
    (_rx(r'Rinderroulade'), 'rindsroulade'),
    (_rx(r'Schweinebraten'), 'schweinsbraten'),
    (_rx(r'Schweinefilet'), 'schweinsfilet'),
]


# Mehrzahl im Dativ: "die Erdäpfel" heisst "den Erdäpfeln", bei den
# Paradeisern genauso. Die beiden Wörter bekommen die Endung -n nur, wenn
# ein Adjektiv im Dativ oder der Artikel "den" davorsteht.
_DATIVE_PLURAL = re.compile(r'\b(Erdäpfel|Paradeiser)\b')


def _fix_dative_plural(text):
    def repl(match):
        word = match.group(0)
        before = text[:match.start()].rstrip()
        tokens = before.split(' ') if before else []
        previous = tokens[-1].lower() if tokens else ''
        article = tokens[-2].lower() if len(tokens) > 1 else ''
        if previous == 'den':
            return word + 'n'
        # Ein Adjektiv mit -endung -en zeigt den Dativ, ausser der Artikel
        # "die" oder "der" steht davor, dann ist der Nominativ gemeint.
        if (previous.endswith('en') and len(previous) > 3
                and article not in ('die', 'der', 'das')):
            return word + 'n'
        return word

    return _DATIVE_PLURAL.sub(repl, text)


def _apply(pattern, replacement, text):
    """Ersetzt nach der Regel und haelt die Grossschreibung passend."""
    def repl(match):
        rep = replacement
        start = match.start()
        if start > 0 and text[start - 1].isalpha():
            # Kompositum: "Rinderhack" wird zu "Rinderfaschiertes".
            rep = rep[:1].lower() + rep[1:]
        else:
            # Eigenes Wort: "Hack" wird zu "Faschiertes".
            rep = rep[:1].upper() + rep[1:]
        return rep

    return pattern.sub(repl, text)


def austrianize(text):
    """Ersetzt deutsche Begriffe durch die oesterreichischen."""
    if not text:
        return text
    out = text
    # Geschuetzte Begriffe ausblenden, damit die Regeln sie nicht zerlegen.
    for index, term in enumerate(PROTECTED):
        out = re.sub(re.escape(term), '\x00%d\x00' % index, out, flags=re.IGNORECASE)
    for pattern, replacement in RULES:
        out = _apply(pattern, replacement, out)
    for index, term in enumerate(PROTECTED):
        out = out.replace('\x00%d\x00' % index, term)
    return _fix_dative_plural(out)


def austrianize_recipe(recipe):
    """Wendet die oesterreichischen Begriffe auf ein Rezept an."""
    if not isinstance(recipe, dict):
        return recipe
    if recipe.get('title'):
        recipe['title'] = austrianize(recipe['title'])
    if recipe.get('description'):
        recipe['description'] = austrianize(recipe['description'])
    if recipe.get('tip'):
        recipe['tip'] = austrianize(recipe['tip'])
    if recipe.get('details'):
        recipe['details'] = [austrianize(note) if isinstance(note, str) else note
                             for note in recipe['details']]
    if recipe.get('dataNotes'):
        recipe['dataNotes'] = [austrianize(note) if isinstance(note, str) else note
                               for note in recipe['dataNotes']]
    if recipe.get('servingsNote'):
        recipe['servingsNote'] = austrianize(recipe['servingsNote'])
    for ingredient in recipe.get('ingredients') or []:
        if ingredient.get('item'):
            ingredient['item'] = austrianize(ingredient['item'])
        if ingredient.get('note'):
            ingredient['note'] = austrianize(ingredient['note'])
        if ingredient.get('group'):
            ingredient['group'] = austrianize(ingredient['group'])
    for step in recipe.get('steps') or []:
        if step.get('text'):
            step['text'] = austrianize(step['text'])
        if step.get('group'):
            step['group'] = austrianize(step['group'])
    for side in recipe.get('sides') or []:
        if side.get('items'):
            side['items'] = [austrianize(item) for item in side['items']]
        if side.get('label'):
            side['label'] = austrianize(side['label'])
    return recipe
