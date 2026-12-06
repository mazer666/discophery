/**
 * Beilagen und Saucen: Schalter des Users und Hilfsfunktionen.
 *
 * Jedes Rezept kann typische Beilagen nennen (Salat, Sauce, Dip). Der User
 * entscheidet im Detail, ob sie sichtbar sind — die Einstellung bleibt
 * lokal im Browser (localStorage, ohne Tracking).
 */
import { CONFIG } from './config';
import type { Recipe, RecipeSide } from './types';

/** Sind die Beilagen im Rezeptdetail sichtbar? Standard: ja. */
export function sidesEnabled(): boolean {
  try {
    const raw = localStorage.getItem(CONFIG.STORAGE_KEYS.RECIPE_SIDES);
    return raw !== 'off' && raw !== 'false';
  } catch {
    // Speicher nicht verfügbar — dann bleiben die Beilagen sichtbar.
    return true;
  }
}

/** Speichert den Schalterzustand. */
export function setSidesEnabled(value: boolean): void {
  try {
    localStorage.setItem(CONFIG.STORAGE_KEYS.RECIPE_SIDES, value ? 'on' : 'off');
  } catch {
    // Speicher nicht verfügbar — die Auswahl gilt dann nur für diese Sitzung.
  }
}

/** Die Beilagen eines Rezepts (leer, wenn keine hinterlegt sind). */
export function sidesOf(recipe: Recipe): RecipeSide[] {
  const sides = recipe.sides;
  return sides && sides.length > 0 ? sides : [];
}

/** Flache Liste aller Beilage-Einträge eines Rezepts. */
export function sideItems(recipe: Recipe): string[] {
  const out: string[] = [];
  for (const side of sidesOf(recipe)) {
    for (const item of side.items || []) out.push(item);
  }
  return out;
}

// ── Verlinkung der Beilagen ─────────────────────────────────────────────────

/**
 * Zubehör-Rezepte (Tag 'zubehör') nach Titel.
 *
 * Beilagen, die es auch als eigenes Rezept gibt, werden im Detail zu Links.
 */
export function accessoryByTitle(recipes: Recipe[]): Map<string, Recipe> {
  const map = new Map<string, Recipe>();
  for (const recipe of recipes) {
    if ((recipe.tags || []).indexOf('zubehör') === -1) continue;
    const key = recipe.title.trim().toLowerCase();
    if (!map.has(key)) map.set(key, recipe);
  }
  return map;
}

/**
 * Findet das Zubehör-Rezept zu einem Beilagen-Eintrag.
 * Der Vergleich ignoriert Groß- und Kleinschreibung sowie Randleerzeichen.
 */
export function accessoryFor(
  item: string,
  accessories: Map<string, Recipe>,
): Recipe | null {
  const key = (item || '').trim().toLowerCase();
  if (!key) return null;
  return accessories.get(key) || null;
}

/**
 * Rezepte, die dieses Rezept als Beilage nennen.
 *
 * Damit kann der User von einem Zubehör-Rezept zurück zum Gericht springen,
 * das es begleitet.
 */
export function usedIn(recipe: Recipe, recipes: Recipe[]): Recipe[] {
  const title = (recipe.title || '').trim().toLowerCase();
  if (!title) return [];
  const out: Recipe[] = [];
  for (const other of recipes) {
    if (other.id === recipe.id) continue;
    for (const item of sideItems(other)) {
      if (item.trim().toLowerCase() === title) {
        out.push(other);
        break;
      }
    }
  }
  return out;
}
