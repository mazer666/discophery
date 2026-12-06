/**
 * @fileoverview Discophery — Rezepte: Oberfläche.
 *
 * Zuständig für:
 *  - Bereichsumschalter News/Rezepte
 *  - Rezept des Tages mit "Neu würfeln"
 *  - Suche, Sammlungs- und Regionsfilter, Sortierung
 *  - Rezeptkarten und das Detail mit Portionen und abhakbaren Schritten
 *
 * Es wird bewusst kein innerHTML verwendet — alle Knoten entstehen über
 * createElement und textContent.
 */

import { CONFIG } from './config';
import {
  COLLECTION_LABELS,
  COLLECTION_ORDER,
  MAX_SERVINGS,
  TAG_ORDER,
  categoriesFor,
  countTags,
  describeRecipe,
  filterRecipes,
  formatAmount,
  getCheckedSteps,
  getDailyRecipe,
  getServings,
  getCheckedIngredients,
  imageUrl,
  ingredientProgress,
  loadRecipes,
  regionsFor,
  rerollDaily,
  scaleAmount,
  servingsFactor,
  setCheckedIngredients,
  setCheckedSteps,
  setServings,
  sortRecipes,
  stepProgress,
  tagLabel,
  toggleIngredient,
  toggleStep,
} from './recipes';
import { ingredientTermMap, ingredientTerms, preferredTerms, splitHighlights } from './recipe-highlight';
import {
  accessoryByTitle,
  accessoryFor,
  setSidesEnabled,
  sideItems,
  sidesEnabled,
  usedIn,
} from './recipe-sides';
import {
  buildShareText,
  copyToClipboard,
  downloadBytes,
  recipeUrl,
  shareFile,
  shareViaMail,
  shareViaSystem,
  shareViaWhatsApp,
} from './recipe-share';
import type { Recipe, RecipeCollection, RecipeFilter, RecipeSort } from './types';

const VIEW_NEWS = 'news';
const VIEW_RECIPES = 'recipes';
const HASH_RECIPES = 'rezepte';
const HASH_RECIPE_PREFIX = 'rezept/';

let recipes: Recipe[] = [];
let loaded = false;
let loading = false;
let filter: RecipeFilter = {
  query: '',
  collection: 'all',
  region: 'all',
  category: 'all',
  sort: 'category',
  tags: [],
  tagMode: 'any',
};
let activeView: string = VIEW_NEWS;
let openRecipe: Recipe | null = null;
let lastTrigger: HTMLElement | null = null;
let servingsBox: HTMLElement | null = null;
let ingredientsBox: HTMLElement | null = null;
let stepsBox: HTMLElement | null = null;
let stepsActionsBox: HTMLElement | null = null;
let shareMenu: HTMLElement | null = null;
let shareMenuButton: HTMLElement | null = null;
// Verlauf der besuchten Rezepte — damit gibt es einen Weg vorwaerts und zurueck.
let navStack: string[] = [];
// Zubehoer-Rezepte (Beilagen, Saucen, Salate) nach Titel.
let accessories: Map<string, Recipe> = new Map();

// ── DOM-Helfer ───────────────────────────────────────────────────────────────

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className?: string,
  text?: string,
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function clear(node: HTMLElement | null): void {
  if (!node) return;
  while (node.firstChild) node.removeChild(node.firstChild);
}

function byId(id: string): HTMLElement | null {
  return document.getElementById(id);
}

const SVG_NS = 'http://www.w3.org/2000/svg';

/** Icon-Pfade (Material-Formen, 24 × 24, gefüllt mit currentColor). */
const ICON_DOWNLOAD = 'M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z';
const ICON_SHARE =
  'M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92s2.92-1.31 2.92-2.92-1.31-2.92-2.92-2.92z';

/** Erzeugt ein Inline-SVG-Icon – ohne innerHTML, wie im restlichen Modul. */
function icon(path: string): SVGElement {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  svg.classList.add('recipe-action__icon');
  const shape = document.createElementNS(SVG_NS, 'path');
  shape.setAttribute('d', path);
  shape.setAttribute('fill', 'currentColor');
  svg.appendChild(shape);
  return svg;
}

/** "2 Portionen" bzw. "ca. 2 Portionen" bei geschätzter Basis. */
function servingsLabel(recipe: Recipe, servings: number): string {
  const text = servings + (servings === 1 ? ' Portion' : ' Portionen');
  return recipe.servingsEstimated && servings === recipe.servings ? 'ca. ' + text : text;
}

/** Kleine Hinweisbox mit Titel und einer oder mehreren Zeilen. */
function noteBox(title: string, lines: string[]): HTMLElement {
  const box = el('div', 'recipe-note');
  box.appendChild(el('p', 'recipe-note__title', title));
  if (lines.length === 1) {
    box.appendChild(el('p', '', lines[0]));
    return box;
  }
  const list = el('ul', 'recipe-note__list');
  for (const line of lines) list.appendChild(el('li', '', line));
  box.appendChild(list);
  return box;
}

// ── Ansicht wechseln ─────────────────────────────────────────────────────────

function setHash(value: string): void {
  const target = value ? '#' + value : window.location.pathname + window.location.search;
  try {
    history.replaceState(null, '', target);
  } catch {
    // History nicht verfügbar — die Ansicht funktioniert trotzdem.
  }
}

function setView(view: string): void {
  activeView = view;
  const isRecipes = view === VIEW_RECIPES;
  const shell = byId('app-shell');
  const recipesView = byId('recipes-view');
  const tabNews = byId('tab-news');
  const tabRecipes = byId('tab-recipes');

  if (shell) shell.classList.toggle('app-shell--recipes', isRecipes);
  if (recipesView) recipesView.hidden = !isRecipes;
  if (tabNews) tabNews.setAttribute('aria-selected', String(!isRecipes));
  if (tabRecipes) tabRecipes.setAttribute('aria-selected', String(isRecipes));

  if (isRecipes) {
    ensureLoaded();
  } else if (openRecipe) {
    closeDetail();
  }
}

/** Liest den URL-Hash und stellt die passende Ansicht her. */
function applyHash(): void {
  const raw = window.location.hash;
  const hash = raw.charAt(0) === '#' ? raw.slice(1) : raw;

  if (hash === HASH_RECIPES) {
    setView(VIEW_RECIPES);
    return;
  }
  if (hash.indexOf(HASH_RECIPE_PREFIX) === 0) {
    setView(VIEW_RECIPES);
    openRecipeFromHash(hash.slice(HASH_RECIPE_PREFIX.length));
    return;
  }
  setView(VIEW_NEWS);
}

function openRecipeFromHash(id: string): void {
  if (!loaded) return;
  const recipe = recipes.find((r) => r.id === id);
  if (!recipe) return;
  if (openRecipe && openRecipe.id === recipe.id) return;
  openDetail(recipe);
}

// ── Zurueck-Navigation ──────────────────────────────────────────────────────────

/** Blendet den Zurueck-Knopf je nach Verlauf ein oder aus. */
function updateBackButton(): void {
  const back = byId('btn-recipe-back');
  if (!back) return;
  back.hidden = navStack.length === 0;
  const previous = navStack.length > 0
    ? recipes.find((r) => r.id === navStack[navStack.length - 1])
    : null;
  const label = previous ? 'Zurueck zu ' + previous.title : 'Zurueck zum vorherigen Rezept';
  back.setAttribute('aria-label', label);
  back.setAttribute('title', label);
}

/** Springt zum letzten besuchten Rezept zurueck. */
function goBack(): void {
  const id = navStack.pop();
  if (!id) {
    closeDetail();
    return;
  }
  const recipe = recipes.find((r) => r.id === id);
  if (!recipe) {
    updateBackButton();
    return;
  }
  openDetail(recipe, undefined, { keepHistory: true });
}

/** Oeffnet ein Rezept aus der Detailansicht (Beilage oder Hauptgericht). */
function navigateToRecipe(recipe: Recipe): void {
  if (openRecipe && openRecipe.id === recipe.id) return;
  openDetail(recipe);
}

// ── Laden ────────────────────────────────────────────────────────────────────

function ensureLoaded(): void {
  if (loaded || loading) return;
  loading = true;

  const loadingBox = byId('recipes-loading');
  const errorBox = byId('recipes-error');
  const content = byId('recipes-content');
  if (loadingBox) loadingBox.hidden = false;
  if (errorBox) errorBox.hidden = true;
  if (content) content.hidden = true;

  loadRecipes()
    .then((data) => {
      recipes = data.recipes;
      accessories = accessoryByTitle(recipes);
      loaded = true;
      loading = false;
      if (loadingBox) loadingBox.hidden = true;
      if (content) content.hidden = false;
      renderDaily();
      renderChips();
      renderRegionOptions();
      renderCategoryOptions();
      renderTagChips();
      renderGrid();
      const raw = window.location.hash;
      const hash = raw.charAt(0) === '#' ? raw.slice(1) : raw;
      if (hash.indexOf(HASH_RECIPE_PREFIX) === 0) {
        openRecipeFromHash(hash.slice(HASH_RECIPE_PREFIX.length));
      }
    })
    .catch((err) => {
      loading = false;
      if (loadingBox) loadingBox.hidden = true;
      if (errorBox) errorBox.hidden = false;
      console.error('Rezepte konnten nicht geladen werden:', err);
    });
}

// ── Rezept des Tages ─────────────────────────────────────────────────────────

function renderDaily(): void {
  const box = byId('recipe-daily');
  if (!box || recipes.length === 0) return;
  const recipe = getDailyRecipe(recipes);
  if (!recipe) return;
  clear(box);

  const media = el('span', 'recipe-daily__media');
  const img = el('img', 'recipe-daily__img');
  img.src = imageUrl(recipe);
  img.alt = 'Foto zu ' + recipe.title;
  img.decoding = 'async';
  media.appendChild(img);

  const body = el('div', 'recipe-daily__body');
  body.appendChild(el('p', 'recipe-daily__label', 'Rezept des Tages'));

  const heading = el('h2', 'recipe-daily__title', recipe.title);
  heading.id = 'recipe-daily-heading';
  body.appendChild(heading);

  body.appendChild(el(
    'p',
    'recipe-daily__meta',
    describeRecipe(recipe) + ' · ' + servingsLabel(recipe, recipe.servings),
  ));

  const actions = el('div', 'recipe-daily__actions');

  const openBtn = el('button', 'btn btn--primary', 'Rezept öffnen');
  openBtn.type = 'button';
  openBtn.addEventListener('click', () => openDetail(recipe, openBtn));

  const rerollBtn = el('button', 'btn btn--ghost', 'Neu würfeln');
  rerollBtn.type = 'button';
  rerollBtn.addEventListener('click', () => {
    rerollDaily(recipes);
    renderDaily();
  });

  actions.appendChild(openBtn);
  actions.appendChild(rerollBtn);
  body.appendChild(actions);

  box.appendChild(media);
  box.appendChild(body);
}

// ── Filterleiste ─────────────────────────────────────────────────────────────

function renderChips(): void {
  const box = byId('recipe-collection-chips');
  if (!box) return;
  clear(box);

  const entries: Array<[string, string]> = [['all', 'Alle']];
  for (const c of COLLECTION_ORDER) entries.push([c, COLLECTION_LABELS[c]]);

  for (const [value, label] of entries) {
    const chip = el('button', 'recipe-chip', label);
    chip.type = 'button';
    chip.dataset.collection = value;
    chip.setAttribute('aria-pressed', String(filter.collection === value));
    chip.addEventListener('click', () => {
      filter.collection = value as RecipeCollection | 'all';
      filter.region = 'all';
      filter.category = 'all';
      renderChips();
      renderRegionOptions();
      renderCategoryOptions();
      renderTagChips();
      renderGrid();
      persistFilter();
    });
    box.appendChild(chip);
  }
}

/** Filterleiste der Sonderkategorien mit Trefferzahlen. */
function renderTagChips(): void {
  const box = byId('recipe-tag-chips');
  const modeButton = byId('recipe-tag-mode');
  if (!box) return;
  clear(box);

  const counts = countTags(recipes, filter);
  for (const tag of TAG_ORDER) {
    const total = counts[tag] || 0;
    if (total === 0 && filter.tags.indexOf(tag) === -1) continue;
    const chip = el('button', 'recipe-chip recipe-chip--tag');
    chip.type = 'button';
    chip.dataset.tag = tag;
    chip.setAttribute('aria-pressed', String(filter.tags.indexOf(tag) !== -1));
    chip.appendChild(el('span', 'recipe-chip__label', tagLabel(tag)));
    chip.appendChild(el('span', 'recipe-chip__count', String(total)));
    chip.addEventListener('click', () => {
      const index = filter.tags.indexOf(tag);
      if (index === -1) filter.tags.push(tag);
      else filter.tags.splice(index, 1);
      renderTagChips();
      renderGrid();
      persistFilter();
    });
    box.appendChild(chip);
  }

  if (modeButton) {
    modeButton.textContent = filter.tagMode === 'all' ? 'Alle Tags' : 'Beliebig';
    modeButton.setAttribute('aria-pressed', String(filter.tagMode === 'all'));
  }
}
function renderRegionOptions(): void {
  const select = byId('recipe-region') as HTMLSelectElement | null;
  if (!select) return;
  const regions = regionsFor(recipes, filter.collection);
  if (filter.region !== 'all' && regions.indexOf(filter.region) === -1) {
    filter.region = 'all';
  }
  clear(select);

  const all = el('option', '', 'Alle Regionen');
  all.value = 'all';
  select.appendChild(all);
  for (const region of regions) {
    const option = el('option', '', region);
    option.value = region;
    select.appendChild(option);
  }
  select.value = filter.region;
}

/**
 * Fuellt die Kategorie-Auswahl (Burger, Tapas, Fingerfood, ...).
 * Die Liste richtet sich nach Sammlung und Region.
 */
function renderCategoryOptions(): void {
  const select = byId('recipe-category') as HTMLSelectElement | null;
  if (!select) return;
  const categories = categoriesFor(recipes, filter.collection, filter.region);
  if (filter.category !== 'all' && categories.indexOf(filter.category) === -1) {
    filter.category = 'all';
  }
  clear(select);

  const all = el('option', '', 'Alle Kategorien');
  all.value = 'all';
  select.appendChild(all);
  for (const category of categories) {
    const option = el('option', '', category);
    option.value = category;
    select.appendChild(option);
  }
  select.value = filter.category;
}

function persistFilter(): void {
  try {
    localStorage.setItem(CONFIG.STORAGE_KEYS.RECIPE_FILTER, JSON.stringify({
      collection: filter.collection,
      region: filter.region,
      category: filter.category,
      sort: filter.sort,
      tags: filter.tags,
      tagMode: filter.tagMode,
    }));
  } catch {
    // Speicher nicht verfügbar — die Auswahl gilt dann nur für diese Sitzung.
  }
}

function restoreFilter(): void {
  try {
    const raw = localStorage.getItem(CONFIG.STORAGE_KEYS.RECIPE_FILTER);
    if (!raw) return;
    const parsed = JSON.parse(raw);
    if (!parsed) return;
    if (parsed.collection === 'all' || COLLECTION_ORDER.indexOf(parsed.collection) !== -1) {
      filter.collection = parsed.collection;
    }
    if (typeof parsed.region === 'string') filter.region = parsed.region;
    if (typeof parsed.category === 'string') filter.category = parsed.category;
    if (parsed.sort === 'category' || parsed.sort === 'title') {
      filter.sort = parsed.sort as RecipeSort;
    }
    if (Array.isArray(parsed.tags)) {
      filter.tags = parsed.tags.filter((t) => typeof t === 'string' && TAG_ORDER.indexOf(t) !== -1);
    }
    if (parsed.tagMode === 'any' || parsed.tagMode === 'all') {
      filter.tagMode = parsed.tagMode;
    }
  } catch {
    // Beschädigter Eintrag — Standardwerte bleiben aktiv.
  }
}

// ── Rezeptliste ──────────────────────────────────────────────────────────────

function updateCardProgress(recipe: Recipe, node: HTMLElement): void {
  const progress = stepProgress(recipe, getCheckedSteps(recipe.id));
  node.textContent = progress.done > 0
    ? progress.done + '/' + progress.total + ' erledigt'
    : '';
}

function buildCard(recipe: Recipe): HTMLButtonElement {
  const card = el('button', 'recipe-card');
  card.type = 'button';
  card.dataset.recipeId = recipe.id;

  const media = el('span', 'recipe-card__media');
  const img = el('img', 'recipe-card__img');
  img.src = imageUrl(recipe);
  img.alt = '';
  img.loading = 'lazy';
  img.decoding = 'async';
  media.appendChild(img);

  const body = el('span', 'recipe-card__body');
  body.appendChild(el('span', 'recipe-card__title', recipe.title));
  const meta = describeRecipe(recipe);
  const shown = (recipe.tags || []).slice(0, 2).map(tagLabel).join(' · ');
  body.appendChild(el('span', 'recipe-card__meta', shown ? meta + ' · ' + shown : meta));

  const footer = el('span', 'recipe-card__footer');
  const servings = el('span', 'recipe-card__servings', servingsLabel(recipe, getServings(recipe)));
  const progress = el('span', 'recipe-card__progress');
  footer.appendChild(servings);
  footer.appendChild(progress);
  body.appendChild(footer);

  card.appendChild(media);
  card.appendChild(body);

  updateCardProgress(recipe, progress);
  card.addEventListener('click', () => openDetail(recipe, card));
  return card;
}

function renderGrid(): void {
  const grid = byId('recipe-grid');
  const count = byId('recipe-count');
  const empty = byId('recipe-empty');
  if (!grid || !count || !empty) return;

  const list = sortRecipes(filterRecipes(recipes, filter), filter.sort);
  clear(grid);
  const fragment = document.createDocumentFragment();
  for (const recipe of list) fragment.appendChild(buildCard(recipe));
  grid.appendChild(fragment);

  grid.hidden = list.length === 0;
  empty.hidden = list.length > 0;
  count.textContent = list.length === recipes.length
    ? recipes.length + ' Rezepte'
    : list.length + ' von ' + recipes.length + ' Rezepten';
}

/** Aktualisiert Portionen- und Fortschrittsanzeige aller sichtbaren Karten. */
function refreshCards(): void {
  const cards = document.querySelectorAll<HTMLButtonElement>('.recipe-card');
  cards.forEach((card) => {
    const id = card.dataset.recipeId;
    if (!id) return;
    const recipe = recipes.find((r) => r.id === id);
    if (!recipe) return;
    const progress = card.querySelector<HTMLElement>('.recipe-card__progress');
    const servings = card.querySelector<HTMLElement>('.recipe-card__servings');
    if (progress) updateCardProgress(recipe, progress);
    if (servings) servings.textContent = servingsLabel(recipe, getServings(recipe));
  });
}


// ── Teilen und PDF ───────────────────────────────────────────────────────────

/** Kurzer Hinweis unten auf dem Bildschirm. */
function showRecipeToast(message: string): void {
  const toast = el('div', 'recipe-toast', message);
  toast.setAttribute('role', 'status');
  document.body.appendChild(toast);
  requestAnimationFrame(() => requestAnimationFrame(() => toast.classList.add('recipe-toast--visible')));
  setTimeout(() => {
    toast.classList.remove('recipe-toast--visible');
    setTimeout(() => toast.remove(), 300);
  }, 3200);
}

/** Baut die PDF-Bytes für ein Rezept (lädt pdf-lib erst bei Bedarf). */
async function buildPdfBytes(recipe: Recipe): Promise<Uint8Array | null> {
  try {
    const { buildRecipePdf, loadRecipePhoto } = await import('./recipe-pdf');
    const photo = await loadRecipePhoto(imageUrl(recipe));
    return await buildRecipePdf({
      recipe,
      servings: getServings(recipe),
      url: recipeUrl(recipe),
      photo,
    });
  } catch (error) {
    console.warn('PDF konnte nicht erstellt werden', error);
    return null;
  }
}

/** Lädt das Rezept als PDF-Datei herunter. */
async function downloadRecipePdf(recipe: Recipe): Promise<void> {
  showRecipeToast('PDF wird erstellt …');
  const bytes = await buildPdfBytes(recipe);
  if (!bytes) {
    showRecipeToast('PDF konnte nicht erstellt werden.');
    return;
  }
  downloadBytes(bytes, recipe.id + '.pdf', 'application/pdf');
  showRecipeToast('PDF gespeichert: ' + recipe.title + '.pdf');
}

/** Lädt das Rezeptfoto als JPEG herunter (für Teilen ohne PDF). */
async function buildPhotoFile(recipe: Recipe): Promise<File | null> {
  try {
    const { loadRecipePhoto } = await import('./recipe-pdf');
    const bytes = await loadRecipePhoto(imageUrl(recipe));
    if (!bytes) return null;
    return new File([bytes as BlobPart], recipe.id + '.jpg', { type: 'image/jpeg' });
  } catch {
    return null;
  }
}

/** Schließt das Teilen-Menü. */
function closeShareMenu(): void {
  if (!shareMenu) return;
  shareMenu.hidden = true;
  shareMenu.remove();
  shareMenu = null;
  if (shareMenuButton) {
    shareMenuButton.setAttribute('aria-expanded', 'false');
    shareMenuButton = null;
  }
}

/** Öffnet das Teilen-Menü mit den verfügbaren Wegen. */
function openShareMenu(recipe: Recipe, anchor: HTMLElement): void {
  closeShareMenu();
  const menu = el('div', 'recipe-share__menu');
  menu.setAttribute('role', 'menu');

  const addItem = (label: string, handler: () => void, hint?: string): void => {
    const item = el('button', 'recipe-share__item', label);
    item.type = 'button';
    item.setAttribute('role', 'menuitem');
    if (hint) item.title = hint;
    item.addEventListener('click', () => {
      closeShareMenu();
      handler();
    });
    menu.appendChild(item);
  };

  const text = buildShareText(recipe, getServings(recipe), recipeUrl(recipe));

  if (navigator.share) {
    addItem('Über System teilen', () => {
      void shareViaSystem(recipe.title, text, recipeUrl(recipe));
    }, 'Text und Link über die Freigabe des Geräts');
  }
  addItem('WhatsApp', () => shareViaWhatsApp(text), 'Text und Link an WhatsApp senden');
  addItem('E-Mail', () => shareViaMail(recipe, text), 'Text und Link per Mail senden');
  addItem('Text kopieren', () => {
    void copyToClipboard(text).then((ok) => {
      showRecipeToast(ok ? 'Rezepttext kopiert.' : 'Kopieren hat nicht geklappt.');
    });
  }, 'Rezepttext mit Zutaten und Schritten');
  addItem('Foto teilen', () => {
    void buildPhotoFile(recipe).then(async (file) => {
      if (!file) {
        showRecipeToast('Foto konnte nicht geladen werden.');
        return;
      }
      const result = await shareFile(recipe.title, text, file);
      if (result === 'shared') showRecipeToast('Foto geteilt.');
      else if (result === 'unsupported') showRecipeToast('Teilen wird hier nicht unterstützt.');
    });
  }, 'KI-Foto mit Text und Link teilen');
  addItem('PDF teilen', () => {
    void buildPdfBytes(recipe).then(async (bytes) => {
      if (!bytes) {
        showRecipeToast('PDF konnte nicht erstellt werden.');
        return;
      }
      const file = new File([bytes as BlobPart], recipe.id + '.pdf', { type: 'application/pdf' });
      const result = await shareFile(recipe.title, text, file);
      if (result === 'shared') showRecipeToast('PDF geteilt.');
      else if (result === 'unsupported') showRecipeToast('Teilen wird hier nicht unterstützt.');
    });
  }, 'PDF-Datei mit Text teilen');

  anchor.parentElement?.appendChild(menu);
  shareMenu = menu;
  shareMenuButton = anchor;
  anchor.setAttribute('aria-expanded', 'true');

  // Fehlt unten der Platz, öffnet das Menü nach oben.
  const rect = menu.getBoundingClientRect();
  if (rect.bottom > window.innerHeight - 8) {
    menu.classList.add('recipe-share__menu--up');
  }
}

/** Aktionsleiste im Detail: PDF speichern und teilen. */
function renderRecipeActions(recipe: Recipe): HTMLElement {
  const wrap = el('div', 'recipe-actions');

  const pdfButton = el('button', 'recipe-action recipe-action--primary');
  pdfButton.type = 'button';
  pdfButton.appendChild(icon(ICON_DOWNLOAD));
  pdfButton.appendChild(el('span', 'recipe-action__label', 'Als PDF speichern'));
  pdfButton.addEventListener('click', () => {
    void downloadRecipePdf(recipe);
  });
  wrap.appendChild(pdfButton);

  const shareWrap = el('div', 'recipe-share');
  const shareButton = el('button', 'recipe-action');
  shareButton.type = 'button';
  shareButton.appendChild(icon(ICON_SHARE));
  shareButton.appendChild(el('span', 'recipe-action__label', 'Teilen'));
  shareButton.setAttribute('aria-haspopup', 'menu');
  shareButton.setAttribute('aria-expanded', 'false');
  shareButton.addEventListener('click', (event) => {
    event.stopPropagation();
    if (shareMenu) {
      closeShareMenu();
      return;
    }
    openShareMenu(recipe, shareButton);
  });
  shareWrap.appendChild(shareButton);
  wrap.appendChild(shareWrap);

  return wrap;
}

// ── Detailansicht ────────────────────────────────────────────────────────────

function openDetail(
  recipe: Recipe,
  trigger?: HTMLElement,
  options?: { keepHistory?: boolean },
): void {
  // Beim Vorwaerts-Navigieren wird das bisherige Rezept gemerkt,
  // damit der User ueber den Zurueck-Knopf wieder zurueckkommt.
  if (!options?.keepHistory && openRecipe && openRecipe.id !== recipe.id) {
    navStack.push(openRecipe.id);
  }

  openRecipe = recipe;
  lastTrigger = trigger || (document.activeElement as HTMLElement | null);

  const title = byId('recipe-detail-title');
  if (title) title.textContent = recipe.title;

  renderDetailBody();
  updateBackButton();

  const backdrop = byId('recipe-detail-backdrop');
  if (backdrop) {
    backdrop.classList.add('modal-backdrop--open');
    backdrop.setAttribute('aria-hidden', 'false');
  }
  document.body.style.overflow = 'hidden';

  const close = byId('btn-close-recipe');
  if (close) close.focus();

  setHash(HASH_RECIPE_PREFIX + recipe.id);
}

function closeDetail(): void {
  closeShareMenu();
  navStack = [];
  const backdrop = byId('recipe-detail-backdrop');
  if (backdrop) {
    backdrop.classList.remove('modal-backdrop--open');
    backdrop.setAttribute('aria-hidden', 'true');
  }
  document.body.style.overflow = '';

  openRecipe = null;
  servingsBox = null;
  ingredientsBox = null;
  stepsBox = null;
  stepsActionsBox = null;

  if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus();
  lastTrigger = null;

  if (activeView === VIEW_RECIPES) setHash(HASH_RECIPES);
  refreshCards();
}

function renderDetailBody(): void {
  const body = byId('recipe-detail-body');
  const recipe = openRecipe;
  if (!body || !recipe) return;
  clear(body);

  const media = el('span', 'recipe-detail__media');
  const img = el('img', 'recipe-detail__img');
  img.src = imageUrl(recipe);
  img.alt = 'Foto zu ' + recipe.title;
  img.decoding = 'async';
  media.appendChild(img);
  body.appendChild(media);

  const chips = el('div', 'recipe-detail__chips');
  // Die Sammlung nur zeigen, wenn sie nicht schon in Region oder Kategorie steht.
  const collectionLabel = COLLECTION_LABELS[recipe.collection];
  if (describeRecipe(recipe).indexOf(collectionLabel) === -1) {
    chips.appendChild(el('span', 'recipe-badge', collectionLabel));
  }
  chips.appendChild(el('span', 'recipe-badge', describeRecipe(recipe)));
  for (const tag of recipe.tags || []) {
    chips.appendChild(el('span', 'recipe-badge recipe-badge--tag', tagLabel(tag)));
  }
  if (recipe.imageSource === 'ai') {
    chips.appendChild(el('span', 'recipe-badge recipe-badge--ai', 'KI-generiertes Foto'));
  }
  body.appendChild(chips);

  if (recipe.description) {
    body.appendChild(el('p', 'recipe-detail__desc', recipe.description));
  }

  if (recipe.details.length > 0) {
    const list = el('dl', 'recipe-detail__details');
    for (const detail of recipe.details) {
      list.appendChild(el('dt', '', detail.label));
      list.appendChild(el('dd', '', detail.value));
    }
    body.appendChild(list);
  }

  if (recipe.tip) body.appendChild(noteBox('Tipp', [recipe.tip]));

  body.appendChild(el('h3', 'recipe-section-title', 'Portionen'));
  servingsBox = el('div');
  body.appendChild(servingsBox);
  renderServingsBox();

  body.appendChild(el('h3', 'recipe-section-title', 'Zutaten'));
  ingredientsBox = el('div');
  body.appendChild(ingredientsBox);
  renderIngredientsBox();

  body.appendChild(el('h3', 'recipe-section-title', 'Zubereitung'));
  stepsBox = el('div');
  body.appendChild(stepsBox);
  renderStepsBox();

  stepsActionsBox = el('div');
  body.appendChild(stepsActionsBox);
  renderStepsActionsBox();

  // Beilagen und Saucen — der User blendet sie im Rezept ein oder aus.
  renderSidesBox(recipe);

  // Zubehör-Rezepte zeigen, wo sie verwendet werden.
  renderUsedInBox(recipe);

  if (recipe.dataNotes.length > 0) {
    body.appendChild(noteBox('Hinweise zur Datenlage', recipe.dataNotes));
  }

  let sourceText: string | null = null;
  if (typeof recipe.sourceLabel === 'string') {
    sourceText = recipe.sourceLabel;
  } else if (recipe.sourceLabel === undefined) {
    sourceText = recipe.origin === 'eigen'
      ? 'Quelle: eigene Rezeptsammlung (Discophery)'
      : 'Quelle: Meine Rezeptsammlung 2026, Seite ' + recipe.sourcePages.join(', ');
  }
  if (sourceText) body.appendChild(el('p', 'recipe-source', sourceText));

  // Aktionen stehen unterhalb des Rezepts.
  body.appendChild(renderRecipeActions(recipe));
}

function changeServings(recipe: Recipe, value: number): void {
  setServings(recipe.id, value);
  renderServingsBox();
  renderIngredientsBox();
  // Die Mengen in der Anleitung richten sich nach der Portionszahl.
  renderStepsBox();
  refreshCards();
}

function renderServingsBox(): void {
  const recipe = openRecipe;
  if (!recipe || !servingsBox) return;
  clear(servingsBox);

  const servings = getServings(recipe);
  const row = el('div', 'recipe-servings');
  const stepper = el('div', 'recipe-servings__stepper');

  const minus = el('button', 'recipe-servings__btn', '−');
  minus.type = 'button';
  minus.setAttribute('aria-label', 'Eine Portion weniger');
  minus.disabled = servings <= 1;
  minus.addEventListener('click', () => changeServings(recipe, servings - 1));

  const value = el('span', 'recipe-servings__value', servings + (servings === 1 ? ' Portion' : ' Portionen'));

  const plus = el('button', 'recipe-servings__btn', '+');
  plus.type = 'button';
  plus.setAttribute('aria-label', 'Eine Portion mehr');
  plus.disabled = servings >= MAX_SERVINGS;
  plus.addEventListener('click', () => changeServings(recipe, servings + 1));

  stepper.appendChild(minus);
  stepper.appendChild(value);
  stepper.appendChild(plus);
  row.appendChild(stepper);

  if (servings !== recipe.servings) {
    const reset = el('button', 'recipe-link-button', 'Standard: ' + recipe.servings + ' Portionen');
    reset.type = 'button';
    reset.addEventListener('click', () => changeServings(recipe, 0));
    row.appendChild(reset);
  }
  servingsBox.appendChild(row);

  const notes: string[] = [];
  if (recipe.servingsEstimated) {
    notes.push('Portionenzahl geschätzt.' + (recipe.servingsNote ? ' ' + recipe.servingsNote : ''));
  } else if (recipe.servingsNote) {
    notes.push(recipe.servingsNote);
  }
  if (notes.length > 0) {
    servingsBox.appendChild(el('p', 'recipe-servings__note', notes.join(' ')));
  }
}

function renderIngredientsBox(): void {
  const recipe = openRecipe;
  if (!recipe || !ingredientsBox) return;
  clear(ingredientsBox);

  const factor = servingsFactor(recipe, getServings(recipe));
  const container = el('div', 'recipe-ingredients');
  // undefined als Startwert: so legt schon die erste Zutat eine Liste an.
  let currentGroup: string | null | undefined = undefined;
  let list: HTMLUListElement | null = null;

  const checked = getCheckedIngredients(recipe.id);
  const progress = ingredientProgress(recipe, checked);

  const actions = el('div', 'recipe-ingredients__actions');
  actions.appendChild(el(
    'span',
    'recipe-ingredients__progress',
    progress.done + ' von ' + progress.total + ' Zutaten erledigt',
  ));
  if (progress.done < progress.total) {
    const all = el('button', 'btn btn--ghost', 'Alle abhaken');
    all.type = 'button';
    all.addEventListener('click', () => {
      setCheckedIngredients(recipe.id, recipe.ingredients.map((_, i) => i));
      renderIngredientsBox();
      refreshCards();
    });
    actions.appendChild(all);
  }
  if (progress.done > 0) {
    const reset = el('button', 'btn btn--ghost', 'Zurücksetzen');
    reset.type = 'button';
    reset.addEventListener('click', () => {
      setCheckedIngredients(recipe.id, []);
      renderIngredientsBox();
      refreshCards();
    });
    actions.appendChild(reset);
  }
  container.appendChild(actions);

  for (let index = 0; index < recipe.ingredients.length; index += 1) {
    const ing = recipe.ingredients[index];
    if (ing.group !== currentGroup) {
      currentGroup = ing.group;
      if (currentGroup) container.appendChild(el('h4', 'recipe-ingredients__group', currentGroup));
      list = el('ul', 'recipe-ingredients__list');
      container.appendChild(list);
    }

    const isDone = checked.indexOf(index) !== -1;
    const item = el('li', 'recipe-ingredient'
      + (ing.estimated ? ' recipe-ingredient--estimated' : '')
      + (isDone ? ' recipe-ingredient--done' : ''));

    const box = el('input', 'recipe-ingredient__checkbox');
    box.type = 'checkbox';
    box.checked = isDone;
    box.id = 'recipe-ingredient-' + recipe.id + '-' + index;
    box.addEventListener('change', () => {
      toggleIngredient(recipe.id, index);
      item.classList.toggle('recipe-ingredient--done', box.checked);
      renderIngredientsProgress();
    });

    const amount = el('span', 'recipe-ingredient__amount');
    const scaled = scaleAmount(ing.amount, factor);
    if (scaled !== null) {
      const text = (formatAmount(scaled, ing.unit) + (ing.unit ? ' ' + ing.unit : '')).trim();
      amount.textContent = text;
    }

    const name = el('span', 'recipe-ingredient__item', ing.item);
    if (ing.note) name.appendChild(el('span', 'recipe-ingredient__note', ing.note));

    const label = el('label', 'recipe-ingredient__label');
    label.htmlFor = box.id;
    label.appendChild(amount);
    label.appendChild(name);

    item.appendChild(box);
    item.appendChild(label);
    if (list) list.appendChild(item);
  }

  ingredientsBox.appendChild(container);
}

/** Aktualisiert nur die Fortschrittsanzeige der Zutaten (nach dem Abhaken). */
function renderIngredientsProgress(): void {
  const recipe = openRecipe;
  if (!recipe || !ingredientsBox) return;
  const target = ingredientsBox.querySelector('.recipe-ingredients__progress');
  if (!target) return;
  const progress = ingredientProgress(recipe, getCheckedIngredients(recipe.id));
  target.textContent = progress.done + ' von ' + progress.total + ' Zutaten erledigt';
}

/**
 * Zeigt die Beilagen und Saucen eines Rezepts mit einem Schalter,
 * mit dem der User sie im Detail ein- oder ausblenden kann.
 */
function renderSidesBox(recipe: Recipe): void {
  const items = sideItems(recipe);
  if (items.length === 0) return;

  const head = el('div', 'recipe-sides__head');
  head.appendChild(el('h3', 'recipe-section-title', 'Beilagen & Saucen'));

  const toggle = el('button', 'recipe-sides__toggle', sidesEnabled() ? 'ausblenden' : 'anzeigen');
  toggle.type = 'button';
  toggle.id = 'recipe-sides-toggle';
  toggle.setAttribute('aria-pressed', String(sidesEnabled()));
  toggle.setAttribute('title', 'Beilagen und Saucen im Rezept ein- oder ausblenden');
  toggle.addEventListener('click', () => {
    setSidesEnabled(!sidesEnabled());
    renderDetailBody();
  });
  head.appendChild(toggle);

  const body = byId('recipe-detail-body');
  if (!body) return;
  body.appendChild(head);

  if (!sidesEnabled()) return;
  const list = el('ul', 'recipe-sides');
  for (const item of items) {
    const entry = el('li', 'recipe-sides__item');
    const accessory = accessoryFor(item, accessories);
    if (accessory) {
      // Beilagen, die es auch als eigenes Rezept gibt, sind anklickbar.
      const link = el('button', 'recipe-sides__link', item);
      link.type = 'button';
      link.setAttribute('title', 'Rezept öffnen: ' + accessory.title);
      link.addEventListener('click', () => navigateToRecipe(accessory));
      entry.appendChild(link);
    } else {
      entry.textContent = item;
    }
    list.appendChild(entry);
  }
  body.appendChild(list);
}

/**
 * Zeigt, in welchen Rezepten dieses Zubehoer als Beilage genannt wird.
 * Damit gibt es vom Beilagen-Rezept zurueck zum Hauptgericht.
 */
function renderUsedInBox(recipe: Recipe): void {
  if ((recipe.tags || []).indexOf('zubehör') === -1) return;
  const parents = usedIn(recipe, recipes);
  if (parents.length === 0) return;

  const body = byId('recipe-detail-body');
  if (!body) return;

  body.appendChild(el('h3', 'recipe-section-title', 'Wird verwendet in'));
  const list = el('ul', 'recipe-usedin');
  // Sehr häufige Beilagen stehen in vielen Rezepten — dort reichen die ersten.
  const shown = parents.slice(0, 8);
  for (const parent of shown) {
    const entry = el('li', 'recipe-usedin__item');
    const link = el('button', 'recipe-usedin__link', parent.title);
    link.type = 'button';
    link.setAttribute('title', 'Rezept öffnen: ' + parent.title);
    link.addEventListener('click', () => navigateToRecipe(parent));
    entry.appendChild(link);
    list.appendChild(entry);
  }
  body.appendChild(list);
  if (parents.length > shown.length) {
    body.appendChild(el(
      'p',
      'recipe-usedin__more',
      'und ' + (parents.length - shown.length) + ' weitere',
    ));
  }
}

function renderStepsBox(): void {
  const recipe = openRecipe;
  if (!recipe || !stepsBox) return;
  clear(stepsBox);

  const checked = getCheckedSteps(recipe.id);
  const terms = ingredientTerms(recipe.ingredients);
  // Zutat zu jedem Suchbegriff, damit die skalierte Menge am Namen steht.
  const factor = servingsFactor(recipe, getServings(recipe));
  const termMap = ingredientTermMap(recipe.ingredients);
  const preferred = preferredTerms(recipe.ingredients);
  const annotated = new Set<number>();
  const container = el('div', 'recipe-steps');
  let currentGroup: string | null | undefined = undefined;
  let list: HTMLOListElement | null = null;

  recipe.steps.forEach((step, index) => {
    if (step.group !== currentGroup) {
      currentGroup = step.group;
      if (currentGroup) container.appendChild(el('h4', 'recipe-steps__group', currentGroup));
      list = el('ol', 'recipe-steps__list');
      container.appendChild(list);
    }

    const isDone = checked.indexOf(index) !== -1;
    const item = el('li', 'recipe-step' + (isDone ? ' recipe-step--done' : ''));

    const box = el('input', 'recipe-step__checkbox');
    box.type = 'checkbox';
    box.id = 'recipe-step-' + recipe.id + '-' + index;
    box.checked = isDone;
    box.addEventListener('change', () => {
      toggleStep(recipe.id, index);
      item.classList.toggle('recipe-step--done', box.checked);
      renderStepsActionsBox();
      refreshCards();
    });

    const label = el('label', 'recipe-step__label');
    label.htmlFor = box.id;
    label.appendChild(el('span', 'recipe-step__index', String(index + 1)));
    const text = el('span', 'recipe-step__text');
    // Zutaten in der Anleitung hervorheben und die Menge in Klammern ergaenzen.
    // Steht der genaue Name der Zutat im Schritt, traegt nur dieser die Menge.
    const lowerStep = step.text.toLowerCase();
    for (const segment of splitHighlights(step.text, terms)) {
      if (!segment.text) continue;
      if (segment.highlight) {
        text.appendChild(el('span', 'recipe-step__mark', segment.text));
        const index = termMap.get(segment.text.toLowerCase());
        if (index !== undefined && !annotated.has(index)) {
          const exact = preferred[index];
          if (exact && lowerStep.indexOf(exact) !== -1
            && segment.text.toLowerCase() !== exact) {
            continue;
          }
          const ingredient = recipe.ingredients[index];
          const scaled = scaleAmount(ingredient.amount, factor);
          if (scaled !== null) {
            const value = (formatAmount(scaled, ingredient.unit)
              + (ingredient.unit ? ' ' + ingredient.unit : '')).trim();
            if (value) {
              annotated.add(index);
              text.appendChild(el('span', 'recipe-step__amount', ' (' + value + ')'));
            }
          }
        }
      } else {
        text.appendChild(document.createTextNode(segment.text));
      }
    }
    label.appendChild(text);

    item.appendChild(box);
    item.appendChild(label);
    if (list) list.appendChild(item);
  });

  stepsBox.appendChild(container);
}

function renderStepsActionsBox(): void {
  const recipe = openRecipe;
  if (!recipe || !stepsActionsBox) return;
  clear(stepsActionsBox);

  const progress = stepProgress(recipe, getCheckedSteps(recipe.id));
  const row = el('div', 'recipe-steps__actions');
  row.appendChild(el(
    'span',
    'recipe-steps__progress',
    progress.done + ' von ' + progress.total + ' Schritten erledigt',
  ));

  if (progress.done < progress.total) {
    const all = el('button', 'btn btn--ghost', 'Alle abhaken');
    all.type = 'button';
    all.addEventListener('click', () => {
      setCheckedSteps(recipe.id, recipe.steps.map((_, i) => i));
      renderStepsBox();
      renderStepsActionsBox();
      refreshCards();
    });
    row.appendChild(all);
  }

  if (progress.done > 0) {
    const reset = el('button', 'btn btn--ghost', 'Zurücksetzen');
    reset.type = 'button';
    reset.addEventListener('click', () => {
      setCheckedSteps(recipe.id, []);
      renderStepsBox();
      renderStepsActionsBox();
      refreshCards();
    });
    row.appendChild(reset);
  }

  stepsActionsBox.appendChild(row);
}

// ── Verdrahtung ──────────────────────────────────────────────────────────────

/**
 * Verdrahtet alle Bedienelemente des Rezepte-Bereichs.
 * Wird einmalig aus main.ts aufgerufen.
 */
export function initRecipes(): void {
  restoreFilter();

  const sortSelect = byId('recipe-sort') as HTMLSelectElement | null;
  if (sortSelect) sortSelect.value = filter.sort;

  byId('tab-news')?.addEventListener('click', () => {
    setView(VIEW_NEWS);
    setHash('');
  });

  byId('tab-recipes')?.addEventListener('click', () => {
    setView(VIEW_RECIPES);
    setHash(HASH_RECIPES);
  });

  byId('btn-close-recipe')?.addEventListener('click', closeDetail);
  byId('btn-recipe-back')?.addEventListener('click', goBack);

  byId('recipe-detail-backdrop')?.addEventListener('click', (e) => {
    if (e.target === e.currentTarget) closeDetail();
  });

  const search = byId('recipe-search') as HTMLInputElement | null;
  search?.addEventListener('input', () => {
    filter.query = search.value;
    renderTagChips();
    renderGrid();
  });

  const categorySelect = byId('recipe-category') as HTMLSelectElement | null;
  categorySelect?.addEventListener('change', () => {
    filter.category = categorySelect.value;
    renderTagChips();
    renderGrid();
    persistFilter();
  });

  const regionSelect = byId('recipe-region') as HTMLSelectElement | null;
  regionSelect?.addEventListener('change', () => {
    filter.region = regionSelect.value;
    filter.category = 'all';
    renderCategoryOptions();
    renderTagChips();
    renderGrid();
    persistFilter();
  });

  sortSelect?.addEventListener('change', () => {
    filter.sort = sortSelect.value === 'title' ? 'title' : 'category';
    renderGrid();
    persistFilter();
  });

  byId('btn-recipe-reset')?.addEventListener('click', () => {
    filter = {
      query: '',
      collection: 'all',
      region: 'all',
      category: 'all',
      sort: filter.sort,
      tags: [],
      tagMode: filter.tagMode,
    };
    if (search) search.value = '';
    renderChips();
    renderRegionOptions();
    renderCategoryOptions();
    renderTagChips();
    renderGrid();
    persistFilter();
  });

  byId('recipe-tag-mode')?.addEventListener('click', () => {
    filter.tagMode = filter.tagMode === 'all' ? 'any' : 'all';
    renderTagChips();
    renderGrid();
    persistFilter();
  });

  document.addEventListener('click', (e) => {
    // Klick außerhalb schließt das Teilen-Menü.
    if (shareMenu && e.target instanceof Node && !shareMenu.contains(e.target)) {
      closeShareMenu();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (!openRecipe) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      if (shareMenu) {
        closeShareMenu();
        return;
      }
      closeDetail();
      return;
    }
    if (e.key !== 'Tab') return;
    const dialog = byId('recipe-detail');
    if (!dialog) return;
    const focusable = dialog.querySelectorAll<HTMLElement>(
      'button, input, select, a[href], [tabindex]:not([tabindex="-1"])',
    );
    if (focusable.length === 0) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  });

  window.addEventListener('hashchange', applyHash);
  applyHash();
}
