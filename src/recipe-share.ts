/**
 * Teilen-Funktionen für Rezepte: Textbaustein, WhatsApp, E-Mail, Kopieren,
 * System-Teilen (Web Share API) und Download – alles clientseitig, ohne Tracking.
 */
import { ingredientText, servingsFactor } from './recipes';
import { sideItems, sidesEnabled } from './recipe-sides';
import type { Recipe } from './types';

/** Baut den Text, der geteilt wird (Titel, Zutaten, Schritte, Link). */
export function buildShareText(recipe: Recipe, servings: number, url: string): string {
  const factor = servingsFactor(recipe, servings);
  const lines: string[] = [];

  lines.push(recipe.title);
  const meta = [recipe.region, recipe.category, servings + ' Portionen'].filter(
    (part) => part && part.length > 0,
  );
  if (meta.length > 0) lines.push(meta.join(' · '));
  if (recipe.description) lines.push('', recipe.description);

  lines.push('', 'Zutaten:');
  for (const ingredient of recipe.ingredients) {
    lines.push('• ' + ingredientText(ingredient, factor));
  }

  lines.push('', 'Zubereitung:');
  recipe.steps.forEach((step, index) => {
    lines.push((index + 1) + '. ' + step.text);
  });

  const sides = sidesEnabled() ? sideItems(recipe) : [];
  if (sides.length > 0) {
    lines.push('', 'Beilagen & Saucen:');
    for (const side of sides) lines.push('• ' + side);
  }

  if (recipe.tip) {
    lines.push('', 'Tipp: ' + recipe.tip);
  }

  lines.push('', 'Foto: KI-generiert.');
  lines.push('Rezept ansehen: ' + url);
  return lines.join('\n');
}

/** Link, der direkt ein Rezept in der App öffnet. */
export function recipeUrl(recipe: Recipe): string {
  const base = window.location.origin + window.location.pathname;
  return base + '#rezept/' + recipe.id;
}

/** Speichert Bytes als Datei im Download-Ordner des Browsers. */
export function downloadBytes(bytes: Uint8Array, filename: string, mime: string): void {
  const blob = new Blob([bytes as BlobPart], { type: mime });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.rel = 'noopener';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}

/** Öffnet WhatsApp mit fertigem Nachrichtentext. */
export function shareViaWhatsApp(text: string): void {
  const url = 'https://wa.me/?text=' + encodeURIComponent(text);
  window.open(url, '_blank', 'noopener,noreferrer');
}

/** Öffnet das Mailprogramm mit Betreff und vorbefülltem Text. */
export function shareViaMail(recipe: Recipe, text: string): void {
  const subject = 'Rezept: ' + recipe.title;
  const url = 'mailto:?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text);
  window.location.href = url;
}

/** Kopiert einen Text in die Zwischenablage. */
export async function copyToClipboard(text: string): Promise<boolean> {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {
    // Fallback unten.
  }
  try {
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    const ok = document.execCommand('copy');
    area.remove();
    return ok;
  } catch {
    return false;
  }
}

/** Teilt über die System-Freigabe (z. B. WhatsApp, Mail, Telegram auf dem Gerät). */
export async function shareViaSystem(title: string, text: string, url: string): Promise<boolean> {
  const nav = navigator as Navigator & {
    canShare?: (data: ShareData) => boolean;
    share?: (data: ShareData) => Promise<void>;
  };
  if (!nav.share) return false;
  try {
    await nav.share({ title, text, url });
    return true;
  } catch {
    return false;
  }
}

/** Teilt eine Datei über die System-Freigabe (PDF oder Foto). */
export async function shareFile(
  title: string,
  text: string,
  file: File,
): Promise<'shared' | 'unsupported' | 'cancelled'> {
  const nav = navigator as Navigator & {
    canShare?: (data: ShareData) => boolean;
    share?: (data: ShareData) => Promise<void>;
  };
  if (!nav.share || !nav.canShare || !nav.canShare({ files: [file] })) return 'unsupported';
  try {
    await nav.share({ files: [file], title, text });
    return 'shared';
  } catch (error) {
    const name = (error as Error).name;
    return name === 'AbortError' ? 'cancelled' : 'unsupported';
  }
}
