# LLM Context — Discophery

Diese Datei bietet KI-Assistenten (Claude, ChatGPT, Copilot) den nötigen Kontext, um fundierte Hilfe bei der Entwicklung dieses Projekts zu leisten.

---

## 🎯 Projekt-Ziel
Ein persönlicher, werbefreier News-Feed als Single-Page-App (SPA). Fokus auf Schnelligkeit, Datenschutz und einfache Erweiterbarkeit.

---

## 🏗 Architektur & Tech-Stack

### Core
- **Vite & TypeScript**: Das Projekt nutzt Vite als Build-Tool und TypeScript für Typsicherheit.
- **Kein UI-Framework**: Es wird bewusst kein React, Vue oder Angular genutzt, um die App leichtgewichtig zu halten. Die UI-Manipulation erfolgt direkt über das DOM.
- **PWA**: Ein Service Worker verwaltet das Caching der Assets und sorgt für Offline-Fähigkeit.

### Datenfluss
1. **Initialisierung**: `main.ts` lädt, `auth.ts` prüft den Login-Status.
2. **Datenabruf**: `feed.ts` lädt alle aktivierten Feeds (inklusive RSS/Atom und Streaming-Listen) parallel direkt von den Quellen über einen CORS-Proxy (`allorigins.win` oder Fallback). Es gibt kein serverseitig vorgefertigtes JSON mehr.
3. **Verarbeitung**: RSS/Atom-XML bzw. werstreamt.es-HTML wird mit dem nativen `DOMParser` des Browsers geparst, normalisiert und in Artikel konvertiert.
4. **Filterung**: `filter.ts` wendet Keyword- und Source-Filter auf die Artikel an.
5. **Rendering**: `ui-cards.ts` generiert die HTML-Cards und fügt sie in den DOM ein.

### Speicher
- **localStorage**: Alle Benutzereinstellungen (aktive Feeds, ausgeblendete Artikel, Filter) werden lokal gespeichert. Es gibt kein Datenbank-Backend.

---

## 📁 Dateistruktur (src/)
- `config.ts`: Zentrale Konfiguration und Typ-Definitionen.
- `feed.ts`: Logik zum Laden und Parsen von RSS-Feeds.
- `feeds.ts`: Der statische Katalog der verfügbaren Feeds.
- `ui.ts`: Globales UI-Handling (Modals, Toggles, Suche).
- `ui-cards.ts`: Spezialisiert auf das Rendern der Nachrichten-Karten.
- `feed-manager.ts`: Logik zur Verwaltung der abonnierten Feeds.
- `filter.ts`: Filterregeln und Paywall-Erkennung.

---

## 🍳 Rezepte-Bereich

Der Rezepte-Bereich ist ein eigenständiges Modul neben dem Feed.

### Dateien
- `src/recipes.ts`: Laden von `public/data/recipes.json`, Filter, Sortierung, Mengenformatierung, Tagesrezept und gesamter `localStorage`-Zustand.
- `src/recipes-ui.ts`: Aufbau des Bereichs (Umschalter, Tagesrezept, Werkzeugleiste, Karten, Detailansicht, Aktionsleiste mit PDF und Teilen) und Hash-Routing (`#rezepte`, `#rezept/<id>`).
- `src/recipe-pdf.ts`: erzeugt das Rezept-PDF (A4) mit pdf-lib. Wird **dynamisch importiert**, damit pdf-lib und die Schriften nicht das Haupt-Bundle belasten.
- `src/recipe-share.ts`: Textbaustein fürs Teilen sowie WhatsApp, E-Mail, Zwischenablage, System-Freigabe (Web Share API) und Datei-Freigabe.
- `src/assets/fonts/`: Noto Sans (SIL OFL, siehe `OFL.txt`), damit Umlaute und Sonderzeichen wie ł, ą, ő im PDF stimmen.
- `src/recipe-highlight.ts`: leitet aus der Zutatenliste die Stichwörter ab (ohne Adjektiv, Singular/Plural, Kürzungen wie Mehl/Kartoffelmehl) und markiert deren Vorkommen in den Schritten. Die App setzt sie als `.recipe-step__mark`, das PDF setzt sie fett und in der Akzentfarbe.
- `src/types.ts`: Typen für Rezepte, Zutaten und Schritte.
- `src/recipes.ts` kennt zusätzlich `TAG_ORDER` und `TAG_LABELS` (Sonderkategorien wie vegetarisch, airfryer oder dessert) sowie `matchesTags()` und `countTags()` für die Filterleiste.
- `style-recipes.css`: Styles des Bereichs.
- `scripts/validate-recipes.py`: Gate für Rezeptdaten und Fotos (ohne Abhängigkeiten).
- `scripts/smoke-recipes.py`: optionaler Browser-Test (braucht Playwright, kein CI-Gate).

### Datenfluss
1. `main.ts` ruft `initRecipes()` auf; der Datensatz wird einmalig per `fetch` geladen.
2. `recipes.ts` hält die Daten im Speicher und filtert bzw. sortiert sie für die Liste.
3. Die Detailansicht berechnet Mengen aus der gewählten Personenzahl und schreibt Änderungen in den `localStorage`.
4. Das Tagesrezept wird deterministisch aus dem Datum abgeleitet; „Neu würfeln" speichert für heute eine andere Wahl.

### Speicher-Schlüssel
- `discophery_recipe_steps`: abgehakte Zubereitungsschritte je Rezept.
- `discophery_recipe_ingredients`: abgehakte Zutaten je Rezept.
- `discophery_recipe_servings`: gewählte Personenzahl je Rezept.
- `discophery_recipe_daily`: Tagesrezept und Datum.
- `discophery_recipe_filter`: Suchbegriff, Sammlung, Sortierung und gewählte Sonderkategorien.

### Besonderheiten
- Alle Fotos sind KI-generiert; `imageSource` ist daher immer `ai`. Der Validator erzwingt das.
- `origin` unterscheidet die Herkunft: `pdf` = aus „Meine Rezeptsammlung 2026" (mit `sourcePages`),
  `eigen` = eigene Komposition (ohne Seitenangabe, Quellenzeile „Quelle: eigene Rezeptsammlung (Discophery)").
- `tags` nennt die Sonderkategorien eines Rezepts (z. B. `vegetarisch`, `airfryer`, `suppe`).
  Neue Rezepte bringen sie selbst mit, bei älteren Rezepten leitet `scripts/recipes/tags.py` sie
  aus Titel, Zutaten, Schritten und Zeitangabe ab. Die App filtert danach in der Filterleiste.
- Die eigenen Rezepte liegen in `scripts/recipes/zone_e1.py`, `zone_e2.py` (Europa) und `zone_e3.py` (Asien)
  und werden in `build_dataset.py` zur Sammlung `weltkueche` hinzugefügt.
- Der Service Worker (`public/sw.js`) wird beim Build über das Plugin `serviceWorkerAssetList` in
  `vite.config.ts` mit den gehashten Assets versorgt. **Bei Änderungen an der App-Shell die
  Cache-Version in `public/sw.js` hochzählen**, sonst liefern Rückkehrer alte Dateien aus.
- Rekonstruierte oder geschätzte Werte stehen in `dataNotes` bzw. in den Zutaten-Notizen und werden angezeigt.
- **PDF und Teilen:** Das PDF wird vollständig im Browser gebaut (pdf-lib + eingebettete Noto Sans). Wichtig: die **Schriftbytes** werden gecacht, nie die PDF-Objekte – ein Schriftobjekt gehört immer zu genau einem Dokument.
- Die Schriften müssen in der Pre-Cache-Liste des Service Workers stehen (das Build-Plugin nimmt dafür `.ttf` mit auf), sonst fehlen sie offline.
- Beim Teilen werden Text, Link und Foto nur an die gewählte App des Geräts übergeben; es gibt keinen Upload und keine fremde API.
- **Das PDF enthält bewusst keine Quellenangabe und keine `dataNotes`.** Beides steht nur in der App — ein PDF geht an andere, die Sammlung selbst gehört nur dem Besitzer.
- Die Pipeline zur Erzeugung des Datensatzes liegt in `scripts/recipes/` und wird nicht von der CI ausgeführt.

---

## 📜 Coding-Regeln
1. **Kommentare auf Deutsch**: Erklärungen für den Anwender (User-Stories) auf Deutsch, rein technische Implementierungsdetails in Englisch.
2. **Kein innerHTML**: Aus Sicherheitsgründen (XSS) immer `textContent` oder DOM-Element-Erzeugung nutzen.
3. **Explizite Typisierung**: Da wir TypeScript nutzen, sollten Interfaces und Types konsequent verwendet werden.
4. **Fehlertoleranz**: Feed-Ladevorgänge müssen isoliert sein (`Promise.allSettled`), damit ein defekter Feed nicht die gesamte App blockiert.
5. **Performance**: DOM-Manipulationen sollten so gering wie möglich gehalten werden (z.B. DocumentFragment nutzen).

---

## 🛠 Bekannte Besonderheiten
- **Paywall-Labeling**: Die App erkennt Paywall-Marker (z.B. (g+), [plus]) im Titel/Text und markiert diese Artikel visuell.
- **Google News URLs**: Google-News-RSS-Links werden serverseitig aufgelöst, um direkte Klicks zu ermöglichen.
- **CORS-Hürde**: Ohne Proxy können RSS-Feeds nicht direkt im Browser geladen werden.

---

## 🎬 Streaming-Feeds (HTML-Scraping)

Manche Feeds haben keinen RSS-Feed und werden stattdessen per HTML-Scraping befüllt. Aktuell betrifft das neue Flatrate-Inhalte bei Streaming-Diensten.

### Architektur

Der Client ruft diese Feeds (deren URLs auf `werstreamt.es` verweisen) genau wie die RSS-Feeds über den CORS-Proxy ab.
`feed.ts` erkennt diese URLs über die Hilfsfunktion `_isWerstreamtUrl(url)` und leitet den geladenen HTML-Inhalt an die clientseitige Scraping-Funktion `_scrapeWerstreamt(content, feed)` weiter, welche die Einträge mittels des nativen `DOMParser` parst.

### Unterstützte Anbieter

| Feed-ID             | Anbieter          | URL-Muster auf werstreamt.es |
|---------------------|-------------------|-----------------------------|
| `amazon-prime-new`  | Amazon Prime      | `.../anbieter-prime-video/...` |
| `netflix-new`       | Netflix           | `.../anbieter-netflix/...` |
| `disney-plus-new`   | Disney+           | `.../anbieter-disney-plus/...`|
| `apple-tv-new`      | Apple TV+         | `.../anbieter-apple-tv/...` |
| `filmfriend-new`    | Filmfriend        | `.../anbieter-filmfriend/...` |
| `magentatv-new`     | MagentaTV         | `.../anbieter-magentatv/...`  |
| `netzkino-new`      | Netzkino          | `.../anbieter-netzkino/...`   |

### Neuen Anbieter hinzufügen

1. Passenden Eintrag in `src/feeds.ts` mit der entsprechenden `werstreamt.es`-URL hinzufügen.
2. Die Kategorie `streaming` in `src/config.ts` ist bereits vorhanden.

