# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

## [Unreleased] - Dezember 2026

### 72 neue Rezepte aus den Speisekarten der eigenen Restaurants
- **Sechs Restaurants wurden zu eigenen Kompositionen übersetzt:** KOKO House (11), eine asiatische Speisekarte mit Pad Thai und Gaeng-Currys (6), Oishii (6), ein Wiener Restaurant mit koreanischen Gerichten (3), Loong (10), Mantra (7), GOA WOK'N'ROLL (13) sowie Reload24 und Zum Italiener (16).
- **Neue Gerichte:** Entenrollen, Gedämpfte Garnelentasche, Baozi mit Rindfleisch und mit Gemüse, Guotie und Jiaozi (mit allen Varianten im Rezept), Beef Donburi Bowl, Spicy Korean Fried Chicken Donburi Bowl, Tantan Bowl, Soft Beef Bowl, Chicken Masala, Panko Chicken, Pad Thai mit Rindfleisch und mit Garnelen, Gaeng Daeng, Gaeng Khiaw Whan und Gaeng Panaeng, Oishii Spezial Don, Bulgogi Don, Agamo Don, Crispy Chicken Don, Dragon und Tiger Rolls, Pikanter Salat, Sesam Chicken, Koreanisches Chicken, Ameisen auf dem Baum, Glückliches Schweinefleisch, Ente mit Bambussprossen und Pilzen, Ente mit Ananas, Gan Guo Chicken und Beef, Cashew Chicken, Hühnerfleisch Teriyaki, Curry Ente, Gong Bao Beef, Panir Pakoda, Chicken Tikka, Tomatensuppe, Lamm Korma, Matar Paneer, Shahi Paneer, Raita, Macchi-, Piaz- und Prawn Pakora, Kalcutta Chicken, Mandul, Chicken Goa, Yellow Spring Chicken, Satey Ayam, Special Home Chicken, Singapur Home Chicken, Golden Chicken, Prawn Bhuna Hua, Golden Prawn, Puri, Steirischer Rindfleisch- und Backhendlsalat, Thunfisch-Salat, Rosa gebratene Beiriedschnitte, Gebackener Emmentaler, Tafelspitz, Cordon Rouge, Kas Spotzn, Holzhackernockerl, Horenso- und Wakame-Salat, Crema di pomodoro, Calamari alla griglia, Gnocchi con filettini di manzo, Spaghetti d'aglio olio e peperoncino und Riso di Maroni.
- **Eigene Rezepte ohne Quellenangabe:** alle 72 Rezepte tragen `origin: 'eigen'` und `sourceLabel: None`, jede Zutat, jeder Schritt und jeder Tipp ist neu formuliert, jedes Foto ist KI-generiert (72 neue Bilder).
- **Dubletten wurden bewusst nicht wiederholt:** Bulgogi, Koreanische Bibimbap-Schüssel, Tofu-Bibimbap, Pad Thai mit Huhn, Xiaolongbao, Chinesische Jiaozi-Teigtaschen, Mildes Butter Chicken, Mildes Hühner-Korma, Hühner-Vindaloo, Chicken Tikka Masala, Gan Bian Beef, Goanesisches Hühner-Xacuti, Palak Paneer, Pakora aus Gemüse, Teriyaki-Burger, Saté-Spieße, Knoblauch-Käse-Naan, Spareribs vom Grill, Roastbeef-Salat, Lasagne und Tiramisu sind bereits in der App.
- **Neue Kategorien in der Auswahl:** Dim Sum, Donburi & Bowls und Thailand.

### Oesterreichische Sprache in allen Rezepten
- **Die App spricht jetzt durchgehend Oesterreichisch:** Hackfleisch heisst Faschiertes, Hähnchen heisst Huhn, Sahne heisst Obers, Brötchen heisst Semmel, Kartoffel heisst Erdapfel, Tomate heisst Paradeiser, Aubergine heisst Melanzani, Aprikose heisst Marille, Möhre heisst Karotte, Quark heisst Topfen, Spätzle heisst Nockerl und Pflaume heisst Zwetschke.
- **Die Umstellung läuft als Regel im Build** (`scripts/recipes/austrian.py`), damit Titel, Zutaten, Schritte, Beschreibungen, Tipps und Beilagen aller Zonen gleich behandelt werden: 86 Titel und rund 1800 Textstellen in 465 von 772 Rezepten.
- **Komposita werden mitgeführt:** Rinderhack wird Rinderfaschiertes, Bratkartoffeln werden Braterdäpfel, Kartoffelsalat wird Erdapfelsalat, Burgerbrötchen wird Burgersemmel, Tomatensauce wird Paradeisersauce und Hühnerkeulen bleiben Hühnerkeulen.
- **„gehackt" und „hacken" bleiben unverändert**, nur die Zutat „Hack" heisst jetzt „Faschiertes". „Süßkartoffel" bleibt ebenfalls so.
- **Fälle stimmen:** „mit Hack" heisst „mit Faschiertem", „das Hack" heisst „das Faschierte", und die Mehrzahl im Dativ wird korrekt gebildet („mit den Erdäpfeln", „mit frischen Paradeisern").
- **IDs und Bilddateien bleiben unverändert**, damit bestehende Links und die KI-Fotos gültig bleiben.

### Rock & Cook: 13 Gerichte aus den Fotoseiten neu formuliert
- **Die Rezepte aus dem Rock-&-Cook-Buch** sind jetzt als eigene Kompositionen in der Sammlung: Schwarzes Risotto mit Tintfisch und Sepia, Tropischer Hot Dog mit Hackfleisch und Ananas, Oktopus-Salat mit Paprika und Olivenöl, Schokoladenkuchen mit Kinderschokolade, knusprige Frühlingsrollen aus dem Backofen, Fisch-Tacos mit Chili und Limette, geräuchertes Hähnchen am Knochen in Bouillon, Frühlingszwiebelsuppe mit Käsebrot, Fish & Chips mit Essigsauce, Wraps mit Hähnchen, Tomate und Mozzarella, geschwärzter Fisch aus der Pfanne, Limetten-Tarte mit Zitronencreme und vietnamesische Suppe mit Garnelen und Limette.
- **Eigene Zutatenlisten und Schritte**, keine Bandnamen, keine Album- oder Songtitel, keine Zitate und keine Quellenangabe — die Rezepte stehen unter dem Tag `rock-cook` und zählen zu den 28 Rock-&-Cook-Rezepten.
- **14 Seiten gelesen**, davon war eine Seite im Foto unlesbar; dieses Gericht wurde nicht übernommen.

### Abgleich aller abfotografierten Seiten: 8 fehlende Gerichte ergänzt
- **Alle 40 Seiten der übrigen Fotostrecken wurden Seite für Seite ausgelesen** und mit dem Bestand abgeglichen. Bereits vorhanden waren rund 70 Gerichte (Topfengitter, Maroninnockerl, Raffaello-Schnitten, Kokosbusserl, Lambadaschnitten, Biologischer Rotweinkuchen, Schokoladentorte, Ameisenhaufen-Schnitten, Ananas-Malakoff-Torte, Apfelgugelhupf, Ekakaffee-Sahneschnitten, Schwedenbomben-Torte, Ribiselkuchen, Novak-Schnitten, Erdäpfel-Bärlauch-Strudel, Kaffee-Gugelhupf, Karottenkorte, Bananenbrot, Haselnußroulade, Buttermilchschnitten, Pikante Schnecken und mehr).
- **Neu ergänzt und neu formuliert:** Joghurttorte mit Obst, Fruchtikuss mit Fruchtglas, Apfelschnitten mit Apfelmus, gebackene Apfelschnitte aus Mürbeteig, Hühncurry à la Madras, gefülltes Brot mit Prosciutto, Nuss- und Marmeladen-Knödel sowie Zitronen-Hefeteig mit Vanille.
- **Bestand:** 730 Rezepte, 6942 Zutaten, 3454 Schritte, 730 KI-Fotos, davon 457 Rezepte mit Beilagen.

### 121 neue Rezepte in drei neuen Kategorien
- **Fingerfood (24 Rezepte):** Samosa, Pakora, Gyoza, Dim-Sum-Häckchen, Chicken Wings, Saté-Spieße, Acar, Lumpia, Bakwan, Curry-Puff, Bruschetta, Arancini, Käse-Gemüse-Croquetten, Quiche-Bites, Kartoffel-Laibchen, Oliven, Caprese-Spieße, Jakobsmuscheln in Tempura, Chicken Tenders, Nachos sowie Bananen- und Süßkartoffelbällchen.
- **Tapas (10 Rezepte):** Albóndigas, Gambas al Ajillo, Boquerones en Vinagre, Pimientos del Padrón, Chorizo con Sidra, Tostada con Tomate y Jamón – dazu die vier bereits vorhandenen spanischen Tapas Patatas Bravas, Tortilla Española, Croquetas de Jamón und Pulpo a la Gallega, die dafür in die Kategorie „Tapas" wandern.
- **Burger (25 Rezepte):** vom klassischen Cheeseburger über Bacon, BBQ, Jalapeño, Chicken-Crispy, Pulled Pork, Lachs, Garnelen, Teriyaki, Münchner Wurst, Avocado, Ei, Bratwurst, Curry, Chili, Leberkäse, Thunfisch, Süßkartoffel, Räucherlachs, Tofu, Hummus und Rübchen bis zum Sweet-and-Spicy-Burger.
- **Europäische und amerikanische Klassiker:** gebratene Kalbsbrust mit Brotfüllung, Weihnachtsgans mit Kastanien, Kartoffel-Lauch-Cremesuppe, Kaspressknödelsuppe, Flammkuchen, Seeteufelsteaks, Kalbsschnitzel Savoyer Art, Rindergulasch mit Guinness, Hirsch- und Rehragout, Tessiner Risotto, Berner Schweinebraten in Safransauce, Bifteki, Lachsstartar, Ceviche, Momos, Pizzette, Polenta, Seezungenfilet, Wildschweinrücken, Gazpacho, Waldpilzterrine, Paella, Chakalaka-Spareribs, New-World-Gerichte und vieles mehr.
- **Bestand:** 709 Rezepte, 6701 Zutaten, 3322 Schritte, 709 KI-Fotos.

### Beilagen-Schalter in der App
- **Neues Feld `sides`:** jedes Rezept kann typische Beilagen, Salate, Saucen und Dips nennen. Für die 121 neuen Rezepte sind sie von Hand gesetzt, für den Altbestand leitet `scripts/recipes/side_dishes.py` passende Vorschläge ab (Salat, Bratkartoffeln, Ofengemüse, Sauce).
- **Schalter „ausblenden/anzeigen"** direkt im Rezept: unter der Überschrift „Beilagen & Saucen" blendet der User die Beilagen im Detail, im geteilten Text und im PDF ein oder aus. Die Einstellung bleibt lokal im Browser (localStorage), ohne Tracking.
- **Bestand:** 436 der 709 Rezepte nennen Beilagen und Saucen.

### 16 Rezepte: Wokgerichte, asiatische Klassiker und deutsche Gerichte
- **Neue Kategorie „Wokgerichte"** mit vier chinesischen Wokgerichten: Wok-Hähnchen mit Gemüse (Chǎo Jī Cài), Wok-Rind mit schwarzem Pfeffer (Hēi Pí Niú Ròu), Wok-Garnelen mit Chili (Lóng Xiā) und Wok-Gemüse mit Cashew (Xiāng Guō Shū Cài).
- **Asiatische Klassiker:** Nasi Goreng mit Hähnchen, Bami Goreng mit Huhn (Mi Goreng), Curryreis mit Puten und Früchten (Nasi Kari), Glasnudelsuppe mit Hühnerfleisch (Jī Tāng Fěn Sī Tāng), Orangenente mit Orangenschale (Chéng Pí Yā), Schweinefleisch Szechuan (Huí Guō Ròu), Schweinefleisch mit Erdnusssauce (Moo Satay) und Kabeljau mit Mango-Sauce (Ikan Mangga).
- **Deutsche Gerichte:** Madeira-Rind mit Austernsauce, überbackener Kabeljau in Biersauce, Schwammerleintopf und Bierfleisch mit frittierten Selleriescheiben.
- **Eigene Kompositionen** mit eigenen Zutatenlisten und Schritten, keine Quellenangabe im Detail, 16 neue KI-Fotos.
- **Bestand:** 588 Rezepte, 5452 Zutaten, 2636 Schritte, 588 KI-Fotos.

### 17 chinesische Rezepte mit Originalnamen
- **Eigene Kompositionen** aus 10 abfotografierten Seiten mit chinesischen Gerichten: Hähnchen in Erdnusssauce, Huhn mit Walnüssen, Hähnchenbrust mit Sojasprossen, Hähnchen mit Sesam, Chili-Hühnchen nach Sichuan-Art, süß-saures Ananas-Hühnchen, Zitronenhühnchen mit Ingwer, Frühlingsrollen mit Hühnerfüllung, vegetarische Frühlingsrollen mit Tofu, Won-ton-Suppe, chinesischer Feuertopf, scharfe Pflaumensauce, Knoblauchsauce, Ente mit Gemüse nach Taiwan-Art, Ente mit Tausend Gewürzen, Rindfleisch mit Austernsauce und Rindfleisch in Sojasauce.
- **Echter chinesischer Name im Titel** (z. B. Hähnchen in Erdnusssauce (Huā Shēng Jī), Ente mit Tausend Gewürzen (Bǎi Wèi Yā), Rindfleisch in Sojasauce (Hóng Shāo Niú Ròu)).
- **Eigenständig umformuliert:** eigene Zutatenlisten, eigene Schritte, keine Autoren- oder Küchennamen, keine Fremdquellen und keine Quellenangabe im Detail.
- **Neuer Tag `chinesisch`** in der Filterleiste für die 17 Gerichte.
- **Bestand:** 572 Rezepte, 5238 Zutaten, 2539 Schritte, 572 KI-Fotos.

### Neue Kategorie: Rock & Cook
- **15 eigene Rezepte** im Geist eines Rock-Kochbuchs, aber ohne Übernahme: Riff-Fritten mit scharfer Mayo, Beat-Suppe mit geröstetem Knoblauch und Weißbohnen, Backstage-Bowl mit Tofu und Erdnusssauce, Trommel-Frikadellen mit Käse, Tournee-Wrap mit Hähnchen, Headliner-Curry mit Hähnchen und Reis, Spotlight-Salat mit gegrilltem Hähnchen, Platten-Schnitten mit Roastbeef, Ampel-Bratlinge, Vinyl-Flatbread mit Tomaten und Knoblauch, Crowd-Popcorn mit Parmesan, Encore-Bowl mit Hähnchen und Gemüse, Soundcheck-Kartoffelpuffer mit Kräuterquark, Gitarren-Pizza mit scharfer Salami und Rock-Plate Chicken vom Blech.
- **Eigene Kreationen:** keine Bandnamen, keine Songtitel, keine Zitate, keine Fremdquellen — die Rezepte sind neu entwickelt und tragen wie die übrigen eigenen Rezepte keine Quellenangabe.
- **Neuer Tag `rock-cook`** in der Filterleiste; alle 15 Rezepte sind Gerichte oder Snacks und damit auch als Tagesrezept geeignet.
- **Bestand:** 555 Rezepte, 5030 Zutaten, 2439 Schritte, 555 KI-Fotos.

### Zweite Folge abfotografierter Seiten
- **26 weitere Rezepte**, eigenständig formuliert: Biologischer Rotweinkuchen, Schokoladentorte, Topfen-Pfirsich-Torte, Topfenwelle, Topfengitter, Ananas-Malakoff-Torte, Apfelgugelhupf, Ameisenhaufen-Schnitten, Nutellaschnitten, Schwedenbomben-Schnitten, Schwedenbomben-Torte, Topfencharlotte, Weichselkuchen, Ribiselkuchen, Rocher-Schnitten, Nussrehrücken, Raffaello-Schnitten, Novak-Schnitten, saftiger Obstkuchen, Maroninnockerl, Lido-Schnitten, Kokosbusserl, Lambadaschnitten, Ekakaffee-Sahneschnitten, Marmorkuchen und Tiramisu.
- **Ergänzt und ohne Quellenangabe** — wie bei der ersten Folge.
- **Bestand:** 540 Rezepte, 4845 Zutaten, 2366 Schritte, 540 KI-Fotos.

### Tagesrezept zeigt nur Mahlzeiten
- Das „Rezept des Tages" und „Neu würfeln" ziehen aus den Rezepten ohne Dessert-Tag. Torten, Kuchen und andere Desserts sind damit weiterhin in der Sammlung, aber nie als Tagesvorschlag.
- Test im Browser-Smoke-Test: das Tagesrezept muss eine Mahlzeit sein.

### Gan Bian Beer wird zu Gan Bian Beef
- Das Rezept aus der Sammlung ist keine Peking-Ente, sondern Peking-Rind: gebratenes Rinderfleisch mit knusprigen Pfannkuchen, Frühlingszwiebeln und einer glänzenden Sojasauce. Titel, Zutaten, Schritte und Foto wurden angepasst.

### 24 Rezepte aus abfotografierten Seiten
- **Eigenständig formuliert:** Aus 20 fotografierten Seiten der Sammlung (Kochbuch, PDF, Magazin und handschriftliche Notizen) wurden 24 Rezepte neu geschrieben — eigene Zutatenlisten, eigene Reihenfolge, eigene Begründungen im Hausstil („Thema: …“).
- **Ergänzt zu ganzen Gerichten:** Was auf den Seiten nur ein Teilstück war, wurde vervollständigt: das gefüllte Brot wurde zum Focaccia mit Tomatensalat, die Bananenbrot-Notiz bekam einen Chiasamen-Pudding, das Chili con Carne Reis und Käse, das Curry eine Beilage.
- **Ohne Quellenangabe:** Die 24 Rezepte nennen keine Quelle — im Detail und im PDF steht für sie keine Quellenzeile.
- **Bilder:** 24 neue KI-generierte Fotos.
- **Bestand:** 514 Rezepte, 4478 Zutaten, 2216 Schritte, 514 KI-Fotos.

### 133 neue Rezepte
- **120 Rezepte mit Sonderkategorien:** Airfryer (15), vegetarisch & vegan (20), Suppen & Currys (15), Frühstück, Snacks & Aufstriche (20), Blechgerichte (10), Slow Cooker (8), Grill (8), Beilagen (8), Desserts & Backen (8) sowie Vorrat & Einkochen (8). Alle als eigene Kompositionen im Stil des Referenzrezepts „Süß-saures Schweinefleisch" – jeder Schritt beginnt mit einem Thema, danach fließender Text mit Mengen im Satz.
- **13 weitere Einzelrezepte:** Zwiebelrostbraten, Cevapčići, Vanillerostbraten, knusprige Ente, Storchenschnitzel (Putenschnitzel mit Cornflakes paniert), Cordon bleu, Knoblauchcremesuppe, Marillen- und Erdbeerködel, Selchfleischknödel, Tortellini alla mamma rosa, Peking duck (Gan Bian Beer), Palatschinken und Cannelloni.
- **Fotos:** 133 neue KI-generierte Fotos (36 MB WebP für alle 490 Rezepte).
- **Bestand:** Europa 168, Asien 92, Nordamerika 82, Lateinamerika 31, Afrika 20, Australien & Ozeanien 16, Naher Osten 11, Klassiker 4, US-Klassiker 40, Einzelrezepte 26.

### Sonderkategorien und Filterleiste
- **Neues Feld `tags`:** Jedes Rezept trägt jetzt Schlagwörter wie vegetarisch, vegan, Suppe, Curry, Beilage, Dessert, Frühstück, Snack, Sauce, Dip, Backen, Blechgericht, Grill, Airfryer, Slow Cooker, Pfanne, Protein, Gemüse, Vorrat, Schnell oder Low Carb. Die 133 neuen Rezepte bringen ihre Kategorien selbst mit, bei den älteren Rezepten leitet `scripts/recipes/tags.py` sie aus Titel, Zutaten, Schritten und Zeitangabe ab.
- **Filterleiste:** Unter den Sammlungs-Chips steht eine eigene Leiste mit den Sonderkategorien und den Trefferzahlen. Mehrere Kategorien wirken wahlweise gemeinsam („Beliebig") oder alle zusammen („Alle Tags"); die Auswahl bleibt im `localStorage` erhalten.
- **Sichtbarkeit:** Das Detail zeigt die Kategorien als Abzeichen, die Rezeptkarten nennen die beiden wichtigsten.

### Rezepte-Bereich (neu)
- **Zweiter Bereich:** Umschalter zwischen News-Feed und Rezepten, erreichbar auch über `#rezepte`.
- **Datensatz:** 490 Rezepte (26 Einzelrezepte, 424 regionale Rezepte, 40 US-Klassiker) mit 4156 Zutaten und 2079 Zubereitungsschritten in `public/data/recipes.json`.
- **Tagesrezept:** deterministischer Vorschlag pro Tag mit „Neu würfeln"-Button.
- **Liste:** Suche, Sammlungsfilter und Sortierung; Detailansicht mit Portionen-Stepper sowie abhakbaren Zutaten und Schritten.
- **Fotos:** jedes Rezept hat ein Foto; alle Fotos sind KI-generiert und werden in der App gekennzeichnet. Die Fotos aus der Quell-PDF werden nicht veröffentlicht.
- **Zustand:** abgehakte Zutaten und Schritte, Portionen, Tagesrezept und Filter liegen im `localStorage`.
- **Qualität:** `scripts/validate-recipes.py` prüft Rezeptdaten und Fotos; das Gate läuft in `scripts/local-ci.sh` und im Deploy-Workflow.
- **Pipeline:** `scripts/recipes/` enthält die Werkzeuge zur Erzeugung von Datensatz und Fotos, inklusive aller Bild-Prompts in `prompts.json`.

### Rezept als PDF und Teilen
- **„Als PDF speichern":** Jedes Rezept lässt sich als gestaltetes A4-PDF herunterladen – Titelblock mit Foto, Beschreibung, Tipp, Zutaten in zwei ausgewogenen Spalten und nummerierte Zubereitungsschritte. Der Text bleibt Vektor (scharf und auswählbar), der Link zur App ist in der Fußzeile klickbar, die Herkunft steht als Zeile im Dokument.
- **Schriften:** Eingebettete Noto Sans (SIL OFL, alsSubset ~100 KB je Schnitt), damit Umlaute und Sonderzeichen wie ł, ą, ő oder ż korrekt erscheinen. Die Schriftobjekte gehören immer zu genau einem PDF, deshalb werden nur die Schriftbytes zwischengespeichert.
- **Ohne interne Datenhinweise:** Das PDF enthält bewusst keine „Hinweise zur Datenlage" (z. B. „Eigenes Rezept für Discophery, nicht in der PDF enthalten" oder rekonstruierte Textstellen). Die bleiben in der App, im geteilten Dokument stehen nur Titel, Mengen, Schritte, Tipp, Foto und die Quellenangabe.
- **Teilen:** Menü mit System-Freigabe (Web Share API), WhatsApp, E-Mail, Zwischenablage sowie „Foto teilen" und „PDF teilen". Der geteilte Text enthält Titel, Zutaten, Schritte, Tipp, den Link zum Rezept und den Hinweis, dass das Foto KI-generiert ist.
- **Technik:** pdf-lib und @pdf-lib/fontkit werden erst beim Klick auf „Als PDF speichern" geladen (dynamischer Import), das Haupt-Bundle bleibt klein. Das Service-Worker-Plugin nimmt die Schrifdateien jetzt in die Pre-Cache-Liste auf, damit die PDF-Funktion auch offline funktioniert.
- **Tests:** Der Browser-Smoke-Test prüft Aktionsleiste, Teilen-Menü und erzeugt ein PDF (Signatur und Dateigröße).

### Auswahl der Rezepte verfeinert
- **„Weltküche" ist aufgeteilt:** Statt einer Sammlung gibt es jetzt Europa (113), Asien (60), Nordamerika (63), Lateinamerika (29), Australien (16), Afrika (14), Naher Osten (5) und Klassiker (4). Einzelrezepte und US-Klassiker bleiben unverändert.
- **Im Detailansicht** entfällt das überflüssige Sammlungs-Abzeichen, wenn die Region die Sammlung bereits benennt.

### Rezepte erweitert und umformuliert
- **+35 Rezepte:** 10 aus Mittel- und Südamerika, 10 aus Afrika (5 West-, 5 Ostafrika), 10 aus Australien und Neuseeland, 5 aus Hawaii. Damit: Südamerika 18, Australien & Neuseeland 16, Hawaii 15, Westafrika 8, Ostafrika 6.
- **Alle 140 eigenen Rezepte umformuliert** — nach dem Vorbild „Süß-saures Schweinefleisch“: jeder Schritt beginnt mit einem kurzen Thema („Saucenmischung vorbereiten: …“), danach fließender Text mit Mengen im Satz und Begründungen; 731 Schritte, einheitlicher Stil.
- **Zutaten-Hervorhebung:** In der Zubereitungsanleitung werden die Zutaten des Rezepts hervorgehoben — in der App farblich, im PDF fett. Erkannt werden auch Varianten wie „Paprika“ zu „rote Paprikaschote“ oder „Mehl“ zu „Kartoffelmehl“.
- **Ohne Datenhinweise bei eigenen Rezepten:** Der automatische Hinweis „Eigenes Rezept für Discophery, nicht in der PDF enthalten“ entfällt. Die Hinweise zu rekonstruierten PDF-Textstellen bleiben nur dort stehen, wo es etwas zu erklären gibt.
- **Ohne Quellenangabe im PDF:** Das Dokument nennt weder Seiten der Sammlung noch die eigene Herkunft — in der Fußzeile steht nur der Link zur App.
- **Abstand im Rezeptbereich:** Zwischen „Rezept des Tages“ und der Werkzeugleiste steht jetzt ein Trenner statt eines großen Leerraums.

### Rezeptbestand erweitert
- **105 neue Rezepte**, Schwerpunkt Europa und Asien: Benelux, Griechenland, Spanien, Großbritannien & Irland, Polen & Osteuropa, Türkei & östliches Mittelmeer, Ungarn, Österreich & Deutschland, Skandinavien sowie China & Hongkong, Indien & Südasien, Korea, Philippinen und Südostasien.
- **Ziel erreicht:** jede dieser Unterregionen enthält jetzt mindestens zehn Rezepte (Griechenland elf).
- **Eigene Kompositionen:** Die Rezepte sind neu erstellt, nicht aus der PDF übernommen. Sie sind im Detailansicht als „Quelle: eigene Rezeptsammlung (Discophery)" gekennzeichnet und als Datenhinweis vermerkt; Portionsangaben sind als Richtwert markiert.
- **Neue Unterregion Skandinavien** in der Sammlung Weltküche.
- **Neue Fotos:** Für jedes der 105 Rezepte wurde ein eigenes KI-Foto erzeugt; alle 322 Fotos der App sind KI-generiert.
- **Datenmodell:** Neues Feld `origin` (`pdf` | `eigen`) im Rezeptdatensatz; `scripts/validate-recipes.py` prüft, dass eigene Rezepte keine PDF-Seitenangabe tragen und PDF-Rezepte immer eine Seitenangabe haben.
- **Pipeline:** Die neuen Rezepte liegen in `scripts/recipes/zone_e1.py`, `zone_e2.py` und `zone_e3.py` und werden in `build_dataset.py` zur Sammlung Weltküche hinzugefügt; `prompts.json` enthält jetzt alle 322 Bild-Prompts.
- **Tests:** Der Browser-Smoke-Test prüft zusätzlich, dass die 14 aufgefüllten Unterregionen mindestens zehn Rezepte haben und die Quellenzeile eigener Rezepte stimmt (37 von 37 Prüfungen bestanden).

### Behoben
- **Zubereitungsschritte:** Die PDF schreibt die Zubereitung als Fließtext. Bisher wurde jeder Absatz als **ein** Schritt übernommen — 29 Rezepte hatten dadurch nur einen Schritt. Der Parser teilt die Absätze jetzt an den Satzgrenzen (610 → 707 Schritte).
- **Kapitel- und Quellenzeilen:** Überschriften wie „1.8 Balkan" und die Quellenlinks am Rezeptende wurden als Schritte missverstanden; dadurch fehlte beim Ungarischen Gulasch die gesamte Zubereitung. Beides wird jetzt beim Einsammeln der Zeilen gefiltert.
- **Verdeckter Text:** Bei sechs Rezepten fehlt im PDF ein Textstück, weil es hinter einem Bild liegt. Diese Schritte wurden aus den Fragmenten rekonstruiert und als Datenhinweis gekennzeichnet.
- **Service Worker:** Die Pre-Cache-Liste nannte Build-Dateien ohne Hash, die es nicht gibt — das Install schlug still fehl, die App war nie offlinefähig. Die gehashten Assets werden jetzt beim Build in den Worker eingesetzt, HTML und Rezeptdaten werden netz-vor-cache geladen, damit keine alten Rezepte hängen bleiben.
- **Pages-Deploy:** `actions/deploy-pages` von v4 auf v5 gehoben — v4 fand das hochgeladene Artifact nicht mehr und ließ jedes Deployment scheitern.

## [Unreleased] - April 2026

### Architektur-Update
- **Vite Migration:** Projekt auf Vite umgestellt für besseres Development-Erlebnis und optimiertes Production-Building.
- **TypeScript Migration:** Gesamter Quellcode auf TypeScript umgestellt (`src/`).
- **GitHub Action Pre-Fetcher:** Es wurde ein serverseitiges Script (`scripts/fetch_feeds.py`) plus GitHub Action (`.github/workflows/fetch.yml`) hinzugefügt. Die Action stündlich/minütlich alle konfigurierten Feeds und legt sie unter `data/feeds.json` als Cache ab.
- **Client-Optimierung:** `feed.ts` lädt nun primär das vorkompilierte `feeds.json`. Nur benutzerdefinierte oder fehlende Feeds triggern noch den langsamen allorigins / corsproxy Fallback. 

### UI & UX
- **Card-basiertes Settings-Modal:** Die Einstellungsseite wurde komplett auf ein modernes Glassmorphism-Design mit Karten umgestellt. Toggles und Auswahllisten sind nun viel prominenter.
- **Top-Bar Redesign:** Das unnötige Padding zwischen den Elementen wurde komprimiert, das Layout wirkt aufgeräumter.
- **Lokale Suchfunktion:** In der Kopfzeile gibt es nun eine Artikel-Suche, um die bereits geladenen Cards live nach Titel oder Quelle zu filtern.
- **Progressives Rendering:** Sichtbar bessere `Time-to-first-Byte`. Der erste Feed der antwortet wird sofort gerendert, unabhänig von laggenden Quellen.

### Features
- **Sortierfunktion:** Nutzer können in den Einstellungen nun auf "Älteste zuerst" umschalten.
- **Erweitertes Feed-Manager Modul:** Ein Klick auf den Quell-Namen im Feed-Manager triggert sofort einen Filter auf diese Quelle und schließt den Manager.
- **Offline & Cache-Update:** PWA Service Worker (Cache v9) ist aktiv.
