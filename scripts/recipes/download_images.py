#!/usr/bin/env python3
"""Laedt die erzeugten Rezeptfotos anhand der Receipts nach gen/<id>.jpg."""
import glob
import json
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('RECIPES_WORK') or os.path.join(HERE, '.work')
REC = os.path.join(WORK, 'receipts')
GEN = os.environ.get('RECIPES_GEN') or os.path.join(HERE, 'gen')
PROMPTS = os.path.join(HERE, 'prompts.json')
MANIFEST = os.path.join(GEN, 'manifest.json')
os.makedirs(GEN, exist_ok=True)


def resolve(file_name, requested):
    base = os.path.splitext(file_name or '')[0]
    if base in requested:
        return base
    if base.endswith(')') and ' (' in base:
        head = base.rsplit(' (', 1)[0]
        if head in requested:
            return head
    if '-' in base:
        head, tail = base.rsplit('-', 1)
        if tail.isdigit() and head in requested:
            return head
    return None


def main():
    with open(PROMPTS, encoding='utf-8') as fh:
        requested = set(json.load(fh))

    manifest = {}
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding='utf-8') as fh:
            manifest = json.load(fh)

    ok = skip = fail = 0
    for path in sorted(glob.glob(os.path.join(REC, '*.json'))):
        if path.endswith('.req.json'):
            continue
        try:
            with open(path, encoding='utf-8') as fh:
                data = json.load(fh)
        except Exception:
            continue
        for item in data.get('success_items') or []:
            rid = resolve(item.get('file_name'), requested)
            if not rid:
                print('unbekannt: ' + str(item.get('file_name')))
                continue
            manifest[rid] = {'node_id': item.get('node_id'), 'file_name': item.get('file_name')}
            target = os.path.join(GEN, rid + '.jpg')
            if os.path.exists(target) and os.path.getsize(target) > 10000:
                skip += 1
                continue
            res = subprocess.run(['mcode-tools', 'get_asset_url', item['node_id']],
                                 capture_output=True, text=True)
            if res.returncode != 0:
                print('FAIL url ' + rid + ': ' + res.stderr.strip()[:200])
                fail += 1
                continue
            url = json.loads(res.stdout)['download_url']
            try:
                with urllib.request.urlopen(url, timeout=180) as resp, open(target, 'wb') as out:
                    out.write(resp.read())
                ok += 1
            except Exception as exc:  # noqa: BLE001
                print('FAIL dl ' + rid + ': ' + str(exc))
                fail += 1

    with open(MANIFEST, 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1, sort_keys=True)

    print('geladen: %d | vorhanden: %d | Fehler: %d | Manifest: %d'
          % (ok, skip, fail, len(manifest)))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
