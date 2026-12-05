#!/usr/bin/env python3
"""Erzeugt fehlende Rezeptfotos mit dem Bildmodell (fortsetzbar, mit Taktung).

Die Prompts stehen in prompts.json (Schluessel = Rezept-ID). Der Dienst erlaubt
zehn Anfragen pro Minute, deshalb wird zwischen den Batches gewartet.
Ergebnisse landen als Receipts in .work/receipts und werden von
download_images.py nach gen/<id>.jpg geladen.
"""
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.environ.get('RECIPES_GEN') or os.path.join(HERE, 'gen')
WORK = os.environ.get('RECIPES_WORK') or os.path.join(HERE, '.work')
REC = os.path.join(WORK, 'receipts')
PROMPTS = os.path.join(HERE, 'prompts.json')
LOG = os.path.join(WORK, 'generate.log')
os.makedirs(REC, exist_ok=True)

BATCH = 10
PACE = 20
RETRY_WAIT = 65


def log(msg):
    line = time.strftime('%Y-%m-%d %H:%M:%S ') + msg
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8') as fh:
        fh.write(line + '\n')


def resolve(file_name, requested):
    """Ordnet den Dateinamen des Dienstes der angeforderten Rezept-ID zu."""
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


def done_ids(requested):
    done = set()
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
            if rid:
                done.add(rid)
    return done


def call(requests, tag):
    req_path = os.path.join(REC, tag + '.req.json')
    with open(req_path, 'w', encoding='utf-8') as fh:
        json.dump({'requests': requests}, fh, ensure_ascii=False, indent=1)
    try:
        res = subprocess.run(
            ['mcode-tools', 'connector', 'call', 'connector__matrix__generate_image',
             '--args-file', req_path],
            capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        log('TIMEOUT ' + tag)
        return None
    with open(os.path.join(REC, tag + '.json'), 'w', encoding='utf-8') as fh:
        fh.write(res.stdout)
    with open(os.path.join(REC, tag + '.err'), 'w', encoding='utf-8') as fh:
        fh.write(res.stderr)
    try:
        return json.loads(res.stdout)
    except Exception:
        log('keine JSON-Antwort: ' + res.stdout[:200].replace('\n', ' '))
        return None


def main():
    with open(PROMPTS, encoding='utf-8') as fh:
        prompts = json.load(fh)
    requested = set(prompts)
    done = done_ids(requested)
    # Vorhandene Dateien sind verlasslicher als Receipts (diese koennen ueberschrieben werden)
    for rid in requested:
        if os.path.exists(os.path.join(GEN, rid + '.jpg')):
            done.add(rid)
    pending = [rid for rid in sorted(prompts) if rid not in done]
    log('Prompts: %d | erledigt: %d | offen: %d' % (len(prompts), len(done), len(pending)))

    run = 0
    first = True
    while pending:
        run += 1
        chunk = pending[:BATCH]
        if not first:
            time.sleep(PACE)
        first = False
        tag = 'run_%02d' % run
        requests = [{
            'prompt': prompts[rid],
            'aspect_ratio': '4:3',
            'area': '1K',
            'output_file': rid,
            'output_format': 'jpeg',
        } for rid in chunk]
        data = call(requests, tag)
        if data is None:
            log('unklares Ergebnis, Abbruch')
            return 3
        failed = [item.get('index') for item in (data.get('failed_items') or [])]
        log('%s: ok=%d failed=%d' % (tag, len(data.get('success_items') or []), len(failed)))
        err = data.get('error') or {}
        code = str(err.get('code') or err.get('err_code') or '')
        if code in ('402', '451'):
            log('STOP: Code %s' % code)
            return 2
        rest = [chunk[i] for i in failed if isinstance(i, int) and i < len(chunk)]
        if not rest:
            pending = pending[BATCH:]
        else:
            pending = rest + pending[BATCH:]
            log('%d Eintraege werden nach %ds erneut gesendet' % (len(rest), RETRY_WAIT))
            time.sleep(RETRY_WAIT)
    log('Fertig')
    return 0


if __name__ == '__main__':
    sys.exit(main())
