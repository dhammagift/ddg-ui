# For every "desessāmi … Katama X?" place: the sheet term X (by its Pali, col B, or its forms, col L) and whether the
# sutta is already in X's definition refs (col I). Prints the proposed additions; writes nothing.
import json, re, subprocess, urllib.request, urllib.parse
tok = subprocess.run(['python3', '/root/work/metaphors/gtok.py'], capture_output=True, text=True).stdout.strip()
rng = urllib.parse.quote("'Translation Terms based of suttas and vinaya'!A1:U900")
rows = json.load(urllib.request.urlopen(urllib.request.Request(
    f'https://sheets.googleapis.com/v4/spreadsheets/1s7n7ogJhdtSIweVO9aad63_k7lWrZgyPRUFg34AobMg/values/{rng}',
    headers={'Authorization': 'Bearer ' + tok})))['values']
st = lambda w: re.sub(r'(ānaṁ|assa|ena|āni|ehi|esu|[aāiīuūeoṁ])+$', '', w.lower().replace('ṃ', 'ṁ'))
terms = []   # (stems tuple, row no, pali, refs)
for i, r in enumerate(rows[2:], 3):
    r += [''] * 12
    for name in [r[1]]:   # col B only: col L holds related compounds, not just forms
        s = tuple(st(w) for w in re.findall(r'\w+', name))
        if s and all(len(x) >= 3 for x in s): terms.append((s, i, r[1].strip(), r[8]))
out = {}
for x in json.load(open('desessami.json')):
    q = x['katama']
    if not q: continue
    qs = [st(w) for w in re.findall(r'\w+', q)]
    # the defined phrase itself: each "katama… X" part of the question without the question words and vocatives
    SKIP = {'katam', 'kat', 'kath', 'kathañc', 'kiñc', 'c', 'kh', 'pan', 's', 't', 'bhikkhav', 'bhikkh', 'āvus', 'ānand',
            'brāhmaṇ', 'gahapat', 'nu', 'hot', 'gahapatay', 'katamañc', 'kiṁ', 'bhant', 'añc', 'aṁ', 'ā', 'o', 'e', 'cāvus', 'cānand'}
    parts = [tuple(w for w in (st(v) for v in re.findall(r'\w+', part)) if w not in SKIP) for part in re.split(r',|katam', q)]
    sid = x['seg'].split(':')[0]
    for ph in parts:   # each defined phrase on its own; the sheet row is the phrase itself, else "<row> dhammā"
        hit = [t for t in terms if t[0] == ph] or [t for t in terms if ph == t[0] + ('dhamm',)]
        for s, i, pali, refs in hit[:1]:
            if re.search(r'(^|[\s,])' + re.escape(sid) + r'(:|\b)', refs): continue
            out.setdefault((i, pali, refs), []).append(x['seg']); print('   ', pali, '<-', x['seg'], q[:70])
    continue
    # the question's own segment: the first segment after the promise that holds the question
    d = json.load(open(x['file']))
    ks = list(d); j = ks.index(x['seg'])
    seg = next(k for k in ks[j:j + 13] if q[:25] in d[k] or d[k].strip().startswith(q[:15]))
    out.setdefault((i, pali, refs), []).append(seg); print('   ', pali, '<-', seg, q[:70])
for (i, pali, refs), segs in sorted(out.items()):
    print(f'{i:4} {pali[:28]:28} | было: {refs[:70] or "—"}\n     {"":28} | +    {", ".join(dict.fromkeys(segs))}')
print(sum(len(dict.fromkeys(v)) for v in out.values()), 'refs to', len(out), 'terms')
