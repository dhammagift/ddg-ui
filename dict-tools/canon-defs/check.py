import json,sys,re,glob
seg={}
for l in open('an3-61-100.txt'):
    k,t=l.rstrip('\n').split('\t',1); seg[k]=t
for f in sorted(glob.glob('out-*.jsonl')):
    ok=bad=0; items=[]
    for l in open(f):
        l=l.strip().strip(',')
        if not l.startswith('{'): continue
        try: j=json.loads(l)
        except: continue
        good=j.get('seg') in seg and j.get('pali','')[:60].strip('“”‘’ ') in seg[j['seg']]
        ok+=good; bad+=not good; items.append((good,j))
    print(f"== {f}: {len(items)} findings, quote exact {ok}, wrong {bad}")
    for g,j in items: print(' ' if g else '!', j.get('seg'), j.get('type'), j.get('term'), '|', j.get('en','')[:90])
