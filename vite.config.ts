import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { defineConfig, type Plugin } from 'vite';

const ROOT = dirname(fileURLToPath(import.meta.url));

/**
 * Schreibt die gehashten Build-Dateien in den Service Worker, damit die App
 * auch offline startet. Ohne diese Liste fehlen JS und CSS nach dem Neuladen.
 */
function serviceWorkerAssetList(): Plugin {
  return {
    name: 'sw-asset-list',
    apply: 'build',
    enforce: 'post',
    closeBundle() {
      const assetsDir = resolve(ROOT, 'dist', 'assets');
      const swPath = resolve(ROOT, 'dist', 'sw.js');
      if (!existsSync(assetsDir) || !existsSync(swPath)) return;

      // JS, CSS und Schriften: Die PDF-Erzeugung lädt die Noto-Sans-Dateien
      // nach – offline fehlen sie sonst beim Erzeugen eines PDFs.
      const files = readdirSync(assetsDir)
        .filter(
          (name) =>
            name.endsWith('.js') ||
            name.endsWith('.css') ||
            name.endsWith('.ttf') ||
            name.endsWith('.woff2'),
        )
        .map((name) => `./assets/${name}`);

      const sw = readFileSync(swPath, 'utf-8');
      const marker = '/*__BUILD_ASSETS__*/ []';
      if (!sw.includes(marker)) return;
      writeFileSync(swPath, sw.replace(marker, JSON.stringify(files, null, 2)));
    },
  };
}

export default defineConfig({
  base: '/discophery/',
  build: {
    rollupOptions: {
      output: {
        entryFileNames: 'assets/app-[hash].js',
        chunkFileNames: 'assets/[name]-[hash].js',
        assetFileNames: 'assets/[name]-[hash][extname]',
      }
    }
  },
  plugins: [
    serviceWorkerAssetList(),
    {
      name: 'strip-crossorigin-from-css',
      transformIndexHtml(html) {
        // GitHub Pages CORS: crossorigin auf <link stylesheet> blockiert das CSS
        return html.replace(/<link rel="stylesheet" crossorigin/g, '<link rel="stylesheet"');
      }
    }
  ]
});
