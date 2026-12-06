# Discophery

Ein werbefreier, persönlicher News-Feed als Ersatz für Google Discover.  
Modernisiertes Setup mit **Vite**, **TypeScript** und **PWA**-Unterstützung.

---

## 🚀 Was ist Discophery?

Diese App aggregiert RSS-Feeds deiner Lieblingsseiten und präsentiert sie in einem übersichtlichen Card-Design. Inspiriert von Google Discover, aber mit Fokus auf Datenschutz und Kontrolle.

- **Keine Werbung** — Rein redaktionelle Inhalte ohne Tracking.
- **Privacy First** — Alle Einstellungen, Filter und Interaktionen bleiben lokal im Browser (`localStorage`).
- **Paywall-Erkennung** — Automatische Markierung von Inhalten hinter Bezahlschranken.
- **Offline-Ready** — Dank Service-Worker auch ohne aktive Internetverbindung nutzbar.
- **Voll anpassbar** — Integrierter Feed-Manager für Katalog- und benutzerdefinierte Feeds.
- **Streaming-Neu-Feeds** — Neue Inhalte bei Amazon Prime, Netflix, Disney+, Apple TV+, Filmfriend, MagentaTV und Netzkino (via werstreamt.es, 2× täglich aktualisiert).
- **Rezepte** — Zweiter Bereich mit einer privaten Rezeptsammlung, Tagesvorschlag und Kochmodus (siehe unten).

---

## 🍳 Rezepte-Bereich

Neben dem News-Feed gibt es einen zweiten Bereich mit einer privaten Rezeptsammlung.

- **Tagesrezept** — Jeden Tag ein anderer Vorschlag, per „Neu würfeln" lässt sich für heute ein anderes Rezept ziehen. Vorgeschlagen werden nur Gerichte, die für sich eine Mahlzeit ergeben — keine Torten und Kuchen.
- **Alle Rezepte** — 572 Rezepte, sortierbar und durchsuchbar. Die Auswahl ist nach Regionen unterteilt: Einzelrezepte, Europa, Asien, Afrika, Naher Osten, Lateinamerika, Nordamerika, Australien, Klassiker und US-Klassiker.
- **Rock & Cook** — 15 eigene Rezepte mit rockigem Namen: Riff-Fritten, Beat-Suppe, Backstage-Bowl, Trommel-Frikadellen, Tournee-Wrap, Headliner-Curry, Spotlight-Salat, Platten-Schnitten, Ampel-Bratlinge, Vinyl-Flatbread, Crowd-Popcorn, Encore-Bowl, Soundcheck-Kartoffelpuffer, Gitarren-Pizza und Rock-Plate Chicken vom Blech.
- **Sonderkategorien** — Über eine Filterleiste lassen sich Rezepte nach Schlagwörtern eingrenzen, zum Beispiel vegetarisch, vegan, Airfryer, Slow Cooker, Suppe, Curry, Beilage, Dessert, Frühstück, Snack, Grill, Blechgericht oder Vorrat. Mehrere Kategorien wirken wahlweise gemeinsam (Beliebig) oder alle zusammen (Alle Tags).
- **Portionen** — Die Personenzahl ist pro Rezept einstellbar; alle Mengen skalieren mit.
- **Kochmodus** — Zubereitungsschritte lassen sich abhaken; der Stand bleibt im Browser gespeichert.
- **Fotos** — Jedes Rezept hat ein Foto. Alle Fotos sind KI-generiert; die App kennzeichnet das im Detail.
- **Als PDF speichern** — Jedes Rezept lässt sich als sauber gesetztes PDF (A4) herunterladen: Titel, Foto, Zutaten in zwei Spalten, nummerierte Schritte. Text bleibt Vektor, Umlaute und Sonderzeichen stimmen.
- **Teilen** — Rezepttext, Link und Foto per WhatsApp, E-Mail, Zwischenablage, System-Freigabe oder als PDF-Datei teilen. Alles läuft im Browser, es wird nichts hochgeladen.
- **Datenschutz** — Wie beim Feed bleibt alles lokal: abgehakte Schritte, Portionen und Filter liegen im `localStorage`.

Die Rezeptdaten liegen in `public/data/recipes.json`, die Fotos in `public/recipes/`.
Wie der Datensatz entsteht, steht in `scripts/recipes/README.md`.

Optionaler Browser-Test (braucht Playwright, kein CI-Gate):
```bash
npm run build && npm run preview
python3 scripts/smoke-recipes.py
```

---

## 🛠 Technischer Stack

- **Framework**: Kein Framework (Vanilla UI-Logik) für maximale Performance.
- **Build-Tool**: [Vite](https://vitejs.dev/) für schnelles Development und optimierte Bundles.
- **Sprache**: [TypeScript](https://www.typescriptlang.org/) für Typsicherheit und Wartbarkeit.
- **Styling**: CSS Custom Properties (Variables) mit Support für Dark/Light Mode.
- **Datenquelle**: Rein clientseitig. Alle Feeds (RSS/Atom-Feeds sowie Streaming-Inhalte) werden direkt und parallel über einen CORS-Proxy (`allorigins.win` oder Fallback) geladen und im Browser geparst. Keine serverseitigen Updates erforderlich.
- **PDF-Erzeugung**: [pdf-lib](https://pdf-lib.js.org/) mit eingebetteter Noto-Sans-Schrift (SIL OFL). Wird erst beim Klick auf „Als PDF speichern" geladen (dynamischer Import), bleibt das Haupt-Bundle der App klein.

---

## 🏃 Schnellstart

### 1. Repository klonen & Abhängigkeiten installieren
```bash
git clone https://github.com/mazer666/discophery.git
cd discophery
npm install
```

### 2. Entwicklungsserver starten
```bash
npm run dev
```
Die App ist nun unter `http://localhost:5173` erreichbar.

### 3. Build für Produktion
```bash
npm run build
```
Das fertige Projekt liegt im Ordner `docs/` (optimiert für GitHub Pages).

---

## 📂 Projektstruktur

```
discophery/
├── src/                ← TypeScript Quellcode
│   ├── main.ts         ← Einstiegspunkt
│   ├── config.ts       ← Zentrale Konfiguration (Feeds, Timeouts, Storage-Keys)
│   ├── feed.ts         ← Feed-Loader & Parser
│   ├── ui.ts           ← UI-Logik & Event-Handling
│   ├── recipes.ts      ← Rezeptdaten, Filter, Sortierung, Mengen, Zustand
│   ├── recipes-ui.ts   ← Rezept-Bereich (Tagesrezept, Liste, Detail, Teilen-Menue)
│   ├── recipe-pdf.ts   ← PDF-Erzeugung (pdf-lib, dynamisch geladen)
│   ├── recipe-share.ts ← Teilen: Text, WhatsApp, E-Mail, Kopieren, System-Freigabe
│   ├── assets/fonts/   ← Noto Sans (SIL OFL) für das PDF
│   └── ...
├── public/             ← Statische Assets (Icons, Manifest, leere feeds.json)
│   ├── data/           ← recipes.json (Rezeptdatensatz)
│   └── recipes/        ← Rezeptfotos (WebP)
├── scripts/            ← Hilfs- und Migrationsskripte
│   ├── validate-recipes.py  ← Prüfung von Rezeptdaten und Fotos
│   └── recipes/        ← Pipeline zur Erzeugung des Datensatzes
├── archive/            ← Veraltete Dokumentation und Code-Relikte
├── index.html          ← HTML-Grundgerüst
└── vite.config.ts      ← Vite Konfiguration
```

---

## 📜 Lizenz

MIT — Frei für private und kommerzielle Nutzung.
