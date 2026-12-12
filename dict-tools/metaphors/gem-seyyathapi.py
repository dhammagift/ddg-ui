# First pass by Gemini (free, Kaggle bridge): for each seyyathāpi cluster, pick the glossary term the evameva part explains and a short
# Pali image phrase. Output is a draft for an eyeball check; nothing goes to the sheet from here.
# Usage: python3 -I gem-seyyathapi.py <from> <to> > gem-day.json   (cluster index range in seyyathapi-clusters.json)
import csv, json, os, re, sys, time, urllib.request, urllib.error
W = '/root/work/metaphors/'
key = next(m[1] for p in ('/root/.secrets/.env', '/root/.secrets/kaggle-proxy.env') for m in [re.search(r'^KAGGLE_PROXY_LOCAL_KEY=(\S+)', open(p).read(), re.M)] if m)
clusters = json.load(open(W + 'seyyathapi-clusters.json'))[int(sys.argv[1]):int(sys.argv[2])]
draft = {d['seg']: d for d in json.load(open(W + 'seyyathapi-draft.json'))}
rows = list(csv.reader(open(W + 'sheet.csv')))
terms = [r[1].strip() for r in rows[2:] if len(r) > 1 and r[1].strip() and len(r[1]) < 60 and not r[1].startswith(('Compounds', 'Special', 'Термины'))]

def ask(prompt):
    # Gemini over the free Kaggle bridge on f3 (127.0.0.1:8099). Never the AI Studio key: that one serves the site's AI search.
    body = json.dumps({'model': 'google/gemini-3-flash-preview', 'messages': [{'role': 'user', 'content': prompt}]}).encode()
    for n in range(4):
        req = urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions', body,
                                     {'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        try:
            a = json.load(urllib.request.urlopen(req, timeout=300))['choices'][0]['message']['content']
            return json.loads(re.search(r'\[.*\]', a, re.S)[0])
        except (urllib.error.HTTPError, TimeoutError, TypeError, json.JSONDecodeError) as e:
            print(f'retry {n}: {e}', file=sys.stderr, flush=True); time.sleep(15 * (n + 1))
    raise SystemExit('gemini: gave up after retries')

items = []
for i, (k, segs) in enumerate(clusters):
    d = next((draft[s] for s in segs if s in draft), None)
    if d: items.append({'i': i, 'refs': segs, 'image': d['image'][:700], 'evameva': d['evameva'][:700]})
out = []
for b in range(0, len(items), 5):
    chunk = items[b:b + 5]
    prompt = ('You classify similes of the Pali Suttas. Each item has the image part (seyyathāpi …) and the answer part '
              '(evameva …). For each item return {"i": <i>, "term": <the ONE term from TERMS that the answer part explains, '
              'copied exactly; "" if none fits>, "image": <the image as a short Pali phrase, 3–10 words, taken from the image '
              'part verbatim, nominative where possible>, "note": <5–12 English words: what the simile shows>}. '
              'Pali only in "image". Do not invent terms. Return a JSON array.\n\nTERMS: ' + ' · '.join(terms) +
              '\n\nITEMS:\n' + json.dumps([{x: c[x] for x in ('i', 'image', 'evameva')} for c in chunk], ensure_ascii=False))
    for a in ask(prompt):
        c = next(c for c in chunk if c['i'] == a['i'])
        out.append({**a, 'refs': c['refs'], 'n': len(c['refs']), 'evameva': c['evameva'][:200]})
    print(f'batch {b} done', file=sys.stderr, flush=True)
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
