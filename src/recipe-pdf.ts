/**
 * Erzeugt aus einem Rezept ein optisch ansprechendes PDF (A4) – vollständig im Browser.
 *
 * Die PDF-Erzeugung läuft komplett clientseitig: pdf-lib baut die Datei, die
 * eingebetteten Schriften (Noto Sans, SIL OFL) sorgen dafür, dass Umlaute und
 * Sonderzeichen wie ł, ą, ő oder ż korrekt erscheinen. Text bleibt Vektor und
 * damit scharf und auswählbar.
 *
 * Das Modul wird bewusst erst bei Bedarf geladen (dynamischer Import), damit
 * pdf-lib nicht im Haupt-Bundle der App landet.
 */
import { PDFDocument, PDFString, rgb } from 'pdf-lib';
import type { PDFFont, PDFPage } from 'pdf-lib';
import fontkit from '@pdf-lib/fontkit';
import regularUrl from './assets/fonts/NotoSans-Regular.ttf?url';
import boldUrl from './assets/fonts/NotoSans-Bold.ttf?url';
import { formatAmount, ingredientText, scaleAmount, servingsFactor } from './recipes';
import { ingredientTermMap, ingredientTerms, preferredTerms, splitHighlights } from './recipe-highlight';
import { sideItems, sidesEnabled } from './recipe-sides';
import type { Recipe } from './types';

/** Ein Textstück im PDF: hervorgehoben oder normal. */
interface PdfSegment {
  text: string;
  highlight: boolean;
}

/** A4 in PostScript-Punkten. */
const PAGE_W = 595.28;
const PAGE_H = 841.89;
/** Seitenrand in Punkten (≈ 16 mm). */
const MARGIN = 46;
/** Nutzbare Breite. */
const CONTENT_W = PAGE_W - MARGIN * 2;
/** Platz für die Fußzeile. */
const FOOTER_H = 46;
/** Zeilenhöhe für Fließtext. */
const LINE_H = 14;

/** Farben – angeglichen an die App (Akzentblau, Apple-Töne). */
const COLOR_TEXT = rgb(0.11, 0.11, 0.12);
const COLOR_MUTED = rgb(0.43, 0.43, 0.45);
const COLOR_FAINT = rgb(0.68, 0.68, 0.7);
const COLOR_ACCENT = rgb(0, 0.443, 0.89);
const COLOR_LINE = rgb(0.87, 0.87, 0.89);
const COLOR_TIP_BG = rgb(0.93, 0.95, 0.99);
const COLOR_STEP_BG = rgb(0.9, 0.93, 0.99);

/** Seitenverhältnis des Fotos (Beschneidung und Layout verwenden denselben Wert). */
const PHOTO_ASPECT = 1.45;

// Die Schriftdateien werden nur einmal geladen. Wichtig: zwischengespeichert
// werden die Bytes, nicht die PDF-Objekte – Schriftobjekte gehören immer zu genau
// einem Dokument und dürfen nicht in ein zweites PDF übernommen werden.
let fontBytesCache: { regular: Uint8Array; bold: Uint8Array } | null = null;

/** Lädt die Schriftdateien (einmalig) und bettet sie in das aktuelle PDF ein. */
async function loadFonts(doc: PDFDocument): Promise<{ regular: PDFFont; bold: PDFFont }> {
  if (!fontBytesCache) {
    const [regular, bold] = await Promise.all([
      fetch(regularUrl).then((res) => res.arrayBuffer()),
      fetch(boldUrl).then((res) => res.arrayBuffer()),
    ]);
    fontBytesCache = { regular: new Uint8Array(regular), bold: new Uint8Array(bold) };
  }
  doc.registerFontkit(fontkit);
  return {
    regular: await doc.embedFont(fontBytesCache.regular.slice(), { subset: true }),
    bold: await doc.embedFont(fontBytesCache.bold.slice(), { subset: true }),
  };
}

/** Teilt einen Text so in Zeilen, dass jede Zeile höchstens maxWidth breit ist. */
function wrapText(text: string, font: PDFFont, size: number, maxWidth: number): string[] {
  const lines: string[] = [];
  for (const paragraph of text.split('\n')) {
    const words = paragraph.split(/\s+/).filter((word) => word.length > 0);
    if (words.length === 0) {
      lines.push('');
      continue;
    }
    let current = '';
    for (const word of words) {
      const candidate = current ? current + ' ' + word : word;
      if (font.widthOfTextAtSize(candidate, size) <= maxWidth) {
        current = candidate;
        continue;
      }
      if (current) lines.push(current);
      // Ein einzelnes Wort ist zu breit: harte Umbrüche einfügen.
      if (font.widthOfTextAtSize(word, size) > maxWidth) {
        let chunk = '';
        for (const char of word) {
          if (font.widthOfTextAtSize(chunk + char, size) > maxWidth && chunk) {
            lines.push(chunk);
            chunk = char;
          } else {
            chunk += char;
          }
        }
        current = chunk;
      } else {
        current = word;
      }
    }
    if (current) lines.push(current);
  }
  return lines;
}

/** SVG-Pfad für ein Rechteck mit abgerundeten Ecken (pdf-lib dreht die y-Achse). */
function roundedRectPath(width: number, height: number, radius: number): string {
  const r = Math.min(radius, width / 2, height / 2);
  return [
    'M ' + r + ' 0',
    'H ' + (width - r),
    'A ' + r + ' ' + r + ' 0 0 1 ' + width + ' ' + r,
    'V ' + (height - r),
    'A ' + r + ' ' + r + ' 0 0 1 ' + (width - r) + ' ' + height,
    'H ' + r,
    'A ' + r + ' ' + r + ' 0 0 1 0 ' + (height - r),
    'V ' + r,
    'A ' + r + ' ' + r + ' 0 0 1 ' + r + ' 0',
    'Z',
  ].join(' ');
}

/** Zerlegt einen Text in Wörter und markiert die Zutaten. */
function tokenize(text: string, terms: string[]): PdfSegment[] {
  const words: PdfSegment[] = [];
  for (const segment of splitHighlights(text, terms)) {
    if (!segment.text) continue;
    const parts = segment.text.split(/(\s+)/);
    for (const part of parts) {
      if (!part) continue;
      if (/^\s+$/.test(part)) {
        if (words.length > 0) words.push({ text: ' ', highlight: false });
        continue;
      }
      words.push({ text: part, highlight: segment.highlight });
    }
  }
  return words;
}

/** Bricht Wörter in Zeilen um, die höchstens maxWidth breit sind. */
function wrapTokens(
  words: PdfSegment[],
  font: PDFFont,
  size: number,
  maxWidth: number,
): PdfSegment[][] {
  const lines: PdfSegment[][] = [];
  let line: PdfSegment[] = [];
  let width = 0;
  for (const word of words) {
    const wordWidth = font.widthOfTextAtSize(word.text, size);
    if (line.length > 0 && width + wordWidth > maxWidth) {
      lines.push(line);
      line = [];
      width = 0;
      if (word.text === ' ') continue;
    }
    line.push(word);
    width += wordWidth;
  }
  if (line.length > 0) lines.push(line);
  return lines;
}

/** Zeichnet eine Zeile Text an einer Grundlinie. */
function drawText(
  page: PDFPage,
  text: string,
  x: number,
  y: number,
  font: PDFFont,
  size: number,
  color = COLOR_TEXT,
): void {
  if (!text) return;
  page.drawText(text, { x, y, size, font, color });
}

/** Layout-Helfer: kennt die aktuelle Seite und Position, bricht bei Bedarf um. */
class Layout {
  doc: PDFDocument;
  page: PDFPage;
  y: number;
  pages: PDFPage[];

  constructor(doc: PDFDocument, page: PDFPage) {
    this.doc = doc;
    this.page = page;
    this.y = PAGE_H - MARGIN;
    this.pages = [page];
  }

  /** Startet eine neue Seite, falls der Platz nicht reicht. */
  need(space: number): void {
    if (this.y - space >= MARGIN + FOOTER_H) return;
    this.page = this.doc.addPage([PAGE_W, PAGE_H]);
    this.pages.push(this.page);
    this.y = PAGE_H - MARGIN;
  }

  /** Setzt den Textcursor tiefer. */
  move(distance: number): void {
    this.y -= distance;
  }
}

/** Erzeugt die JPEG-Bytes des Rezeptfotos, mittig auf das Zielformat zugeschnitten. */
export async function loadRecipePhoto(url: string): Promise<Uint8Array | null> {
  try {
    const response = await fetch(url);
    if (!response.ok) return null;
    const blob = await response.blob();
    const bitmap = await createImageBitmap(blob);
    const maxWidth = 1400;
    const scale = Math.min(1, maxWidth / bitmap.width);
    const width = Math.round(bitmap.width * scale);
    const height = Math.round(bitmap.height * scale);

    // Auf das Zielseitenverhältnis zuschneiden (mittig).
    const targetHeight = Math.round(width / PHOTO_ASPECT);
    let sx = 0;
    let sy = 0;
    let sw = width;
    let sh = height;
    if (height > targetHeight) {
      sy = Math.round((height - targetHeight) / 2);
      sh = targetHeight;
    } else {
      sw = Math.round(targetHeight * PHOTO_ASPECT);
      sx = Math.round((width - sw) / 2);
    }

    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = targetHeight;
    const ctx = canvas.getContext('2d');
    if (!ctx) return null;
    ctx.drawImage(bitmap, sx, sy, sw, sh, 0, 0, width, targetHeight);
    bitmap.close();

    const out = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.88));
    if (!out) return null;
    return new Uint8Array(await out.arrayBuffer());
  } catch {
    return null;
  }
}

/** Setzt eine klickbare Verknüpfung (URL) auf die Seite. */
function addLinkAnnotation(doc: PDFDocument, page: PDFPage, rect: number[], url: string): void {
  try {
    const context = doc.context;
    const ref = context.register(
      context.obj({
        Type: 'Annot',
        Subtype: 'Link',
        Rect: rect,
        Border: [0, 0, 0],
        A: { Type: 'Action', S: 'URI', URI: PDFString.of(url) },
      }),
    );
    const annots = page.node.Annots();
    if (annots) {
      annots.push(ref);
    } else {
      page.node.set(context.obj('Annots'), context.obj([ref]));
    }
  } catch {
    // Ohne klickbaren Link ist das PDF weiterhin gültig.
  }
}

export interface RecipePdfOptions {
  recipe: Recipe;
  /** Gewählte Personenzahl; Mengen werden entsprechend skaliert. */
  servings: number;
  /** Link zur App-Seite des Rezepts. */
  url: string;
  /** JPEG-Bytes des Rezeptfotos (optional). */
  photo?: Uint8Array | null;
  /** Erstellungsdatum für die Metadaten. */
  date?: Date;
}

/** Baut das Rezept-PDF und gibt die fertigen Bytes zurück. */
export async function buildRecipePdf(options: RecipePdfOptions): Promise<Uint8Array> {
  const { recipe, servings, url } = options;
  const doc = await PDFDocument.create();
  const fonts = await loadFonts(doc);
  const layout = new Layout(doc, doc.addPage([PAGE_W, PAGE_H]));

  doc.setTitle(recipe.title);
  doc.setAuthor('Discophery');
  doc.setSubject('Rezept: ' + recipe.title);
  doc.setKeywords(['Rezept', 'Discophery', recipe.category || recipe.region]);
  doc.setCreator('Discophery');
  doc.setProducer('Discophery');
  doc.setCreationDate(options.date || new Date());

  const factor = servingsFactor(recipe, servings);

  // ── Kopf: Titelblock links, Foto rechts – so bleibt Platz für die Inhalte.
  const headerGap = 26;
  const headerLeftWidth = 296;
  const headerRightWidth = CONTENT_W - headerLeftWidth - headerGap;
  const headerRightX = MARGIN + headerLeftWidth + headerGap;
  const headerTop = layout.y;
  let leftY = layout.y;
  let rightY = layout.y;

  layout.page.drawRectangle({
    x: MARGIN,
    y: leftY - 4,
    width: 44,
    height: 4,
    color: COLOR_ACCENT,
  });
  leftY -= 22;

  const titleLines = wrapText(recipe.title, fonts.bold, 21, headerLeftWidth);
  for (const line of titleLines) {
    drawText(layout.page, line, MARGIN, leftY, fonts.bold, 21);
    leftY -= 25;
  }

  const subtitleParts = [recipe.region, recipe.category, servings + ' Portionen'].filter(
    (part) => part && part.length > 0,
  );
  const subtitleLines = wrapText(
    subtitleParts.join('  ·  '),
    fonts.regular,
    10,
    headerLeftWidth,
  );
  for (const line of subtitleLines) {
    drawText(layout.page, line, MARGIN, leftY, fonts.regular, 10, COLOR_MUTED);
    leftY -= 13;
  }
  leftY -= 6;

  // ── Beschreibung
  if (recipe.description) {
    const lines = wrapText(recipe.description, fonts.regular, 11, headerLeftWidth);
    for (const line of lines) {
      drawText(layout.page, line, MARGIN, leftY, fonts.regular, 11, COLOR_MUTED);
      leftY -= 15;
    }
    leftY -= 6;
  }

  // ── Tipp
  if (recipe.tip) {
    const lines = wrapText(recipe.tip, fonts.regular, 10, headerLeftWidth - 28);
    const boxHeight = lines.length * LINE_H + 28;
    const boxTop = leftY;
    layout.page.drawSvgPath(roundedRectPath(headerLeftWidth, boxHeight, 8), {
      x: MARGIN,
      y: boxTop,
      color: COLOR_TIP_BG,
    });
    drawText(layout.page, 'TIPP', MARGIN + 14, boxTop - 16, fonts.bold, 8.5, COLOR_ACCENT);
    let tipY = boxTop - 29;
    for (const line of lines) {
      drawText(layout.page, line, MARGIN + 14, tipY, fonts.regular, 10, COLOR_TEXT);
      tipY -= LINE_H;
    }
    leftY = boxTop - boxHeight;
  }

  // ── Foto rechts
  if (options.photo && options.photo.length > 0) {
    const image = await doc.embedJpg(options.photo);
    const height = headerRightWidth / PHOTO_ASPECT;
    const y = rightY - height;
    layout.page.drawSvgPath(roundedRectPath(headerRightWidth, height, 9), {
      x: headerRightX,
      y: y + height,
      color: rgb(1, 1, 1),
    });
    layout.page.drawImage(image, { x: headerRightX, y, width: headerRightWidth, height });
    rightY = y - 14;
    const caption = 'Foto: KI-generiert';
    drawText(
      layout.page,
      caption,
      headerRightX + headerRightWidth - fonts.regular.widthOfTextAtSize(caption, 8),
      rightY,
      fonts.regular,
      8,
      COLOR_FAINT,
    );
    rightY -= 10;
  }

  layout.y = Math.min(leftY, rightY, headerTop) - 6;
  layout.page.drawLine({
    start: { x: MARGIN, y: layout.y },
    end: { x: PAGE_W - MARGIN, y: layout.y },
    thickness: 0.8,
    color: COLOR_LINE,
  });
  layout.move(16);

  // ── Zutaten in zwei ausgewogenen Spalten
  layout.need(34);
  drawText(layout.page, 'ZUTATEN', MARGIN, layout.y, fonts.bold, 11, COLOR_ACCENT);
  layout.move(20);

  const columnGap = 28;
  const columnWidth = (CONTENT_W - columnGap) / 2;
  const items = recipe.ingredients.map((ingredient) => {
    const lines = wrapText(ingredientText(ingredient, factor), fonts.regular, 10.5, columnWidth - 16);
    return { lines, height: lines.length * LINE_H + 5 };
  });
  const totalHeight = items.reduce((sum, item) => sum + item.height, 0);
  const target = totalHeight / 2;

  let column = 0;
  let blockTop = layout.y;
  let cursor = layout.y;
  let used = 0;
  for (const item of items) {
    if (column === 0 && used > 0 && used + item.height > target) {
      column = 1;
      cursor = blockTop;
      used = 0;
    }
    if (cursor - item.height < MARGIN + FOOTER_H) {
      // Beide Spalten der Seite sind voll: auf der nächsten Seite neu beginnen.
      layout.y = cursor;
      layout.need(item.height + 40);
      column = 0;
      blockTop = layout.y;
      cursor = layout.y;
      used = 0;
    }
    const x = MARGIN + column * (columnWidth + columnGap);
    layout.page.drawCircle({
      x: x + 2.5,
      y: cursor + 3.2,
      size: 2.6,
      color: COLOR_ACCENT,
    });
    let lineY = cursor;
    for (const line of item.lines) {
      drawText(layout.page, line, x + 14, lineY, fonts.regular, 10.5);
      lineY -= LINE_H;
    }
    cursor -= item.height;
    used += item.height;
  }
  layout.y = cursor - 14;

  // ── Zubereitung
  layout.need(34);
  drawText(layout.page, 'ZUBEREITUNG', MARGIN, layout.y, fonts.bold, 11, COLOR_ACCENT);
  layout.move(20);

  const stepTerms = ingredientTerms(recipe.ingredients);
  // Die Menge steht in Klammern hinter dem Zutaten und richtet sich nach der Portionszahl.
  const stepTermMap = ingredientTermMap(recipe.ingredients);
  const stepPreferred = preferredTerms(recipe.ingredients);
  const stepFactor = servingsFactor(recipe, servings);
  const stepAnnotated = new Set<number>();
  recipe.steps.forEach((step, index) => {
    const tokens = tokenize(step.text, stepTerms);
    const lowerStep = step.text.toLowerCase();
    for (let i = 0; i < tokens.length; i += 1) {
      if (!tokens[i].highlight) continue;
      const ingredientIndex = stepTermMap.get(tokens[i].text.toLowerCase());
      if (ingredientIndex === undefined || stepAnnotated.has(ingredientIndex)) continue;
      // Steht der genaue Name der Zutat im Schritt, traegt nur er die Menge.
      const exact = stepPreferred[ingredientIndex];
      if (exact && lowerStep.indexOf(exact) !== -1) {
        const exactWord = exact.split(' ').pop() || exact;
        if (tokens[i].text.toLowerCase() !== exactWord) continue;
      }
      const ingredient = recipe.ingredients[ingredientIndex];
      const scaled = scaleAmount(ingredient.amount, stepFactor);
      if (scaled === null) continue;
      const value = (formatAmount(scaled, ingredient.unit)
        + (ingredient.unit ? ' ' + ingredient.unit : '')).trim();
      if (!value) continue;
      stepAnnotated.add(ingredientIndex);
      tokens.splice(i + 1, 0, { text: ' (' + value + ')', highlight: false });
      i += 1;
    }
    const lines = wrapTokens(tokens, fonts.regular, 10.5, CONTENT_W - 34);
    const blockHeight = lines.length * LINE_H + 8;
    layout.need(blockHeight);
    const top = layout.y;
    layout.page.drawCircle({
      x: MARGIN + 9,
      y: top - 8,
      size: 9,
      color: COLOR_STEP_BG,
    });
    const number = String(index + 1);
    const numberWidth = fonts.bold.widthOfTextAtSize(number, 9);
    drawText(layout.page, number, MARGIN + 9 - numberWidth / 2, top - 11.5, fonts.bold, 9, COLOR_ACCENT);
    let stepY = top;
    for (const line of lines) {
      // Zutaten werden im PDF fett gesetzt.
      let x = MARGIN + 28;
      for (const segment of line) {
        const font = segment.highlight ? fonts.bold : fonts.regular;
        const color = segment.highlight ? COLOR_ACCENT : COLOR_TEXT;
        drawText(layout.page, segment.text, x, stepY, font, 10.5, color);
        x += font.widthOfTextAtSize(segment.text, 10.5);
      }
      stepY -= LINE_H;
    }
    layout.move(blockHeight);
  });

  // ── Beilagen und Saucen (nur wenn der User sie eingeschaltet hat)
  if (sidesEnabled()) {
    const entries = sideItems(recipe);
    if (entries.length > 0) {
      layout.need(34);
      drawText(layout.page, 'BEILAGEN', MARGIN, layout.y, fonts.bold, 11, COLOR_ACCENT);
      layout.move(20);
      for (const entry of entries) {
        const lines = wrapText(entry, fonts.regular, 10.5, CONTENT_W - 34);
        const blockHeight = lines.length * LINE_H + 6;
        layout.need(blockHeight);
        const top = layout.y;
        layout.page.drawCircle({ x: MARGIN + 2.5, y: top + 3.2, size: 2.6, color: COLOR_ACCENT });
        let lineY = top;
        for (const line of lines) {
          drawText(layout.page, line, MARGIN + 14, lineY, fonts.regular, 10.5);
          lineY -= LINE_H;
        }
        layout.move(blockHeight);
      }
    }
  }

  // ── Keine Quellenangabe
  // Weder die internen "Hinweise zur Datenlage" noch die Seitenangabe der
  // Sammlung gehören in ein PDF, das andere bekommen. In der Fußzeile steht
  // nur der Link zur App.

  // ── Fußzeile auf allen Seiten
  const total = layout.pages.length;
  layout.pages.forEach((page, index) => {
    const y = MARGIN + 24;
    page.drawLine({
      start: { x: MARGIN, y: y + 14 },
      end: { x: PAGE_W - MARGIN, y: y + 14 },
      thickness: 0.6,
      color: COLOR_LINE,
    });
    const label = 'Discophery  ·  ' + url;
    drawText(page, label, MARGIN, y, fonts.regular, 8.5, COLOR_ACCENT);
    addLinkAnnotation(
      doc,
      page,
      [MARGIN, y - 2, MARGIN + fonts.regular.widthOfTextAtSize(label, 8.5), y + 10],
      url,
    );
    const pageLabel = 'Seite ' + (index + 1) + ' von ' + total;
    drawText(
      page,
      pageLabel,
      PAGE_W - MARGIN - fonts.regular.widthOfTextAtSize(pageLabel, 8.5),
      y,
      fonts.regular,
      8.5,
      COLOR_FAINT,
    );
  });

  const bytes = await doc.save();
  return bytes;
}
