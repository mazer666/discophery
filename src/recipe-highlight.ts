/**
 * Hervorhebung von Zutaten in der Zubereitungsanleitung.
 *
 * Die Zutatenliste eines Rezepts liefert die Stichwörter, die in den Schritten
 * vorkommen. Daraus werden Varianten gebildet (ohne Adjektiv, Singular/Plural),
 * damit im Text „Paprika“ auch dann gefunden wird, wenn die Zutat
 * „rote Paprikaschote“ heißt.
 */
import type { RecipeIngredient } from './types';

/** Ein Abschnitt eines Textes: hervorgehoben oder normal. */
export interface HighlightSegment {
  text: string;
  highlight: boolean;
}

/** Adjektive, die im Rezeptnamen vor dem eigentlichen Zutaten stehen. */
const LEADING_WORDS = new Set([
  'abgewaschene', 'feine', 'feiner', 'frisch', 'frische', 'frisches', 'gefrorene',
  'geräucherte', 'geräuchertes', 'geschnittene', 'getrocknete', 'grüne', 'grüner',
  'grob', 'grobe', 'große', 'großer', 'kleine', 'kleiner', 'klein', 'mageres',
  'milde', 'roh', 'roher', 'rote', 'roter', 'süße', 'süßer', 'weiße', 'weißer',
  'zart', 'zarte',
]);

/** Kürzungen, die im Text vorkommen können. */
const SHORT_FORMS: Record<string, string> = {
  kartoffelmehl: 'mehl',
  speisestärke: 'stärke',
  frischkäse: 'käse',
  rindfleisch: 'rind',
  schweinefleisch: 'schwein',
  hähnchenbrust: 'hähnchen',
  hähnchenschenkel: 'hähnchen',
  knoblauchzehen: 'knoblauch',
  zwiebeln: 'zwiebel',
  möhren: 'möhre',
  karotten: 'karotte',
  tomaten: 'tomate',
  kartoffeln: 'kartoffel',
  eier: 'ei',
  bohnen: 'bohne',
  erbsen: 'erbse',
  kichererbsen: 'kichererbse',
};

/** Die Suchbegriffe eines einzelnen Zutats. */
export function termsForIngredient(ingredient: RecipeIngredient): string[] {
  const terms: string[] = [];
  const raw = (ingredient.item || '').split('(')[0].trim();
  if (!raw) return terms;
  const words = raw.split(/\s+/).filter(Boolean);
  if (words.length === 0) return terms;

  const candidates: string[] = [raw];
  // Führende Adjektive entfernen, wenn danach ein echtes Wort übrig bleibt.
  let index = 0;
  while (index < words.length - 1 && LEADING_WORDS.has(words[index].toLowerCase())) index += 1;
  if (index > 0) candidates.push(words.slice(index).join(' '));

  for (const candidate of candidates) {
    const clean = candidate.trim();
    if (clean.length < 3) continue;
    terms.push(clean);
    const lastWord = clean.split(/\s+/).pop() || clean;
    if (lastWord.length >= 4 && lastWord !== clean) terms.push(lastWord);
    // Singular/Plural angleichen.
    if (lastWord.length >= 5 && lastWord.endsWith('n')) terms.push(lastWord.slice(0, -1));
    const short = SHORT_FORMS[lastWord.toLowerCase()];
    if (short) terms.push(short);
  }
  return terms;
}

/** Baut die Stichwörter einer Zutatenliste. */
export function ingredientTerms(ingredients: RecipeIngredient[]): string[] {
  const terms = new Set<string>();
  for (const ingredient of ingredients) {
    for (const term of termsForIngredient(ingredient)) terms.add(term);
  }
  return Array.from(terms).sort((a, b) => b.length - a.length);
}

/**
 * Der genaueste Begriff je Zutat – meist der volle Name.
 * Die Menge wird bevorzugt dort angezeigt, wo dieser Begriff steht.
 */
export function preferredTerms(ingredients: RecipeIngredient[]): string[] {
  return ingredients.map((ingredient) => {
    const terms = termsForIngredient(ingredient);
    if (terms.length === 0) return '';
    return terms.slice().sort((a, b) => b.length - a.length)[0].toLowerCase();
  });
}

/**
 * Ordnet jedem Suchbegriff den Index seiner Zutat zu.
 * Damit laesst sich zu einem hervorgehobenen Wort die passende Zutat finden.
 */
export function ingredientTermMap(ingredients: RecipeIngredient[]): Map<string, number> {
  const map = new Map<string, number>();
  ingredients.forEach((ingredient, index) => {
    for (const term of termsForIngredient(ingredient)) {
      const key = term.toLowerCase();
      if (!map.has(key)) map.set(key, index);
    }
  });
  return map;
}

/** Sucht alle Vorkommen der Stichwörter im Text (Gross-/Kleinschreibung egal). */
export function splitHighlights(text: string, terms: string[]): HighlightSegment[] {
  if (!text || terms.length === 0) return [{ text: text || '', highlight: false }];
  const escaped = terms.map((term) => term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const pattern = new RegExp(
    '(^|[^\\p{L}])(' + escaped.join('|') + ')(?![\\p{L}])',
    'giu',
  );

  const segments: HighlightSegment[] = [];
  let last = 0;
  let match = pattern.exec(text);
  while (match) {
    const start = match.index + match[1].length;
    const end = start + match[2].length;
    if (start > last) segments.push({ text: text.slice(last, start), highlight: false });
    segments.push({ text: text.slice(start, end), highlight: true });
    last = end;
    match = pattern.exec(text);
  }
  if (last < text.length) segments.push({ text: text.slice(last), highlight: false });
  return segments.length > 0 ? segments : [{ text, highlight: false }];
}
