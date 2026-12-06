/**
 * @fileoverview Discophery — Rezepte: Datenhaltung, Zustand und reine Hilfsfunktionen.
 *
 * Alle Funktionen hier sind bewusst ohne DOM-Zugriff, damit sie testbar bleiben.
 * Der Zustand (abgehakte Schritte, Portionen, Tagesrezept) liegt im localStorage.
 */

import { CONFIG } from './config';
import type {
  Recipe,
  RecipeCollection,
  RecipeData,
  RecipeFilter,
  RecipeIngredient,
  RecipeSort,
  RecipeTagMode,
} from './types';

// ── Konstanten ───────────────────────────────────────────────────────────────

/** Anzeigenamen der Sammlungen. */
export const COLLECTION_LABELS: Record<RecipeCollection, string> = {
  einzelrezepte: 'Einzelrezepte',
  europa: 'Europa',
  asien: 'Asien',
  afrika: 'Afrika',
  'naher-osten': 'Naher Osten',
  lateinamerika: 'Lateinamerika',
  nordamerika: 'Nordamerika',
  australien: 'Australien',
  klassiker: 'Klassiker',
  'us-klassiker': 'US-Klassiker',
};

/** Reihenfolge der Sammlungen in der Liste. */
export const COLLECTION_ORDER: RecipeCollection[] = [
  'einzelrezepte',
  'europa',
  'asien',
  'afrika',
  'naher-osten',
  'lateinamerika',
  'nordamerika',
  'australien',
  'klassiker',
  'us-klassiker',
];

/** Reihenfolge der Sonderkategorien in der Filterleiste. */
export const TAG_ORDER: string[] = [
  'vegetarisch', 'vegan', 'suppe', 'curry', 'ein-topf', 'beilage', 'zubehör',
  'dessert', 'frühstück', 'snack', 'sauce', 'dip', 'backen', 'blechgericht', 'grill',
  'airfryer', 'slow-cooker', 'mikrowelle', 'pfanne', 'low-carb', 'protein',
  'gemüse', 'huhn', 'vorrat', 'fermentiert', 'schnell', 'sandwich', 'glas',
  'smoothie', 'rock-cook', 'chinesisch',
];

/** Anzeigenamen der Sonderkategorien. */
export const TAG_LABELS: Record<string, string> = {
  vegetarisch: 'Vegetarisch',
  vegan: 'Vegan',
  suppe: 'Suppe',
  curry: 'Curry',
  'ein-topf': 'Ein Topf',
  beilage: 'Beilage',
  zubehör: 'Zubehör',
  dessert: 'Dessert',
  frühstück: 'Frühstück',
  snack: 'Snack',
  sauce: 'Sauce',
  dip: 'Dip',
  backen: 'Backen',
  blechgericht: 'Blechgericht',
  grill: 'Grill',
  airfryer: 'Airfryer',
  'slow-cooker': 'Slow Cooker',
  mikrowelle: 'Mikrowelle',
  pfanne: 'Pfanne',
  'low-carb': 'Low Carb',
  protein: 'Protein',
  gemüse: 'Gemüse',
  huhn: 'Huhn',
  vorrat: 'Vorrat',
  fermentiert: 'Fermentiert',
  schnell: 'Schnell',
  sandwich: 'Sandwich',
  glas: 'Im Glas',
  smoothie: 'Smoothie',
  'rock-cook': 'Rock & Cook',
  'chinesisch': 'Chinesisch',
};

/** Anzeigename einer Sonderkategorie (mit Rückfall auf den Schlüssel). */
export function tagLabel(tag: string): string {
  return TAG_LABELS[tag] || tag;
}
/** Einheiten, die als Gewicht oder Volumen gerundet werden. */
const MEASURE_UNITS = ['g', 'kg', 'ml', 'l', 'cm', 'mm'];

/** Brüche, die in der Küche üblich sind. */
const FRACTIONS: Array<[number, string]> = [
  [0.125, '⅛'],
  [0.25, '¼'],
  [0.3333, '⅓'],
  [0.5, '½'],
  [0.6667, '⅔'],
  [0.75, '¾'],
];

/** Obergrenze für die Portionen-Auswahl. */
export const MAX_SERVINGS = 24;

// ── Laden der Rezeptdaten ────────────────────────────────────────────────────

let cache: RecipeData | null = null;
let pending: Promise<RecipeData> | null = null;

/**
 * Lädt public/data/recipes.json einmalig und merkt sich das Ergebnis.
 * Wirft, wenn die Datei fehlt oder kein gültiges Format hat.
 */
export function loadRecipes(): Promise<RecipeData> {
  if (cache) return Promise.resolve(cache);
  if (pending) return pending;

  const url = import.meta.env.BASE_URL + 'data/recipes.json';
  pending = fetch(url)
    .then((resp) => {
      if (!resp.ok) throw new Error('Rezeptdaten konnten nicht geladen werden (' + resp.status + ')');
      return resp.json();
    })
    .then((data: RecipeData) => {
      if (!data || !Array.isArray(data.recipes) || data.recipes.length === 0) {
        throw new Error('Rezeptdaten haben ein unerwartetes Format');
      }
      cache = data;
      return data;
    })
    .finally(() => {
      pending = null;
    });

  return pending;
}

/** Gibt die bereits geladenen Rezepte zurück oder null. */
export function getCachedRecipes(): Recipe[] | null {
  return cache ? cache.recipes : null;
}

/** Bild-URL eines Rezepts. */
export function imageUrl(recipe: Recipe): string {
  return import.meta.env.BASE_URL + 'recipes/' + recipe.image;
}

// ── Text- und Zahlenformatierung ─────────────────────────────────────────────

/** Kleinschreibung ohne Diakritika — macht die Suche unabhängig von Umlauten. */
export function normalize(text: string): string {
  return (text || '')
    .toLowerCase()
    .replaceAll('ß', 'ss')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
}

function trimDecimals(value: number, digits: number): string {
  let s = value.toFixed(digits);
  if (s.indexOf('.') !== -1) {
    while (s.endsWith('0')) s = s.slice(0, -1);
    if (s.endsWith('.')) s = s.slice(0, -1);
  }
  return s;
}

/** Formatiert eine Stückzahl mit Brüchen (z. B. 1 ½). */
export function formatCount(value: number): string {
  if (value >= 10) return String(Math.round(value));
  const whole = Math.floor(value + 0.0001);
  const rest = value - whole;
  for (const [num, glyph] of FRACTIONS) {
    if (Math.abs(rest - num) < 0.04) {
      return (whole > 0 ? String(whole) : '') + glyph;
    }
  }
  if (rest < 0.04) return String(whole);
  return trimDecimals(value, 1);
}

/** Formatiert eine Menge passend zur Einheit. */
export function formatAmount(value: number, unit: string): string {
  if (!isFinite(value) || value <= 0) return '';
  if (MEASURE_UNITS.indexOf((unit || '').trim()) !== -1) {
    if (value >= 10) return String(Math.round(value));
    if (value >= 1) return trimDecimals(value, 1);
    return trimDecimals(value, 2);
  }
  return formatCount(value);
}

/** Skaliert eine Menge; null bleibt null. */
export function scaleAmount(amount: number | null, factor: number): number | null {
  if (amount === null || amount === undefined) return null;
  return amount * factor;
}

/** Faktor zwischen gewählter und Basis-Portionenzahl. */
export function servingsFactor(recipe: Recipe, servings: number): number {
  const base = recipe.servings > 0 ? recipe.servings : 1;
  return servings / base;
}

/** Kurzbeschreibung eines Rezepts für Karten: "Region · Kategorie". */
export function describeRecipe(recipe: Recipe): string {
  const parts = [recipe.region];
  if (recipe.category) parts.push(recipe.category);
  return parts.join(' · ');
}

/** Anzahl erledigter Schritte eines Rezepts. */
export function stepProgress(recipe: Recipe, checked: number[]): { done: number; total: number } {
  const total = recipe.steps.length;
  let done = 0;
  for (const idx of checked) {
    if (idx >= 0 && idx < total) done += 1;
  }
  return { done, total };
}

// ── Filtern und Sortieren ────────────────────────────────────────────────────

/** Prüft, ob ein Rezept zur Suchanfrage passt. */
export function matchesQuery(recipe: Recipe, query: string): boolean {
  const q = normalize(query).trim();
  if (!q) return true;
  const haystack = [
    recipe.title,
    recipe.region,
    recipe.category || '',
    COLLECTION_LABELS[recipe.collection],
  ];
  for (const tag of recipe.tags || []) haystack.push(tagLabel(tag));
  for (const ing of recipe.ingredients) haystack.push(ing.item);
  const joined = normalize(haystack.join(' | '));
  return joined.indexOf(q) !== -1;
}

/** Prueft, ob ein Rezept die gewaehlten Sonderkategorien erfuellt. */
export function matchesTags(recipe: Recipe, tags: string[], mode: RecipeTagMode): boolean {
  if (!tags || tags.length === 0) return true;
  const own = recipe.tags || [];
  if (mode === 'all') {
    for (const tag of tags) {
      if (own.indexOf(tag) === -1) return false;
    }
    return true;
  }
  for (const tag of tags) {
    if (own.indexOf(tag) !== -1) return true;
  }
  return false;
}

/** Wendet Suchanfrage, Sammlung, Region und Sonderkategorien an. */
export function filterRecipes(recipes: Recipe[], filter: RecipeFilter): Recipe[] {
  return recipes.filter((r) => {
    if (filter.collection !== 'all' && r.collection !== filter.collection) return false;
    if (filter.region !== 'all' && r.region !== filter.region) return false;
    if (filter.category !== 'all' && (r.category || '') !== filter.category) return false;
    if (!matchesTags(r, filter.tags, filter.tagMode)) return false;
    return matchesQuery(r, filter.query);
  });
}

/** Zaehlt die Rezepte je Sonderkategorie – ohne den Tagfilter selbst. */
export function countTags(recipes: Recipe[], filter: RecipeFilter): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const tag of TAG_ORDER) counts[tag] = 0;
  const base = recipes.filter((r) => {
    if (filter.collection !== 'all' && r.collection !== filter.collection) return false;
    if (filter.region !== 'all' && r.region !== filter.region) return false;
    if (filter.category !== 'all' && (r.category || '') !== filter.category) return false;
    return matchesQuery(r, filter.query);
  });
  for (const r of base) {
    for (const tag of r.tags || []) {
      if (counts[tag] === undefined) counts[tag] = 0;
      counts[tag] += 1;
    }
  }
  return counts;
}

/** Sortiert nach Kategorie (Sammlung → Region → Kategorie → Titel) oder alphabetisch. */
export function sortRecipes(recipes: Recipe[], sort: RecipeSort): Recipe[] {
  const copy = recipes.slice();
  if (sort === 'title') {
    copy.sort((a, b) => a.title.localeCompare(b.title, 'de'));
    return copy;
  }
  copy.sort((a, b) => {
    const ca = COLLECTION_ORDER.indexOf(a.collection);
    const cb = COLLECTION_ORDER.indexOf(b.collection);
    if (ca !== cb) return ca - cb;
    const ra = a.region.localeCompare(b.region, 'de');
    if (ra !== 0) return ra;
    const ka = a.category || '';
    const kb = b.category || '';
    const ka2 = ka.localeCompare(kb, 'de');
    if (ka2 !== 0) return ka2;
    return a.title.localeCompare(b.title, 'de');
  });
  return copy;
}

/** Alle Regionen einer Sammlung, alphabetisch. */
export function regionsFor(recipes: Recipe[], collection: RecipeCollection | 'all'): string[] {
  const set = new Set<string>();
  for (const r of recipes) {
    if (collection !== 'all' && r.collection !== collection) continue;
    set.add(r.region);
  }
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'de'));
}

/**
 * Alle Kategorien einer Sammlung, alphabetisch.
 *
 * Damit lassen sich eigene Kategorien wie 'Burger', 'Tapas' oder
 * 'Beilagen & Saucen' gezielt auswaehlen.
 */
export function categoriesFor(
  recipes: Recipe[],
  collection: RecipeCollection | 'all',
  region: string | 'all',
): string[] {
  const set = new Set<string>();
  for (const r of recipes) {
    if (collection !== 'all' && r.collection !== collection) continue;
    if (region !== 'all' && r.region !== region) continue;
    const category = (r.category || '').trim();
    if (!category) continue;
    set.add(category);
  }
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'de'));
}

// ── localStorage-Zugriff ─────────────────────────────────────────────────────

function readJson<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    return parsed === null || parsed === undefined ? fallback : (parsed as T);
  } catch {
    return fallback;
  }
}

function writeJson(key: string, value: unknown): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Speicher voll oder gesperrt — der Zustand bleibt dann nur für diese Sitzung erhalten.
  }
}

// ── Abgehakte Schritte ───────────────────────────────────────────────────────

type StepMap = Record<string, number[]>;

/** Indizes der abgehakten Schritte eines Rezepts. */
export function getCheckedSteps(recipeId: string): number[] {
  const map = readJson<StepMap>(CONFIG.STORAGE_KEYS.RECIPE_STEPS, {});
  const list = map[recipeId];
  return Array.isArray(list) ? list.filter((n) => typeof n === 'number') : [];
}

/** Setzt die abgehakten Schritte eines Rezepts. */
export function setCheckedSteps(recipeId: string, indices: number[]): void {
  const map = readJson<StepMap>(CONFIG.STORAGE_KEYS.RECIPE_STEPS, {});
  const unique = Array.from(new Set(indices)).sort((a, b) => a - b);
  if (unique.length === 0) {
    delete map[recipeId];
  } else {
    map[recipeId] = unique;
  }
  writeJson(CONFIG.STORAGE_KEYS.RECIPE_STEPS, map);
}

/** Schaltet einen einzelnen Schritt um und gibt den neuen Zustand zurück. */
export function toggleStep(recipeId: string, index: number): number[] {
  const current = getCheckedSteps(recipeId);
  const next = current.indexOf(index) === -1
    ? current.concat([index])
    : current.filter((n) => n !== index);
  setCheckedSteps(recipeId, next);
  return next;
}

/** Zählt, wie viele Rezepte mindestens einen abgehakten Schritt haben. */
export function countRecipesInProgress(recipes: Recipe[]): number {
  const map = readJson<StepMap>(CONFIG.STORAGE_KEYS.RECIPE_STEPS, {});
  let count = 0;
  for (const r of recipes) {
    const list = map[r.id];
    if (Array.isArray(list) && list.length > 0) count += 1;
  }
  return count;
}

// ── Abgehakte Zutaten ───────────────────────────────────────────────────────

type IngredientMap = Record<string, number[]>;

/** Indizes der abgehakten Zutaten eines Rezepts. */
export function getCheckedIngredients(recipeId: string): number[] {
  const map = readJson<IngredientMap>(CONFIG.STORAGE_KEYS.RECIPE_INGREDIENTS, {});
  const list = map[recipeId];
  return Array.isArray(list) ? list.filter((n) => typeof n === 'number') : [];
}

/** Setzt die abgehakten Zutaten eines Rezepts. */
export function setCheckedIngredients(recipeId: string, indices: number[]): void {
  const map = readJson<IngredientMap>(CONFIG.STORAGE_KEYS.RECIPE_INGREDIENTS, {});
  const unique = Array.from(new Set(indices)).sort((a, b) => a - b);
  if (unique.length === 0) {
    delete map[recipeId];
  } else {
    map[recipeId] = unique;
  }
  writeJson(CONFIG.STORAGE_KEYS.RECIPE_INGREDIENTS, map);
}

/** Schaltet eine einzelne Zutat um und gibt den neuen Zustand zurück. */
export function toggleIngredient(recipeId: string, index: number): number[] {
  const current = getCheckedIngredients(recipeId);
  const next = current.indexOf(index) === -1
    ? current.concat([index])
    : current.filter((n) => n !== index);
  setCheckedIngredients(recipeId, next);
  return next;
}

/** Fortschritt der abgehakten Zutaten eines Rezepts. */
export function ingredientProgress(recipe: Recipe, checked: number[]): { done: number; total: number } {
  const total = recipe.ingredients.length;
  const valid = checked.filter((n) => n >= 0 && n < total);
  return { done: valid.length, total: total };
}

// ── Portionen ────────────────────────────────────────────────────────────────

type ServingsMap = Record<string, number>;

/** Gewählte Portionenzahl eines Rezepts (Standard: Basisportionen). */
export function getServings(recipe: Recipe): number {
  const map = readJson<ServingsMap>(CONFIG.STORAGE_KEYS.RECIPE_SERVINGS, {});
  const stored = map[recipe.id];
  if (typeof stored === 'number' && stored >= 1 && stored <= MAX_SERVINGS) return stored;
  return recipe.servings;
}

/** Speichert die gewählte Portionenzahl; 0 setzt auf den Standard zurück. */
export function setServings(recipeId: string, servings: number): void {
  const map = readJson<ServingsMap>(CONFIG.STORAGE_KEYS.RECIPE_SERVINGS, {});
  if (servings < 1) {
    delete map[recipeId];
  } else {
    map[recipeId] = Math.min(MAX_SERVINGS, Math.round(servings));
  }
  writeJson(CONFIG.STORAGE_KEYS.RECIPE_SERVINGS, map);
}

// ── Tagesrezept ──────────────────────────────────────────────────────────────

interface DailyState {
  date: string;
  id: string;
}

/** Datumsschlüssel im Format JJJJ-MM-TT (lokale Zeitzone). */
export function dateKey(now: Date = new Date()): string {
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  const d = String(now.getDate()).padStart(2, '0');
  return y + '-' + m + '-' + d;
}

function hashString(text: string): number {
  let h = 2166136261;
  for (let i = 0; i < text.length; i += 1) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

/** Deterministischer Index für ein Datum — gleiches Datum, gleiches Rezept. */
export function dailyIndex(key: string, total: number): number {
  if (total <= 0) return 0;
  return hashString('discophery-' + key) % total;
}

/**
 * Kandidaten für das Tagesrezept.
 *
 * Nur Gerichte, die für sich eine Mahlzeit ergeben: Desserts wie Torten oder
 * Kuchen fallen heraus, weil sie als Tagesvorschlag kein Essen sind.
 */
export function dailyCandidates(recipes: Recipe[]): Recipe[] {
  // Desserts und Zubehör (Beilagen, Saucen, Salate) sind kein Tagesessen.
  const meals = recipes.filter((r) => {
    const tags = r.tags || [];
    return tags.indexOf('dessert') === -1 && tags.indexOf('zubehör') === -1;
  });
  return meals.length > 0 ? meals : recipes;
}

/** Rezept des Tages: gespeicherte Auswahl von heute, sonst deterministisch. */
export function getDailyRecipe(recipes: Recipe[], now: Date = new Date()): Recipe | null {
  if (recipes.length === 0) return null;
  const key = dateKey(now);
  const pool = dailyCandidates(recipes);
  const state = readJson<DailyState | null>(CONFIG.STORAGE_KEYS.RECIPE_DAILY, null);
  if (state && state.date === key) {
    const found = pool.find((r) => r.id === state.id);
    if (found) return found;
  }
  const recipe = pool[dailyIndex(key, pool.length)];
  writeJson(CONFIG.STORAGE_KEYS.RECIPE_DAILY, { date: key, id: recipe.id });
  return recipe;
}

/** Würfelt ein anderes Rezept für heute aus. */
export function rerollDaily(recipes: Recipe[], now: Date = new Date()): Recipe | null {
  if (recipes.length === 0) return null;
  const pool = dailyCandidates(recipes);
  const current = getDailyRecipe(recipes, now);
  let pick = pool[Math.floor(Math.random() * pool.length)];
  if (pool.length > 1) {
    let guard = 0;
    while (current && pick.id === current.id && guard < 20) {
      pick = pool[Math.floor(Math.random() * pool.length)];
      guard += 1;
    }
  }
  writeJson(CONFIG.STORAGE_KEYS.RECIPE_DAILY, { date: dateKey(now), id: pick.id });
  return pick;
}

// ── Zutaten-Darstellung ──────────────────────────────────────────────────────

/** Text einer Zutatenzeile inklusive Menge, Einheit und Notiz. */
export function ingredientText(ing: RecipeIngredient, factor: number): string {
  const scaled = scaleAmount(ing.amount, factor);
  const parts: string[] = [];
  if (scaled !== null) {
    const amount = formatAmount(scaled, ing.unit);
    if (amount) parts.push(amount);
    if (ing.unit) parts.push(ing.unit);
  }
  parts.push(ing.item);
  return parts.join(' ');
}
