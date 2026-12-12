import json, html
E = html.escape
items = json.load(open('/root/work/metaphors/desessami-new.json'))
cards = []
for n, it in enumerate(items, 1):
    rows = []
    for j, (k, pa, ru) in enumerate(it['lines']):
        rows.append(f'<div class="ln"><a class="sg" href="https://dhamma.gift/{k}" target="_blank">{E(k.split(":")[1])}</a>'
                    f'<p class="pa">{E(pa)}</p>' + (f'<p class="ru">{E(ru)}</p>' if ru else '') + '</div>')
    head, rest = ''.join(rows[:8]), ''.join(rows[8:])
    more = f'<details><summary>ещё {len(rows) - 8} строк</summary>{rest}</details>' if rest else ''
    cards.append(f'''<article class="card" id="i{n}">
<header><span class="no">{n}</span><h2>{E(it["head"])}</h2>
<a class="ref" href="https://dhamma.gift/{it["seg"]}" target="_blank">{E(it["sid"].upper().replace("SN", "SN ").replace("AN", "AN "))} · {E(it["title"])} ↗</a>{f'<span class="tr">перевод: {"DG" if it["tr"] == "o" else E(it["tr"])}</span>' if it["tr"] else '<span class="tr">перевода нет</span>'}</header>
<div class="text">{head}{more}</div>
<div class="reply" data-id="{E(it["sid"])}" data-title="{E(it["head"])}">
<button data-c="строка">Завести строку</button><button data-c="интересно">Интересно</button><button data-c="не нужно">Не нужно</button>
<textarea rows="2" placeholder="Комментарий"></textarea><button class="send">Отправить</button><span class="st"></span></div>
</article>''')
page = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Изложу и разберу</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=Literata:opsz,wght@7..72,500;7..72,650&display=swap" rel="stylesheet">
<style>
:root {{ --bg:#f6f5f1; --surface:#fff; --ink:#1b1a17; --ink-2:#55524a; --ink-3:#8a867b; --line:#e4e1d8; --accent:#9a5b12; --accent-soft:#f6ead8;
  --f-d:"Literata",Georgia,serif; --f-b:"IBM Plex Sans",system-ui,sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#14130f; --surface:#1d1c17; --ink:#efece4; --ink-2:#bdb8ab; --ink-3:#8d887b; --line:#2f2d26; --accent:#e0a458; --accent-soft:#33281a; color-scheme:dark; }} }}
:root[data-theme="dark"] {{ --bg:#14130f; --surface:#1d1c17; --ink:#efece4; --ink-2:#bdb8ab; --ink-3:#8d887b; --line:#2f2d26; --accent:#e0a458; --accent-soft:#33281a; color-scheme:dark; }}
* {{ box-sizing:border-box }} body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.55 var(--f-b) }}
main {{ max-width:860px; margin:0 auto; padding:32px 16px 80px }}
h1 {{ font:650 2rem/1.2 var(--f-d); margin:0 0 12px }} .lead {{ color:var(--ink-2); margin:0 0 8px }} .lead i {{ font-family:var(--f-d) }}
nav {{ display:flex; flex-wrap:wrap; gap:6px; margin:20px 0 28px }} nav a {{ font:500 .9rem var(--f-d); padding:3px 10px; border:1px solid var(--line); border-radius:999px; color:var(--ink-2); text-decoration:none; background:var(--surface) }}
nav a:hover {{ border-color:var(--accent); color:var(--accent) }}
.card {{ background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:18px 18px 14px; margin:0 0 18px }}
.card header {{ display:flex; flex-wrap:wrap; align-items:baseline; gap:6px 12px; margin-bottom:10px }}
.no {{ color:var(--ink-3); font-size:.85rem }} h2 {{ font:650 1.35rem/1.25 var(--f-d); margin:0; color:var(--accent) }}
.ref {{ margin-left:auto; color:var(--ink-3); font-size:.88rem; text-decoration:none }} .tr {{ flex-basis:100%; text-align:right; color:var(--ink-3); font-size:.8rem; margin-top:-4px }} .ref:hover {{ color:var(--accent) }}
.ln {{ display:grid; grid-template-columns:3.2em 1fr; column-gap:8px; padding:4px 0; border-top:1px dashed var(--line) }}
.sg {{ grid-row:span 2; color:var(--ink-3); font-size:.78rem; text-decoration:none; padding-top:3px }}
.pa {{ margin:0; font-family:var(--f-d) }} .ru {{ margin:0; color:var(--ink-2); font-size:.93rem }}
details summary {{ cursor:pointer; color:var(--accent); font-size:.9rem; padding:6px 0 }}
.reply {{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin-top:12px; padding-top:10px; border-top:1px solid var(--line) }}
.reply button {{ font:inherit; font-size:.88rem; padding:4px 10px; border-radius:8px; border:1px solid var(--line); background:var(--bg); color:var(--ink); cursor:pointer }}
.reply button.on {{ background:var(--accent-soft); border-color:var(--accent); color:var(--accent) }}
.reply textarea {{ flex:1 1 100%; font:inherit; font-size:.93rem; padding:6px 8px; border-radius:8px; border:1px solid var(--line); background:var(--bg); color:var(--ink) }}
.reply .send {{ background:var(--accent); color:var(--surface); border-color:var(--accent) }} .st {{ color:var(--ink-3); font-size:.85rem }}
</style></head><body><main>
<h1>Изложу и разберу</h1>
<p class="lead">Места, где Будда говорит <i>«X vo, bhikkhave, desessāmi… Taṁ suṇātha»</i>, а затем спрашивает <i>«Katamo ca X?»</i> и сам отвечает. Обещание <i>desessāmi</i> — не определение, но за ним почти всегда идёт определение.</p>
<p class="lead">Таких мест в DN, MN, SN, AN, Snp, Iti, Ud — 181. Здесь {len(items)} из них: определения слов, у которых нет строки в таблице и ссылка не стоит ни в «опред.», ни в «patterns». Текст — пали MS и русский перевод: DG, где он есть, иначе SV (подписано у каждой); номер строки ведёт на сайт.</p>
<nav>{"".join(f'<a href="#i{n}">{E(it["head"][:28])}</a>' for n, it in enumerate(items, 1))}</nav>
{"".join(cards)}
</main><script>
document.querySelectorAll('.reply').forEach(box => {{
  let choice = '';
  box.querySelectorAll('button[data-c]').forEach(b => b.onclick = () => {{ box.querySelectorAll('button[data-c]').forEach(x => x.classList.remove('on')); b.classList.add('on'); choice = b.dataset.c; }});
  box.querySelector('.send').onclick = async () => {{
    const st = box.querySelector('.st'), text = box.querySelector('textarea').value.trim();
    if (!choice && !text) {{ st.textContent = 'Выберите вариант или напишите'; return; }}
    try {{
      const r = await fetch('/api/app-log', {{ method: 'POST', body: JSON.stringify([{{ kind: 'dg-desessami', id: box.dataset.id, title: box.dataset.title, choice, text }}]) }});
      st.textContent = r.ok ? 'Отправлено ✓' : 'Ошибка ' + r.status;
    }} catch (e) {{ st.textContent = 'Нет связи'; }}
  }};
}});
</script></body></html>'''
open('/var/www/dg-node-test/siteroot/reviews/2026-11-28-desessami.html', 'w').write(page)
print(len(page))
