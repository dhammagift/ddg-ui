# Writes the adhivacana metaphors into «Mapping Pali-Rus»: a new column T «Metaphors» on the meaning's row,
# new rows for meanings the sheet does not have (owner 2026-11-21: definition / ariyassa vinaye / metaphors).
import csv, json, re, subprocess, sys, urllib.request
SID = '1s7n7ogJhdtSIweVO9aad63_k7lWrZgyPRUFg34AobMg'
MAP = {'ajjhattikāni āyatanāni': 'āyatana', 'bāhirāni āyatanāni': 'āyatana', 'orambhāgiyāni saṁyojanāni': 'orambhāgiya', 'vīriyārambha': 'vīriya',
       'pañcupādānakkhandhā': 'pañcupādānakkhandha', 'samaṇabrāhmaṇā': 'samaṇa', 'sakkāya': 'sakkāyo', 'arahant': 'arahaṁ',
       'kāyagatā sati': 'kāyagatāsati', 'sārīrikā dukkhā vedanā': 'dukkhā vedanā'}
key = lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]
def lemma(im):
    im = im.strip(' ‘’“”"').rstrip(',;').replace('’', '').strip(); im = im[:1].lower() + im[1:]
    if ' ' in im or ',' in im: return re.sub(r'n$', 'ṁ', im)
    return re.sub(r'o$', 'a', re.sub(r'(an|aṁ)$', 'a', im))
by = {}
for s, img, g, lem in json.load(open('adhivacana-pairs.json')):
    for l in ([x.strip() for x in lem.split(',')] if lem == 'samatha, vipassanā' else [MAP.get(lem, lem)]):
        by.setdefault(l, {}).setdefault(lemma(img), []).append(s)
cell = lambda l: 'adhivacana: ' + '; '.join(f"{i} — {', '.join(sorted(set(r), key=key))}" for i, r in by[l].items())
r = list(csv.reader(open('sheet.csv')))
row_of = {row[1].strip(): n for n, row in enumerate(r, 1) if n > 2 and row[1].strip()}
data = [{'range': 'T2', 'values': [['Metaphors (adhivacana; later seyyathāpi/evameva, yathā, no formula)']]}]
new = []
for l in by:
    if l in row_of: data.append({'range': f'T{row_of[l]}', 'values': [[cell(l)]]})
    else: new.append(l)
num = max(int(x[0]) for x in r[2:] if x[0].isdigit())
start = len(r) + 1
for k, l in enumerate(new):
    row = [''] * 20; row[0] = str(num + 1 + k); row[1] = l; row[17] = 'Added for metaphors (adhivacana), 21.11.2026'; row[19] = cell(l)
    data.append({'range': f'A{start + k}:T{start + k}', 'values': [row]})
print(len(by), 'meanings:', len(by) - len(new), 'existing rows,', len(new), 'new rows:', ', '.join(new))
print(cell('kāma')[:200])
if 'go' in sys.argv:
    tok = subprocess.check_output(['python3', 'gtok.py']).decode().strip()
    q = urllib.request.Request(f'https://sheets.googleapis.com/v4/spreadsheets/{SID}/values:batchUpdate',
        json.dumps({'valueInputOption': 'RAW', 'data': data}).encode(), headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    print('written cells:', json.load(urllib.request.urlopen(q))['totalUpdatedCells'])
