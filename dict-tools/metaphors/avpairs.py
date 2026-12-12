# Ariya-vinaya pairs both ways -> column V of «Mapping Pali-Rus»: "name = what it names — refs" in both rows (owner 24.11.2026:
# «Рунна это в ария винае гита… нажал на гита — показаться, что это руна… как пара»)
import csv, json, re, subprocess, sys, urllib.request
SID = '1s7n7ogJhdtSIweVO9aad63_k7lWrZgyPRUFg34AobMg'
r = list(csv.reader(urllib.request.urlopen(f'https://docs.google.com/spreadsheets/d/{SID}/export?format=csv&gid=0').read().decode().splitlines()))
row_of = {row[1].strip(): n for n, row in enumerate(r, 1) if n > 2 and row[1].strip()}
six = [('cakkhu', '1.4', '8.8'), ('sota', '2.2', '8.9'), ('ghāna', '2.2', '8.10'), ('jivhā', '2.3', '8.11'), ('kāya', '2.2', '8.12'), ('mano', '2.7', '8.13')]
P = []  # (name row, other rows, name, what, refs)
for w, a, b in six:
    P.append(('samudda', [w], 'samudda', f'{w} (purisassa samuddo)', [f'sn35.228:{a}']))
    P.append(('loka', [w], 'loka', f'{w} (lokasmiṁ lokasaññī hoti lokamānī)', [f'sn35.116:{b}']))
for w, ref in [('rūpa', '1.4'), ('sadda', '2.1'), ('gandha', '2.1'), ('rasa', '2.1'), ('phoṭṭhabba', '2.1'), ('dhamma', '2.1')]:
    P.append(('samudda', [w], 'samudda', f'{w} (…viññeyyā iṭṭhā kantā manāpā piyarūpā kāmūpasaṁhitā rajanīyā)', [f'sn35.229:{ref}']))
P += [
    ('loka', ['palokadhamma'], 'loka', 'palokadhamma', ['sn35.84:2.3', 'sn35.84:2.8']),
    ('loka', ['kāmaguṇā'], 'loka', 'pañca kāmaguṇā', ['an9.38:5.1', 'an9.38:5.8']),
    ('andu, bandhana', ['kāmaguṇā'], 'andu, bandhana', 'pañca kāmaguṇā', ['dn13:27.1', 'dn13:27.8']),
    ('āvaraṇa, nīvaraṇa, onāhana, pariyonāhana', ['nīvaraṇa'], 'āvaraṇa, nīvaraṇa, onāhana, pariyonāhana', 'pañca nīvaraṇā', ['dn13:30.1', 'dn13:30.4']),
    ('kāma, kāmaguṇā', ['saṅkapparāga', 'kāma'], 'kāma', 'saṅkapparāga (saṅkapparāgo purisassa kāmo)', ['an6.63:8.10', 'an6.63:8.12']),
    ('kaṇṭaka', ['piyarūpa sātarūpa'], 'kaṇṭaka', 'yaṁ loke piyarūpaṁ sātarūpaṁ', ['sn35.244:4.3']),
    ('ruṇṇa; ummattaka; komāraka', ['gīta'], 'ruṇṇa', 'gīta', ['an3.107:1.1']),
    ('ruṇṇa; ummattaka; komāraka', ['nacca'], 'ummattaka', 'nacca', ['an3.107:1.2']),
    ('ruṇṇa; ummattaka; komāraka', ['dantavidaṁsakahasita'], 'komāraka', 'ativelaṁ dantavidaṁsakahasita', ['an3.107:1.3']),
    ('lohita', ['mātuthañña'], 'lohita', 'mātuthañña', ['mn38:27.4']),
    ('vuddhi', [], 'vuddhi', 'yo accayaṁ accayato disvā yathādhammaṁ paṭikaroti, āyatiṁ saṁvaraṁ āpajjati',
     [x for x in re.split(r',\s*', r[row_of['vuddhi'] - 1][8]) if ':' in x]),
    ('maraṇa; maraṇamatta dukkha', [], 'maraṇa', 'yo sikkhaṁ paccakkhāya hīnāyāvattati', ['mn105:22.1', 'sn20.10:3.5']),
    ('maraṇa; maraṇamatta dukkha', [], 'maraṇamatta dukkha', 'aññataraṁ saṅkiliṭṭhaṁ āpattiṁ āpajjati', ['mn105:22.2', 'sn20.10:3.6']),
    ('vadha', [], 'vadha', 'yaṁ na tathāgato vattabbaṁ anusāsitabbaṁ maññati', ['an4.111:4.9']),
]
key = lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]
cells, created = {}, {}
last = max(int(x[0]) for x in r[2:] if x and x[0].isdigit())
for named, others, name, what, refs in P:
    item = f"{name} = {what} — {', '.join(sorted(refs, key=key))}"
    for t in [named] + others:
        if t not in row_of:
            n = len(r) + 1 + len(created); created[n] = [str(last + 1 + len(created)), t]; row_of[t] = n
        lst = cells.setdefault(row_of[t], [])
        if item not in lst: lst.append(item)
data = []
for n, items in sorted(cells.items()):
    cell = '; '.join(items)
    print(n, created[n][1] + ' (new)' if n in created else r[n - 1][1], '::', cell[:200])
    if n in created:
        row = [''] * 22; row[0], row[1] = created[n]; row[17] = 'Added for ariyassa vinaye pairs, 24.11.2026'; row[21] = cell
        data.append({'range': f'A{n}:V{n}', 'values': [row]})
    else:
        data.append({'range': f'V{n}', 'values': [[cell]]})
data.append({'range': 'V2', 'values': [['Ariyassa vinaye pairs (name = what it names — refs), in both rows']]})
if 'go' in sys.argv:
    tok = subprocess.check_output(['python3', '/root/work/metaphors/gtok.py']).decode().strip()
    q = urllib.request.Request(f'https://sheets.googleapis.com/v4/spreadsheets/{SID}/values:batchUpdate',
        json.dumps({'valueInputOption': 'RAW', 'data': data}).encode(), headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    print('written cells:', json.load(urllib.request.urlopen(q))['totalUpdatedCells'])
