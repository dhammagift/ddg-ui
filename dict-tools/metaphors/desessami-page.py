# Review page: the definitions after "desessāmi … Katama X?" whose X has no row in the sheet (Pali + DG ru translation).
import json, re, glob, html, os
S = '/tmp/claude-0/-var-www-dg-node-test/9d728a09-d6eb-465f-9e1c-6356405fbc0c/scratchpad/glossary.json'
G = json.load(open(S))['terms']
st = lambda w: re.sub(r'(ānaṁ|assa|ena|āni|ehi|esu|[aāiīuūeoṁ])+$', '', w.lower())
terms = {st(t['pali'].split(',')[0].split()[-1]) for t in G if t.get('pali')}
refs = {w.lstrip('/').split(':')[0] for t in G for w in ((t.get('canon') or {}).get('where') or []) + ((t.get('canon') or {}).get('patterns') or [])}
def ru(f):
    for tr in ('o', 'sv', 'khantibalo', 'narinyanievmenenko'):   # DG's own first, then the others the site shows
        p = f.replace('/root/rename/sc-data/sc_bilara_data/root/pli/ms/', f'/root/sc-translation/ru/{tr}/').replace('_root-pli-ms', f'_translation-ru-{tr}')
        if os.path.exists(p): return json.load(open(p)), tr
    return {}, ''
items, seen = [], set()
for x in json.load(open('/root/work/metaphors/desessami.json')):
    q = x['katama']; sid = x['seg'].split(':')[0]
    if not q or sid in refs or x['inGlossary']: continue
    head = re.sub(r'^(Katam\w*|Kathañca|Kiñca)\s*(ca|kho|pana)?\s*(so|sā|taṁ)?,?\s*(bhikkhave|bhikkhu|āvuso|ānanda|brāhmaṇa|gahapatayo|gahapati)?,?\s*', '', q).rstrip('?')
    if any(st(w) in terms for w in re.findall(r'\w+', head) if len(st(w)) > 2): continue
    d = json.load(open(x['file'])); r, tr = ru(x['file']); ks = list(d); i = ks.index(x['seg'])
    seg = []
    for k in ks[i:i + 30]:
        seg.append(k)
        if k != ks[i] and re.search(r'vuccati|vuccanti|nāma hoti|idaṁ kho|ayaṁ kho', d[k]) and len(seg) > 3: break
    key = (head[:30], tuple(d[k] for k in seg[2:5]))
    if key in seen: continue
    seen.add(key)
    title = d.get(ks[0], '') + ' ' + d.get(next((k for k in ks if k.endswith(':0.3') or k.endswith(':0.2')), ''), '')
    items.append({'head': head.split(' …')[0].split('|')[0].strip(), 'sid': sid, 'seg': x['seg'], 'tr': tr, 'title': d.get(sid + ':0.3', '') or d.get(sid + ':0.2', ''),
                  'lines': [(k, d[k].strip(), (r.get(k) or '').strip()) for k in seg]})
print(len(items))
json.dump(items, open('/root/work/metaphors/desessami-new.json', 'w'), ensure_ascii=False, indent=1)
for it in items: print(it['sid'], '|', it['head'][:50], '|', len(it['lines']))
