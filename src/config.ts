/**
 * @fileoverview Discophery — Zentrale Konfiguration
 *
 * Diese Datei ist die EINZIGE Datei die du als Nicht-Programmierer bearbeiten musst.
 * Feeds hinzufügen, OAuth einrichten, Verhalten anpassen — alles hier.
 *
 * WICHTIG: Nach Änderungen die Seite im Browser neu laden (F5).
 *
 * Projektregeln:
 *  - Keine Magic Numbers außerhalb dieser Datei
 *  - Kommentare auf Deutsch für alles User-relevante
 *  - Technische Keys und Werte bleiben auf Englisch
 */

/**
 * @typedef {Object} FeedConfig
 * @property {string}  id            - Eindeutige ID (Kleinbuchstaben, Bindestriche erlaubt)
 * @property {string}  name          - Anzeigename wie er in der UI erscheint
 * @property {string}  url           - Vollständige RSS/Atom-Feed URL
 * @property {string}  [fallbackUrl] - Optionale Fallback-URL wenn url leer/fehlerhaft
 * @property {string}  category      - Muss ein Schlüssel aus CONFIG.CATEGORIES sein
 * @property {string}  language      - Sprache des Inhalts: 'de' oder 'en'
 * @property {boolean} enabled       - false = Feed wird übersprungen ohne ihn zu löschen
 */

/**
 * @typedef {Object} CategoryStyle
 * @property {string} bg   - Hintergrundfarbe des Kategorie-Chips (CSS-Farbwert)
 * @property {string} text - Textfarbe des Kategorie-Chips (CSS-Farbwert)
 */

/**
 * Zentrale Konfiguration der Discophery App.
 *
 * Alle Einstellungen, URLs, Timeouts und Feature-Flags leben hier.
 * Andere Dateien (feed.js, auth.js, ui.js) lesen nur aus diesem Objekt —
 * sie schreiben nie hinein. Das macht Anpassungen vorhersehbar und sicher.
 *
 * @type {Object}
 * @namespace CONFIG
 */
export const CONFIG = {


  // ═══════════════════════════════════════════════════════════════════════════
  // CORS-PROXY
  // Browser blockieren direkte Anfragen an fremde Domains (CORS-Policy).
  // Der Proxy leitet die Anfrage serverseitig weiter — ohne ihn keine Feeds.
  // ═══════════════════════════════════════════════════════════════════════════

  /**
   * Primärer CORS-Proxy.
   *
   * Antwortformat von allorigins.win:
   *   { contents: "<rss>...</rss>", status: { url: "...", content_type: "..." } }
   *
   * Die URL des gewünschten Feeds wird URL-encoded ans Ende angehängt:
   *   PROXY_PRIMARY + encodeURIComponent(feedUrl)
   *
   * @type {string}
   */
  PROXY_PRIMARY: 'https://api.allorigins.win/raw?url=',

  /**
   * Fallback-Proxy falls der primäre Proxy nicht antwortet.
   *
   * Antwortformat von cors.eu.org: direkt der RSS-Text (kein JSON-Wrapper).
   * URL wird URL-encoded an die Basis-URL angehängt:
   *   PROXY_FALLBACK + encodeURIComponent(feedUrl)
   *
   * @type {string}
   */
  PROXY_FALLBACK: 'https://cors.eu.org/',

  // ═══════════════════════════════════════════════════════════════════════════
  // TIMING & PERFORMANCE
  // Wann wird geladen, wie lange gewartet, wie viel auf einmal?
  // ═══════════════════════════════════════════════════════════════════════════

  /**
   * Automatisches Neuladen aller Feeds alle X Minuten.
   *
   * 0 = kein automatisches Neuladen (nur beim Seitenstart und manuell).
   * 30 Minuten ist sinnvoll — die meisten RSS-Feeds aktualisieren sich nicht öfter.
   *
   * @type {number}
   */
  REFRESH_INTERVAL_MINUTES: 10,

  /**
   * Maximale Wartezeit pro einzelnem Feed-Request in Millisekunden.
   *
   * Nach dieser Zeit gilt der Request als fehlgeschlagen und wird übersprungen —
   * die anderen Feeds werden trotzdem weiter geladen (kein totaler Absturz).
   * 8 Sekunden: großzügig genug für langsame Verbindungen, kurz genug um nicht ewig zu hängen.
   *
   * @type {number}
   */
  FETCH_TIMEOUT_MS: 8000,

  /**
   * Pause zwischen zwei aufeinanderfolgenden Feed-Requests in Millisekunden.
   *
   * Verhindert dass der CORS-Proxy bei vielen Feeds gleichzeitig überlastet wird.
   * Feeds werden sequenziell mit dieser Pause dazwischen geladen.
   * 200ms Pause = bei 13 Feeds ca. 2,6 Sekunden Gesamtverzögerung — akzeptabel.
   *
   * @type {number}
   */
  FETCH_DELAY_BETWEEN_FEEDS_MS: 200,

  /**
   * Standard-Größe für Favicons in Pixeln.
   * @type {number}
   */
  ICON_SIZE_DEFAULT: 24,

  /**
   * Maximale Anzahl Artikel die pro Feed geladen und verarbeitet werden.
   *
   * RSS-Feeds liefern oft 20–50 Einträge. Wir begrenzen auf 15 um die
   * erste Ansicht übersichtlich zu halten und Ladezeit kurz zu halten.
   *
   * @type {number}
   */
  MAX_ARTICLES_PER_FEED: 15,

  /**
   * Maximale Anzahl gespeicherter "weggewischter" Artikel-IDs im localStorage.
   *
   * Älteste Einträge werden entfernt sobald das Limit erreicht ist (FIFO).
   * 500 IDs benötigen ca. 25 KB localStorage — weit unter dem Browser-Limit (5–10 MB).
   *
   * @type {number}
   */
  MAX_DISMISSED_STORED: 500,

  /**
   * Maximale Zeichenanzahl für den Beschreibungstext auf einer Card.
   *
   * Längere Texte werden abgeschnitten und mit "…" abgeschlossen.
   * 200 Zeichen passen gut in eine Card ohne dass sie zu groß wird.
   *
   * @type {number}
   */
  DESCRIPTION_MAX_LENGTH: 200,

  // ═══════════════════════════════════════════════════════════════════════════
  // STORAGE KEYS
  // Eindeutige Schlüsselnamen für localStorage.
  // Der "discophery_"-Präfix verhindert Konflikte mit anderen Apps im Browser.
  // ═══════════════════════════════════════════════════════════════════════════

  /**
   * Alle localStorage-Schlüsselnamen an einem Ort.
   *
   * Warum nicht direkt die Strings verwenden?
   * → Tippfehler in einem Key würden still zu Bugs führen.
   *   Mit diesem Objekt wirft der Browser sofort einen Fehler wenn ein Key fehlt.
   *
   * @type {Object.<string, string>}
   */
  STORAGE_KEYS: {
    /** Array von Source-IDs deren Artikel nie angezeigt werden sollen */
    BLOCKED_SOURCES:  'discophery_blocked_sources',
    /** Array von Strings — Artikel die einen dieser Begriffe im Titel haben werden ausgeblendet */
    BLOCKED_KEYWORDS: 'discophery_blocked_keywords',
    /** Array von Artikel-IDs die der User weggewischt hat */
    DISMISSED:        'discophery_dismissed',
    /** Objekt mit persistierten User-Einstellungen */
    SETTINGS:         'discophery_settings',
    /** Unix-Timestamp des letzten erfolgreichen Refresh */
    LAST_REFRESH:     'discophery_last_refresh',
    /** Array von Feed-IDs die der User aktiviert hat (aus FEED_CATALOGUE in feeds.js) */
    ACTIVE_FEEDS:     'discophery_active_feeds',
    /** Array von selbst hinzugefügten Feed-Objekten {id,name,url,category,language} */
    CUSTOM_FEEDS:        'discophery_custom_feeds',
    /** Zahl in Minuten: Auto-Refresh-Intervall (0 = deaktiviert) */
    REFRESH_INTERVAL:    'discophery_refresh_interval',
    /** 'light' | 'dark' | nicht vorhanden = automatisch */
    THEME:               'discophery_theme',
    /** 'true' | 'false' — überschreibt CONFIG.AUTH_REQUIRED wenn gesetzt */
    AUTH_ENABLED:        'discophery_auth_enabled',
    /** 'date-desc' | 'date-asc' — Sortierreihenfolge der Artikel */
    SORT_ORDER:          'discophery_sort_order',
    /** Zahl: Favicon-Größe in Pixeln */
    FAVICON_SIZE:        'discophery_favicon_size',
    /** 'true' | 'false' — Paywall-Artikel ausblenden */
    HIDE_PAYWALL:        'discophery_hide_paywall',
    /** Array von Feed-IDs aus dem Katalog, die der User schon einmal "gesehen" hat
     *  (für Auto-Aktivierung neu hinzugefügter enabled:true-Feeds). */
    SEEN_CATALOGUE_IDS:  'discophery_seen_catalogue_ids',

    // ── Rezepte ──────────────────────────────────────────────────────────────
    /** Objekt { Rezept-ID: [Schritt-Index, ...] } — abgehakte Kochschritte */
    RECIPE_STEPS:        'discophery_recipe_steps',
    /** Objekt { Rezept-ID: Indizes } — abgehakte Zutaten */
    RECIPE_INGREDIENTS:  'discophery_recipe_ingredients',
    /** Objekt { Rezept-ID: Portionenzahl } — vom User gewählte Portionen */
    RECIPE_SERVINGS:     'discophery_recipe_servings',
    /** Objekt { date: 'JJJJ-MM-TT', id: Rezept-ID } — Rezept des Tages */
    RECIPE_DAILY:        'discophery_recipe_daily',
    /** Objekt { collection, region, sort } — zuletzt gewählte Filter der Rezeptliste */
    RECIPE_FILTER:       'discophery_recipe_filter',
    /** 'on' | 'off' — Beilagen im Rezeptdetail anzeigen */
    RECIPE_SIDES:        'discophery_recipe_sides',
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // KATEGORIE-FARBEN
  // Farbcodierung für Filter-Chips und Card-Labels.
  // Alle Farben sind gedämpft und funktionieren in Light UND Dark Mode.
  // ═══════════════════════════════════════════════════════════════════════════

  /**
   * Visuelle Stile pro Kategorie.
   *
   * bg:   Hintergrundfarbe des Kategorie-Labels
   * text: Schriftfarbe des Kategorie-Labels
   *
   * Bewusst dunkle Hintergründe gewählt — sie funktionieren auf hellen UND
   * dunklen Card-Hintergründen. ui.js setzt diese als CSS Custom Properties
   * direkt auf das Card-Element (--cat-bg, --cat-text).
   *
   * @type {Object.<string, CategoryStyle>}
   */
  CATEGORIES: {
    tech:          { bg: '#1a3a5c', text: '#7eb8f7' },  // Blau        — Technologie & IT
    web:           { bg: '#0d2b40', text: '#4fc3f7' },  // Cyan        — Web & Entwicklung
    android:       { bg: '#1a3d2b', text: '#6fcf97' },  // Grün        — Android
    mobile:        { bg: '#2d2a1e', text: '#f2c94c' },  // Bernstein   — Mobile
    gadgets:       { bg: '#1e2d3d', text: '#56ccf2' },  // Hellblau    — Hardware & Gadgets
    maker:         { bg: '#1a2d1a', text: '#a8d5a2' },  // Hellgrün    — DIY & Maker
    politik:       { bg: '#3d1a1a', text: '#eb5757' },  // Rot         — Politik
    wirtschaft:    { bg: '#3d2a0d', text: '#f2ae4a' },  // Gold        — Wirtschaft
    news:          { bg: '#252525', text: '#bdbdbd' },  // Grau        — Nachrichten
    lokal:         { bg: '#1a2d3d', text: '#7eb8d4' },  // Stahlblau   — Lokalnachrichten
    wissenschaft:  { bg: '#1e1a3d', text: '#a78bfa' },  // Indigo      — Wissenschaft
    weltraum:      { bg: '#0d0d2b', text: '#818cf8' },  // Dunkelblau  — Weltraum & Space
    gaming:        { bg: '#2d1a3d', text: '#c084fc' },  // Violett     — Gaming
    film:          { bg: '#3d1a2a', text: '#f472b6' },  // Magenta     — Film & Serien
    musik:         { bg: '#3d1a2d', text: '#eb5aae' },  // Pink        — Musik & Audio
    design:        { bg: '#2d1a1e', text: '#f2994a' },  // Orange      — Design & Kreatives
    fotografie:    { bg: '#2a1e0d', text: '#fbbf24' },  // Amber       — Fotografie
    auto:          { bg: '#1a1a1a', text: '#94a3b8' },  // Silber      — Automobil
    umwelt:        { bg: '#0d2b0d', text: '#4ade80' },  // Waldgrün    — Umwelt & Klima
    kultur:        { bg: '#2d1a3d', text: '#9b51e0' },  // Lila        — Kultur
    sport:         { bg: '#1a3a1a', text: '#27ae60' },  // Dunkelgrün  — Sport
    fashion:       { bg: '#3d1a2d', text: '#f9a8d4' },  // Rosa        — Mode & Fashion
    lifestyle:     { bg: '#2d1e1a', text: '#fdba74' },  // Pfirsich    — Lifestyle & Living
    magazine:      { bg: '#1a1e3d', text: '#93c5fd' },  // Hellindigo  — Magazine & Kultur
    reise:         { bg: '#0d2b2b', text: '#34d399' },  // Türkis      — Reisen & Urlaub
    recht:         { bg: '#2b1a0d', text: '#fcd34d' },  // Dunkelgelb  — Recht & Justiz
    streaming:     { bg: '#0a1f2e', text: '#00a8e1' },  // Amazon-Teal — Streaming-Dienste
    mac:           { bg: '#1c1e21', text: '#c8cdd4' },  // Silber      — Apple & Mac
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // FEED-KATALOG
  // Der komplette Feed-Katalog lebt in feeds.js (FEED_CATALOGUE).
  // Welche Feeds aktiv sind wird vom User über den Feed-Manager gewählt
  // und in localStorage (STORAGE_KEYS.ACTIVE_FEEDS) gespeichert.
  // feed-manager.js stellt getActiveFeeds() bereit.
  // ═══════════════════════════════════════════════════════════════════════════

  // Hinweis: Kein FEEDS-Array mehr hier — der Katalog lebt in feeds.js

  // ═══════════════════════════════════════════════════════════════════════════
  // RECHTLICHES
  // URLs zu Datenschutzerklärung und Nutzungsbedingungen.
  // Google OAuth verlangt diese Links auf dem Login-Screen.
  // ═══════════════════════════════════════════════════════════════════════════

  /**
   * URL zur Datenschutzerklärung — Pflicht für Google OAuth.
   * @type {string}
   */
  PRIVACY_POLICY_URL: 'https://mazer666.github.io/discophery/docs/privacy-policy.md',

  /**
   * URL zu den Nutzungsbedingungen.
   * @type {string}
   */
  TERMS_OF_USE_URL: 'https://mazer666.github.io/discophery/docs/terms-of-use.md',

};

// Kein ES-Module-Export — CONFIG ist ein globales Objekt das über ein
// normales <script src="config.js">-Tag in index.html geladen wird.
// Alle anderen Dateien (feed.js, auth.js etc.) setzen CONFIG voraus.

// --- Auto-generated global exports for Vite migration ---
(window as any).CONFIG = CONFIG;
