import json, re, subprocess, html, unicodedata
seen = {}
bad = 0
for l in open('out-an3-101-140.jsonl', encoding='utf-8'):
    j = json.loads(l); sid, sub = j['seg'].split(':')
    if sid not in seen:
        h = subprocess.run(['curl', '-s', f'https://dhamma.gift/{sid}?lang=en'], capture_output=True, text=True).stdout
        seen[sid] = h
    h = seen[sid]
    m = re.search(r'<span id="' + re.escape(sub) + r'"><span class="pli-lang[^"]*"[^>]*>(.*?)</span>', h, re.S)
    if not m: print('NOSEG', j['seg']); bad += 1; continue
    t = re.sub(r'<font class="variant.*?</font>', '', m.group(1), flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    ok = unicodedata.normalize('NFC', j['pali']) in unicodedata.normalize('NFC', t)
    if not ok: bad += 1; print('DIFF', j['seg'], '|', j['pali'][:60], '|', t[:120])
print('live check bad =', bad)
