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
