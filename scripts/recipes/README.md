# Rezepte-Pipeline

Dieses Verzeichnis enthält die Werkzeuge, mit denen der Datensatz `public/data/recipes.json`
und die Fotos in `public/recipes/` erzeugt wurden. Die Pipeline wird **nicht** von der CI
ausgeführt — sie ist ein Wartungswerkzeug. Die CI prüft nur das Ergebnis
(`scripts/validate-recipes.py`).

## Voraussetzungen

- Python 3 mit `pymupdf` und `Pillow`
- Die Quell-PDF `Meine_Rezeptsammlung_2026.pdf` (liegt **nicht** im Repository)
- Für die Bildgenerierung: `mcode-tools` mit verbundenem Bild-Connector

## Konfiguration über Umgebungsvariablen

| Variable         | Standard                     | Bedeutung                                  |
|------------------|------------------------------|--------------------------------------------|
| `RECIPES_PDF`    | (leer)                       | Pfad zur Quell-PDF                          |
| `RECIPES_WORK`   | `scripts/recipes/.work`     | Zwischendateien und Receipts                |
| `RECIPES_GEN`    | `scripts/recipes/gen`       | erzeugte Originalfotos (JPEG)               |
| `RECIPES_OUT`    | `public/recipes`            | Zielordner der WebP-Dateien                 |

## Ablauf

```bash
export RECIPES_PDF=/pfad/zu/Meine_Rezeptsammlung_2026.pdf

python3 scripts/recipes/extract_flow.py     # PDF -> .work/flow.json (Textfluss + Bildgeometrie)
python3 scripts/recipes/parse3.py           # Basis-Parser (Zonen B und C)
python3 scripts/recipes/parse5.py           # Titel- und Textkorrekturen
python3 scripts/recipes/parse6.py           # Zone-C-Titelerkennung, Fusszeilen- und URL-Filter
python3 scripts/recipes/build_dataset.py    # -> public/data/recipes.json + .work/image-plan.json
python3 scripts/recipes/generate_images.py  # fehlende Fotos per Bildmodell erzeugen
python3 scripts/recipes/download_images.py  # Receipts -> gen/<id>.jpg
python3 scripts/recipes/make_images.py      # gen/<id>.jpg -> public/recipes/<id>.webp
python3 scripts/validate-recipes.py         # Pruefung des Ergebnisses
```

`zone_a.py` enthält die kuratierten Einzelrezepte (Seiten 3–32) und wird von
`build_dataset.py` importiert.

## Zonen und Sonderkategorien

| Datei | Inhalt |
|-------|--------|
| `zone_a.py` | kuratierte Einzelrezepte aus der PDF |
| `zone_e1.py`, `zone_e2a.py`, `zone_e2b.py`, `zone_e3.py`, `zone_f1.py` | eigene Rezepte für die Unterregionen |
| `zone_g1.py` … `zone_g10.py` | 120 eigene Rezepte mit Sonderkategorien (Airfryer, vegetarisch/vegan, Suppen & Currys, Frühstück/Snacks/Aufstriche, Blechgerichte, Slow Cooker, Grill, Beilagen, Desserts & Backen, Vorrat) |
| `zone_h1.py` | weitere Einzelrezepte (Wiener Rostbraten, Cevapčići, Storchenschnitzel, Cordon bleu, Palatschinken, Peking duck …) |
| `zone_i1.py`, `zone_i2.py`, `zone_i3.py` | 24 Rezepte aus abfotografierten Seiten der Sammlung, eigenständig formuliert und ohne Quellenangabe (`sourceLabel: None`) |
| `zone_j1.py` … `zone_j4.py` | 26 weitere Rezepte aus der zweiten Folge abfotografierter Seiten, ebenfalls eigenständig formuliert und ohne Quellenangabe |
| `zone_k1.py` … `zone_k3.py` | 15 Rezepte der Kategorie „Rock & Cook“ — eigene Kreationen mit rockigen Namen, ohne übernommene Rezepte |
| `tags.py` | vergibt die Sonderkategorien: eigene Angaben der neuen Rezepte plus Ableitung aus Titel, Zutaten, Schritten und Zeitangabe für die älteren Rezepte |

Der Builder liest alle Zonen ein und schreibt das Ergebnis nach `public/data/recipes.json`.
Rezepte ohne KI-Foto werden dabei übersprungen und am Ende als „Vorgemerkte Rezepte ohne KI-Foto"
gelistet.

## Fotos

Alle Fotos der App sind **KI-generiert**. Die Prompts stehen vollständig in `prompts.json`
(Schlüssel = Rezept-ID), damit jede Erzeugung nachvollziehbar ist.

- `generate_images.py` ist fortsetzbar: bereits erzeugte Bilder werden anhand der Receipts
  in `.work/receipts/` erkannt.
- Der Bilddienst erlaubt zehn Anfragen pro Minute, deshalb wartet das Skript zwischen den
  Batches und wiederholt bei Rate-Limit-Fehlern.
- `download_images.py` lädt die Bilder über ihre `node_id` und schreibt zusätzlich
  `gen/manifest.json` mit der Zuordnung Rezept-ID → `node_id`.

## Hinweise

- `gen/` und `.work/` sind bewusst nicht im Repository: die Originalfotos sind groß,
  und die Bildgenerierung ist nicht deterministisch.
- Rekonstruierte oder geschätzte Werte aus der PDF-Extraktion stehen im Datensatz in
  `dataNotes` bzw. in den Zutaten-Notizen und werden in der App angezeigt.
