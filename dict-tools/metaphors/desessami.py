# Canon places "X vo desessāmi [vibhajissāmi]" / "vitthārena vibhaj-": what follows within 12 segments
# (a Katama… question = a definition follows), and whether the place is already a definition ref in the glossary.
import json, glob, re, sys
R = '/root/rename/sc-data/sc_bilara_data/root/pli/ms/sutta/'
files = [f for d in ('dn', 'mn', 'sn', 'an', 'kn/snp', 'kn/iti', 'kn/ud') for f in glob.glob(R + d + '/**/*.json', recursive=True)]
G = json.load(open('/tmp/claude-0/-var-www-dg-node-test/9d728a09-d6eb-465f-9e1c-6356405fbc0c/scratchpad/glossary.json'))['terms']
refs = {}
for t in G:
    for w in (t.get('canon') or {}).get('where') or []:
        refs.setdefault(w.lstrip('/').split(':')[0], []).append(t['pali'])
out = []
for f in files:
    d = json.load(open(f)); ks = list(d)
    for i, k in enumerate(ks):
        v = d[k]
        if not re.search(r'desessāmi|vibhajissāmi|vitthārena (atthaṁ )?vibhaj', v): continue
        nxt = ' | '.join(d[x].strip() for x in ks[i+1:i+13])
        q = re.search(r'(Katam\w*[^?]*\?|Kathañca[^?]*\?|Kiñca[^?]*\?)', nxt)
        sid = k.split(':')[0]
        out.append({'file': f, 'seg': k, 'line': v.strip(), 'katama': q.group(1) if q else '', 'inGlossary': refs.get(sid, [])})
json.dump(out, open('/root/work/metaphors/desessami.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'places;', sum(bool(o['katama']) for o in out), 'with Katama… after;',
      sum(bool(o['katama']) and not o['inGlossary'] for o in out), 'of those not a glossary ref yet')
