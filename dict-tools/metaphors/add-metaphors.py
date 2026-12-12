# Appends metaphor items to «Mapping Pali-Rus» column T: add-metaphors.py items.json [go]
# items.json: [[term, kind, text, [refs]], ...]; an item already there (same kind+text) is left alone.
import csv, json, re, subprocess, sys, urllib.request
# col=U writes another column of the same format (default T = Metaphors)
COL = next((a[4:] for a in sys.argv if a.startswith('col=')), 'T'); CI = ord(COL) - 65
SID = '1s7n7ogJhdtSIweVO9aad63_k7lWrZgyPRUFg34AobMg'
key = lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]
csv_url = f'https://docs.google.com/spreadsheets/d/{SID}/export?format=csv&gid=0'
r = list(csv.reader(urllib.request.urlopen(csv_url).read().decode().splitlines()))
row_of = {row[1].strip(): n for n, row in enumerate(r, 1) if n > 2 and row[1].strip()}
cur = {n: (row[CI] if len(row) > CI else '') for n, row in enumerate(r, 1)}
def parse(cell):
    groups = {}
    for g in [x for x in re.split(r'\s+\|\s+', cell) if x.strip()]:
        k, _, rest = g.partition(':'); groups.setdefault(k.strip(), []).extend(i.strip() for i in rest.split('; ') if i.strip())
    return groups
# The Noble discipline's own namings ("Neso ariyassa vinaye samuddo… cakkhu purisassa samuddo", SN 35.228) are not
# metaphors (owner 24.11.2026: mark all of them, the rest may be metaphors). Their list is the sheet itself: rows of
# Definition type (S) "special: ariyassa vinaye", the word in B, its texts in I. An item on one of those texts whose
# image names that word is left out of column T and printed.
def stem(w): return re.sub(r'[aāiīuūeoṁ]+$', '', w.lower())
AV = {}
for row in r[2:]:
    if len(row) > 18 and row[18].strip() == 'special: ariyassa vinaye':
        words = [stem(w) for w in re.split(r'[,;]\s*|\s+', row[1]) if len(stem(w)) >= 3]
        for ref in re.findall(r'[a-z][\w.-]*\d(?=:)', row[8]): AV.setdefault(ref, set()).update(words)
def ariya_vinaya(ref, text):
    # the word with an ending, not any string that starts like it (andu ≠ andhakāre)
    return any(re.search(w + r'(?:[aāiīuūeoṁ]|assa|ssa|ena|āni|ehi|esu|ānaṁ)*\b', text.lower()) for w in AV.get(ref.split(':')[0], ()))
new = {}
created = {}
for term, kind, text, refs in json.load(open(sys.argv[1])):
    if COL == 'T':
        bad = [x for x in refs if ariya_vinaya(x, text)]
        if bad: print(f'ariyassa vinaye, left out: {term} {text} {bad}')
        refs = [x for x in refs if x not in bad]
        if not refs: continue
    if term not in row_of:
        # a meaning the sheet does not have yet: a new row at the end, Russian left for the owner
        n = len(r) + 1 + len(created)
        num = max(int(x[0]) for x in r[2:] if x[0].isdigit()) + 1 + len(created)
        row_of[term] = n; cur[n] = ''; created[n] = [str(num), term]
    n = row_of[term]
    g = new.setdefault(n, parse(cur[n]))
    item = f"{text} — {', '.join(sorted(dict.fromkeys(refs), key=key))}"
    if not any(i.split(' — ')[0] == text for i in g.get(kind, [])): g.setdefault(kind, []).append(item)
data = []
for n, g in new.items():
    cell = ' | '.join(f"{k}: {'; '.join(v)}" for k, v in g.items())
    print(f'row {n} {created[n][1] if n in created else r[n-1][1]}{" (new)" if n in created else ""}: {cell[-220:]}')
    if n in created:
        row = [''] * (CI + 1); row[0], row[1] = created[n]; row[17] = 'Added for metaphors, 22.11.2026'; row[CI] = cell
        data.append({'range': f'A{n}:{COL}{n}', 'values': [row]})
    else:
        data.append({'range': f'{COL}{n}', 'values': [[cell]]})
if 'go' in sys.argv:
    tok = subprocess.check_output(['python3', '/root/work/metaphors/gtok.py']).decode().strip()
    q = urllib.request.Request(f'https://sheets.googleapis.com/v4/spreadsheets/{SID}/values:batchUpdate',
        json.dumps({'valueInputOption': 'RAW', 'data': data}).encode(), headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    print('written cells:', json.load(urllib.request.urlopen(q))['totalUpdatedCells'])
