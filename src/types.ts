export interface FeedConfig {
  id: string;
  name: string;
  url: string;
  category: string;
  language: string;
  enabled: boolean;
  fallbackUrl?: string;
}

export interface CategoryStyle {
  bg: string;
  text: string;
}

export interface DiscopheryArticle {
  id: string;
  title: string;
  url: string;
  image: string | null;
  description: string;
  source: string;
  sourceId: string;
  category: string;
  date: Date;
  dismissed: boolean;
}

// ── Rezepte ──────────────────────────────────────────────────────────────────

/** Sammlung, aus der ein Rezept stammt. */
export type RecipeCollection =
  | 'einzelrezepte'
  | 'europa'
  | 'asien'
  | 'afrika'
  | 'naher-osten'
  | 'lateinamerika'
  | 'nordamerika'
  | 'australien'
  | 'klassiker'
  | 'us-klassiker';

/** Herkunft des Rezeptfotos. */
export type RecipeImageSource = 'pdf' | 'ai';

/** Herkunft des Rezepts: 'pdf' = aus der PDF, 'eigen' = eigene Komposition. */
export type RecipeOrigin = 'pdf' | 'eigen';

/** Eine Zutat. amount ist null, wenn das Rezept keine Menge nennt. */
export interface RecipeIngredient {
  amount: number | null;
  unit: string;
  item: string;
  note: string | null;
  group: string | null;
  /** true = Menge wurde geschaetzt, weil die PDF sie verdeckt oder verschweigt. */
  estimated: boolean;
}

/** Ein Zubereitungsschritt. group ist optional (z. B. "Bechamelsauce"). */
export interface RecipeStep {
  text: string;
  group: string | null;
}

/** Zusatzangabe wie Kochzeit oder Backtemperatur. */
export interface RecipeDetail {
  label: string;
  value: string;
}

/** Eine typische Beilage, Sauce oder Dip zum Rezept. */
export interface RecipeSide {
  /** Überschrift der Beilage, z. B. "Dazu passt". */
  label: string;
  /** Kurze Beschreibungen der Beilagen. */
  items: string[];
}

export interface Recipe {
  id: string;
  title: string;
  collection: RecipeCollection;
  region: string;
  category: string | null;
  servings: number;
  /** true = Portionenzahl ist ein Schätzwert. */
  servingsEstimated: boolean;
  servingsNote: string | null;
  image: string;
  imageSource: RecipeImageSource;
  description: string | null;
  tip: string | null;
  details: RecipeDetail[];
  /** Sonderkategorien wie vegetarisch, airfryer oder dessert. */
  tags: string[];
  /** Hinweise zu Rekonstruktionen und Schätzungen aus der PDF. */
  dataNotes: string[];
  /** Herkunft: 'pdf' aus der PDF, 'eigen' als eigene Komposition. */
  origin: RecipeOrigin;
  /** Quellenzeile im Detail. null = das Rezept nennt bewusst keine Quelle. */
  sourceLabel: string | null;
  sourcePages: number[];
  ingredients: RecipeIngredient[];
  steps: RecipeStep[];
  /** Typische Beilagen und Saucen. Optional — der User kann sie ausblenden. */
  sides?: RecipeSide[];
}

/** Antwort von public/data/recipes.json. */
export interface RecipeData {
  version: number;
  generated: string;
  source: string;
  counts: Record<string, number>;
  recipes: Recipe[];
}

/** Sortierung der Rezeptliste. */
export type RecipeSort = 'category' | 'title';

/** Wie mehrere Sonderkategorien zusammen wirken. */
export type RecipeTagMode = 'any' | 'all';

/** Aktive Filter der Rezeptliste. */
export interface RecipeFilter {
  query: string;
  collection: RecipeCollection | 'all';
  region: string | 'all';
  /** Kategorie wie 'Burger' oder 'Tapas'. 'all' = alle Kategorien. */
  category: string | 'all';
  sort: RecipeSort;
  /** Gewaehlte Sonderkategorien. */
  tags: string[];
  /** 'any' = mindestens ein Tag, 'all' = alle Tags. */
  tagMode: RecipeTagMode;
}
