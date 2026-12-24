// Redesign shell: screens, history rail / panels, favorites, word actions.
// Search, external dictionaries and settings persistence stay in extra.js / home.js.
(function () {
  const B = document.body;
  const isRu = document.documentElement.lang === 'ru';
  const T = isRu
    ? { fav: 'В избранное', unfav: 'Убрать из избранного', copied: 'Скопировано', linkCopied: 'Ссылка скопирована', noFav: 'пока пусто', noHist: 'пока пусто', removeHist: 'Удалить из истории' }
    : { fav: 'Add to favorites', unfav: 'Remove from favorites', copied: 'Copied', linkCopied: 'Link copied', noFav: 'nothing yet', noHist: 'nothing yet', removeHist: 'Remove from history' };
  const mobile = () => matchMedia('(max-width: 767.98px)').matches;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

  const getHist = () => readStored('history-list', []);
  const setHist = (l) => localStorage.setItem('history-list', JSON.stringify(l));
  const getFav = () => readStored('fav-list', []);
  const setFav = (l) => localStorage.setItem('fav-list', JSON.stringify(l));
  const currentWord = () => ($('search-box')?.value || '').trim();
  const notify = (t) => typeof showBubbleNotification === 'function' && showBubbleNotification(t);

  // ---- rendering ---------------------------------------------------------
  function row(w, withStar, delType) {
    const cur = w === currentWord() && B.dataset.screen === 'entry';
    const on = getFav().includes(w);
    const del = delType === 'hist'
      ? `<button class="delmark" type="button" title="${T.removeHist}" data-delhist="${esc(w)}"><i class="gi i-fa-xmark"></i></button>`
      : delType === 'fav'
      ? `<button class="delmark" type="button" title="${T.unfav}" data-delfav="${esc(w)}"><i class="gi i-fa-xmark"></i></button>`
      : '';
    const star = withStar
      ? `<button class="favmark" type="button" aria-pressed="${on}" title="${on ? T.unfav : T.fav}" data-fav="${esc(w)}"><i class="fa-${on ? 'solid' : 'regular'} fa-star"></i></button>`
      : '';
    return `<li><a href="#" data-word="${esc(w)}"${cur ? ' aria-current="true"' : ''}>${esc(w)}</a>${del}${star}</li>`;
  }

  function removeHist(w) {
    setHist(getHist().filter((x) => x !== w));
    paintHist();
  }

  function removeFav(w) {
    setFav(getFav().filter((x) => x !== w));
    paintHist();
  }

  function paintHist() {
    const hist = getHist(), fav = getFav();
    const favHtml = fav.map((w) => row(w, true, 'fav')).join('');
    const histHtml = hist.map((w) => row(w, true, 'hist')).join('');
    for (const id of ['rail-fav', 'fav-list']) { const el = $(id); if (el) { el.innerHTML = favHtml; el.dataset.empty = T.noFav; } }
    for (const id of ['rail-list', 'hist-list']) { const el = $(id); if (el) { el.innerHTML = histHtml; el.dataset.empty = T.noHist; } }
    const chips = $('chips');
    if (chips) {
      chips.innerHTML = hist.slice(0, 14).map((w) => `<a href="#" data-word="${esc(w)}">${esc(w)}</a>`).join('');
      $('recents').hidden = hist.length === 0;
    }
    $('favbtn')?.setAttribute('aria-pressed', String(fav.includes(currentWord())));
    if (typeof toggleClearHistoryButton === 'function') toggleClearHistoryButton();
  }
  window.paintHist = paintHist;

  // Back to "/" (home.js popstate): the start screen, not the last word under the bare address.
  window.dgShowStart = () => {
    if (typeof searchSeq !== 'undefined') searchSeq++; // drop an answer still on its way (extra.js)
    B.dataset.screen = 'start';
    const sb = $('search-box'); if (sb) sb.value = '';
    if (typeof updateDocumentTitle === 'function') updateDocumentTitle('');
    updateDgStats('');
    updateDgGloss('');
    paintHist();
  };

  function setWord(q) {
    const w = typeof cleanQueryParam === 'function' ? cleanQueryParam(q) : q;
    B.dataset.screen = 'entry';
    const h = $('whead-word'); if (h) h.textContent = w;
    updateDgStats(w);
    updateDgGloss(w);
  }

  // ---- Dhamma.Gift glossary (owner 2026-11-05): the project's own rendering of a key term, in the word's card,
  // under the stats line, then the dictionaries as before. "Defined in": every sutta where the term is defined
  // (dg-docs glossary.json canon.where, the main link first), one link per text, opening the reader at the segment.
  // Only the glossary's terms get it; any other word's card stays as it was.
  // The glossary itself is dg-docs' glossary.json as the dictionary job publishes it next to the reader's DPD files
  // (dg-node build-dpd-dictionary.yml -> /assets/js/standalone-dpd/dg-glossary.json): no copy here (owner 2026-11-13:
  // «максимально в одном месте»; the copy kept by hand stopped at 410 terms).
  // The reader on the site this page belongs to: dhamma.gift (and test.) itself, dict.dhamma.gift -> dhamma.gift.
  const DG_ORIGIN = /(^|\.)dhamma\.gift$/.test(location.hostname) && location.hostname !== 'dict.dhamma.gift' ? location.origin : 'https://dhamma.gift';
  const DG_SITE = DG_ORIGIN + (isRu ? '/ru/' : '/');
  let dgGloss = null;
  const dgGlossKey = (w) => String(w || '').trim().toLowerCase().replace(/ṃ/g, 'ṁ');
  // From the downloaded dictionary when it is there (offline-dpd.js keeps it in Cache Storage «ddg-dict»), else
  // from dhamma.gift (owner 2026-11-14: on the phone when downloaded, from the server otherwise)
  const dgJson = (url) => (window.caches ? caches.match(url).catch(() => null) : Promise.resolve(null))
    .then((r) => r || fetch(url)).then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  function loadDgGloss() {
    if (!dgGloss) dgGloss = dgJson(DG_ORIGIN + '/assets/js/standalone-dpd/dg-glossary.json').then((d) => {
      const m = new Map(), img = new Map(), defOf = new Map();
      let hasForms = false;
      for (const t of d.terms || []) {
        const c = t.canon || {};
        // every place it is defined, the main link first (owner 2026-11-13: all of them)
        const w = [c.link, ...(c.where || [])].filter(Boolean).map((s) => String(s).replace(/^\//, ''));
        const e = {pali: t.pali, ru: t.ru, en: t.en, w, kind: String(t.kind || '').replace(/^special:\s*/, ''), meta: t.metaphors || [], assada: t.assada || []};
        // an inflected form (samuddo -> samudda): the dictionary job adds each term's forms to the file
        if (t.forms) { hasForms = true; for (const f of t.forms) if (!m.has(dgGlossKey(f))) m.set(dgGlossKey(f), e); }
        m.set(dgGlossKey(t.pali), e);
        // a metaphor image (owner 2026-11-21: vammika -> «adhivacana → kāya тело mn23») is found by its own forms
        for (const x of t.metaphors || []) {
          const line = {kind: x.kind, pali: t.pali, ru: String(t.ru || '').split(',')[0].trim(), en: String(t.en || '').split(',')[0].trim(), refs: x.refs || []};
          for (const f of new Set([x.text, ...(x.forms || [])].map(dgGlossKey))) { if (!img.has(f)) img.set(f, []); img.get(f).push(line); }
        }
      }
      // a word inside another term's definition (kāmupādāna -> upādāna): the dictionary job lists them with their forms
      for (const x of d.defOf || []) for (const f of new Set(x.forms.map(dgGlossKey))) { if (!defOf.has(f)) defOf.set(f, []); defOf.get(f).push(...x.of); }
      const look = (word) => m.get(word);
      look.img = (word) => img.get(word) || [];
      look.defOf = (word) => defOf.get(word) || [];
      // the labels come with the file (dg-node scripts/dpd-dg-glossary.py LABELS, the same the reader shows); an older file has none
      look.label = (k, fallback) => ((d.labels || {})[k] || {})[isRu ? 'ru' : 'en'] || fallback;
      look.hasForms = hasForms;
      return look;
    }).catch(() => { dgGloss = null; return () => undefined; }); // the next word tries again
    return dgGloss;
  }
  // asked for with the first letter typed: it came after the DPD answer and pushed what was being read down
  $('search-box')?.addEventListener('input', loadDgGloss, { once: true });
  async function updateDgGloss(word) {
    let box = $('dg-gloss');
    const meta = document.querySelector('#s-entry .meta');
    if (!box && meta) { box = document.createElement('div'); box.id = 'dg-gloss'; box.className = 'dg-gloss'; box.hidden = true; meta.after(box); }
    if (!box) return;
    const want = dgGlossKey(word);
    box.dataset.word = want;
    if (!want) { box.hidden = true; box.innerHTML = ''; return; }
    const look = await loadDgGloss();
    let e = look(want);
    // a file without forms (an older build): the headwords DPD found for the page
    for (let i = 0; !e && !look.hasForms && i < 20 && box.dataset.word === want; i++) {
      const hws = [...document.querySelectorAll('#summary-results .summary-link')].map((a) => dgGlossKey(a.textContent.trim().replace(/\s+\d+(\.\d+)?$/, '')));
      if (hws.length) { e = hws.map(look).find(Boolean); break; }
      await new Promise((r) => setTimeout(r, 300));
    }
    if (box.dataset.word !== want) return;              // the reader has moved on to another word
    // a line about the word itself is not shown on its own card
    const notSelf = (l) => !e || dgGlossKey(l.pali) !== dgGlossKey(e.pali);
    const ofImg = (look.img ? look.img(want) : []).filter(notSelf);
    const ofDef = (look.defOf ? look.defOf(want) : []).filter(notSelf);
    if (!e && !ofImg.length && !ofDef.length) { box.hidden = true; box.innerHTML = ''; return; }
    const lab = (k, fallback) => (look.label ? look.label(k, fallback) : fallback);
    const segLinks = (segs) => {
      const seen = new Set(), out = [];
      for (const seg of segs) {
        const text = seg.split(':')[0];
        if (seen.has(text)) continue;
        seen.add(text);
        out.push(`<a class="dg-gloss-seg" href="${esc(DG_SITE + seg)}" target="_blank" rel="noopener" title="${esc(seg)}">${esc(text)}</a>`);
      }
      return out.join('');
    };
    let html = '';
    if (e) {
      const links = segLinks(e.w);
      html += `<div class="dg-gloss-m">${esc(isRu ? e.ru : e.en)}</div>` +
        // a special definition (ariyassa vinaye...) says so by its Pali phrase instead of «Defined in» (as in the reader)
        (links ? `<div class="dg-gloss-def"><span>${e.kind ? `<i>${esc(e.kind)}</i>:` : (isRu ? 'Определение в:' : 'Defined in:')}</span>${links}</div>` : '');
      // one collapsed line - label, how many, a preview - that opens to each item with its kind and suttas
      const block = (label, items, prev) => items.length ? `<details class="dg-gloss-meta"><summary><i>${esc(label)}</i> <span class="dg-gloss-n">${items.length}</span> ` +
        (prev ? `<span class="dg-gloss-prev">${esc(items.map((x) => x.text).join(', '))}</span>` : '') + '</summary>' +
        items.map((x) => `<div class="dg-gloss-def"><span><i>${esc(lab(x.kind, x.kind))}</i> <b>${esc(x.text)}</b></span>${segLinks(x.refs || [])}</div>`).join('') + '</details>' : '';
      // «ko assādo, ko ādīnavo, kiṁ nissaraṇaṁ» (owner 2026-11-21: a kind of definition), then the metaphors with their images
      html += block('Assāda · ādīnava · nissaraṇa', e.assada, false) + block(lab('metaphors', isRu ? 'Метафоры' : 'Metaphors'), e.meta, true);
    }
    // the word is itself an image (what it stands for), then the definitions it is part of; two or more fold into one line
    // that names the terms, as in the reader: «Metaphors with this word (2) → kamma, viññāṇa»
    const ofLines = (lines, key, fallback, kindOf) => {
      const rows = lines.map((l) => `<div class="dg-gloss-def dg-gloss-of"><span><i>${esc(kindOf(l))}</i> → <b>${esc(l.pali)}</b> ${esc(isRu ? l.ru : l.en)}</span>${segLinks(l.refs || [])}</div>`).join('');
      return lines.length < 2 ? rows : `<details class="dg-gloss-meta"><summary><i>${esc(lab(key, fallback))}</i> <span class="dg-gloss-n">${lines.length}</span> ` +
        `<span class="dg-gloss-prev">→ ${esc([...new Set(lines.map((l) => l.pali))].join(', '))}</span></summary>${rows}</details>`;
    };
    html += ofLines(ofImg, 'imagesOf', isRu ? 'Метафоры с этим словом' : 'Metaphors with this word', (l) => lab(l.kind, l.kind)) +
      ofLines(ofDef, 'defsOf', isRu ? 'Входит в определения' : 'In the definitions of', (l) => l.kind || lab('def', isRu ? 'опред.' : 'def.'));
    box.innerHTML = html;
    box.hidden = false;
  }

  // ---- Dhamma.Gift word stats (text/match count next to "Open on Dhamma.Gift") ----
  // Fetched from dg-node's cheap ?fast=1 search endpoint (grep-only counts, no per-sutta
  // file reads — same request the dhamma.gift search UI itself uses on every keystroke).
  // No &scope=all: the endpoint's "default" scope (4 Nikayas + Khuddaka Nikaya) is what we want.
  // Fire-and-forget: never blocks rendering, a stale/slow response for a word the user has
  // since navigated away from is dropped via the token guard below.
  const dgStatsCache = new Map(); // word -> Promise of the rendered stats innerHTML (count + info star)
  let dgStatsToken = 0;

  // resolvedPrefixes -> display name, in the order the API returns them
  const NIKAYA_NAME = isRu
    ? { dn: 'Дигха Никая', mn: 'Мадджхима Никая', sn: 'Самьютта Никая', an: 'Ангуттара Никая',
        ud: 'Удана', snp: 'Сутта Нипата', dhp: 'Дхаммапада', thag: 'Тхерагатха', thig: 'Тхеригатха', iti: 'Итивуттака' }
    : { dn: 'Dīgha Nikāya', mn: 'Majjhima Nikāya', sn: 'Saṃyutta Nikāya', an: 'Aṅguttara Nikāya',
        ud: 'Udāna', snp: 'Sutta Nipāta', dhp: 'Dhammapada', thag: 'Theragāthā', thig: 'Therīgāthā', iti: 'Itivuttaka' };
  const MAIN4 = ['dn', 'mn', 'sn', 'an'];
  const T2 = isRu
    ? { partial: 'Учитываются совпадения по всему слову и по части слова.', nikayas: 'Никаи', khuddaka: 'Кхуддака Никая', scopeInfo: 'Какие тексты учтены' }
    : { partial: 'Matches the whole word or part of a word.', nikayas: 'Nikāyas', khuddaka: 'Khuddaka Nikāya', scopeInfo: 'What this counts' };

  function dgStatsText(totalFiles, totalMatches) {
    if (isRu) {
      const f = totalFiles % 10 === 1 && totalFiles % 100 !== 11 ? 'текст' : (totalFiles % 10 >= 2 && totalFiles % 10 <= 4 && (totalFiles % 100 < 10 || totalFiles % 100 >= 20)) ? 'текста' : 'текстов';
      const m = totalMatches % 10 === 1 && totalMatches % 100 !== 11 ? 'совпадение' : (totalMatches % 10 >= 2 && totalMatches % 10 <= 4 && (totalMatches % 100 < 10 || totalMatches % 100 >= 20)) ? 'совпадения' : 'совпадений';
      return `${totalFiles} ${f} · ${totalMatches} ${m}`;
    }
    return `${totalFiles} text${totalFiles === 1 ? '' : 's'} · ${totalMatches} match${totalMatches === 1 ? '' : 'es'}`;
  }

  function dgStatsTip(resolvedPrefixes) {
    const names = (p) => p.map((k) => NIKAYA_NAME[k]).filter(Boolean).join(', ');
    const main = resolvedPrefixes.filter((p) => MAIN4.includes(p));
    const rest = resolvedPrefixes.filter((p) => !MAIN4.includes(p));
    const lines = [`<p class="stat-tip-note">${esc(T2.partial)}</p>`];
    if (main.length) lines.push(`<p><b>${main.length} ${esc(T2.nikayas)}:</b> ${esc(names(main))}</p>`);
    if (rest.length) lines.push(`<p><b>${esc(T2.khuddaka)}:</b> ${esc(names(rest))}</p>`);
    return lines.join('');
  }

  function dgStatsHtml(text, tipHtml) {
    if (!tipHtml) return esc(text);
    return `${esc(text)}<button class="stat-star" type="button" aria-label="${esc(T2.scopeInfo)}">*<span class="stat-tip" role="tooltip">${tipHtml}</span></button>`;
  }

  async function updateDgStats(word) {
    const el = $('dg-stats');
    if (!el) return;
    const token = ++dgStatsToken;

    if (!word) { el.innerHTML = ''; el.classList.remove('skel'); return; }

    el.textContent = '';
    el.classList.add('skel');

    try {
      if (!dgStatsCache.has(word)) {
        // metaOnly=1: just the counts (a few hundred bytes instead of the whole first page of
        // results); a server that does not know it yet sends the full answer, read the same way.
        const url = `${DG_ORIGIN}/search?q=${encodeURIComponent(word)}&fast=1&metaOnly=1`;
        dgStatsCache.set(word, fetch(url).then((res) => {
          if (!res.ok) throw new Error('dg-stats: bad response');
          return res.json();
        }).then((json) => {
          const { totalFiles, totalMatches, resolvedPrefixes } = json.metadata || {};
          return totalFiles ? dgStatsHtml(dgStatsText(totalFiles, totalMatches), resolvedPrefixes?.length ? dgStatsTip(resolvedPrefixes) : '') : '';
        }).catch((e) => { dgStatsCache.delete(word); throw e; }));
      }
      const html = await dgStatsCache.get(word);
      if (token !== dgStatsToken) return; // superseded by a newer word, drop this response
      el.classList.remove('skel');
      el.innerHTML = html;
    } catch (e) {
      if (token !== dgStatsToken) return;
      el.classList.remove('skel');
      el.innerHTML = '';
    }
  }

  // ---- popular words typed loosely (owner) ----
  // The ~380 key terms (owner's sheet "Mapping Pali-Rus"): a word typed in plain ASCII that matches one of them
  // without diacritics or with a single/double consonant off (dukha, nibana, kama) gets a hint under the headword -
  // "Did you mean: dukkha →". The word as typed is what is shown and searched (owner: never rewrite the query).
  const POPULAR = ["abhijjhā", "abhiññā", "abhiññāya", "abyāpāda", "adhamma", "ādīnava", "adinnādāna", "adinnādānā veramaṇī", "āhuneyyo", "akāliko", "ākāsadhātu", "ākāsānañcāyatana", "ākiñcaññāyatana", "akusala", "akusala kammapatha", "anabhijjhā", "anāgāmī", "anatta", "anattha", "aṅga", "anicca", "animitta", "añjalikaraṇīyo", "anta", "anuloma", "anunaya", "anusaya", "anuttaraṁ puññakkhettaṁ lokassa", "anuttaro purisadammasārathi", "api", "āpodhātu", "appamāda", "appaṇihita", "appiyehi sampayogo", "apuñña", "arahaṁ", "arati", "ariya", "ariyasacca", "ariyo aṭṭhaṅgiko maggo", "arūparāga", "asaṅkhata", "asappurisa", "asāta", "āsava", "asekha", "assāda", "assāsa", "asubha", "ātāpī", "attha", "avijjā", "avijjānusaya", "āvuso", "āyatana", "ayya", "bala", "bāla", "bhadante", "bhagavā", "bhante", "bhava", "bhavarāgānusaya", "bhavataṇhā", "bhāvetabba", "bhaya", "bhojanīya", "bojjhaṅga", "brahmacariya", "brāhmaṇa", "brahmavihara", "buddho", "byāpāda", "cakkhu", "cattāri ariyasaccāni", "catuttha jhāna", "cetanā", "ceto", "chanda", "chandasamādhippadhānasaṅkhārasamannāgata iddhipāda", "citta", "cittānupassanā", "cittasamādhippadhānasaṅkhārasamannāgata iddhipāda", "dakkhiṇeyyo", "dāna", "dassana", "deva", "devatā", "dhamma", "dhammānudhamma", "dhammānupassanā", "dhammavicaya", "dhātu", "diṭṭhānusaya", "domanassa", "dosa", "dukkha", "dukkhanirodha", "dukkhanirodhagāminī paṭipadā", "dukkhasamudaya", "dukkhata", "dutiya jhāna", "ehi tvaṁ", "ehipassiko", "esanā", "evamevaṁ", "gandha", "gantha", "ghāna", "iddhipāda", "indriya", "iṭṭhā kantā manāpā piyarūpā kāmūpasaṁhitā rajanīyā", "jarā", "jāti", "jhāna", "jhāyatha", "jivhā", "kalyāṇa", "kāma", "kāmacchanda", "kāmaguṇā", "kāmarāgānusaya", "kāmataṇhā", "kāmesumicchācāra", "kāmesumicchācārā veramaṇī", "kamma", "kappa", "karuṇā", "kāya", "kāyagatāsati", "kāyānupassanā", "khādanīya", "khandha", "khaya", "khila", "kilesa", "kusala", "kusala kammapatha", "lobha", "lokavidū", "loko", "macchariyā", "magga", "mahābhūta", "majjhimā paṭipadā", "mala", "māna", "mānānusaya", "manasikāra", "mano", "maraṇa", "māro pāpimā", "mettā", "micchādiṭṭhi", "micchattā", "mitta", "moghapurisa", "moha", "muditā", "mūla", "musāvāda", "musāvādā veramaṇī", "nāma", "nāmarūpa", "ñāṇa", "ñāṇadassana", "nandī", "nandīrāga", "nandīrāgasahagatā", "ñāyappaṭipanno", "nevasaññānāsaññāyatana", "nibbāna", "nibbidā", "nidāna", "nīgha", "nirāmisa", "nirodha", "nissaraṇa", "nissita", "nīvaraṇa", "ogha", "opaneyyiko", "orambhāgiya", "paccattaṁ veditabbo viññūhi", "paccaya", "padhāna", "pahāna", "pahānāya", "pahātabba", "pāhuneyyo", "pajānāti", "pamāda", "pāmojja", "pananca", "pāṇātipāta", "pāṇātipātā veramaṇī", "pañcupādānakkhandha", "paṇḍita", "paññā", "paññābala", "paññindriya", "pāpaka", "parideva", "parinibbāna", "pariññā", "pariññāya", "pariññeyya", "passaddhi", "passāsa", "paṭhama jhāna", "paṭhavīdhātu", "paṭicca", "paṭiccasamuppāda", "paṭigha", "paṭighānusaya", "paṭiloma", "paṭinissagga", "paṭivirato", "pātubhāvo", "pharusā vācā", "pharusāya vācāya veramaṇī", "phasso", "phoṭṭhabba", "pisuṇā vācā", "pisuṇāya vācāya veramaṇī", "pīti", "piyehi vippayogo", "ponobhavikā", "puggala", "puñña", "puthujjana", "rāga", "rajanīyā", "rasa", "rūpa", "rūparāga", "sacchikātabba", "sacchikiriyā", "sacchikiriyāya", "sadda", "saddhā", "saddhābala", "saddhindriya", "sahagata", "sakadāgāmī", "sakkāyadiṭṭhi", "saḷāyatana", "samādhi", "samādhibala", "samādhindriya", "samaṇa", "samanupassati", "samatha", "sambodhāya", "sāmīcippaṭipanno", "sāmisa", "sammāājīva", "sammādiṭṭhi", "sammākammanta", "sammāsamādhi", "sammāsambuddho", "sammāsaṅkappa", "sammāsati", "sammattā", "sammāvācā", "sammāvāyāma", "sampajāna", "samphappalāpa", "samphappalāpā veramaṇī", "samudaya", "saṁyojana", "sandiṭṭhiko", "saṅgha", "saṅkhāra", "saṅkhata", "saṅkhittena", "saññā", "saññāvedayitanirodha", "sappurisa", "satibala", "satindriya", "satipaṭṭhāna", "satthā", "satthā devamanussānaṁ", "sāvaka", "sekha", "seyyathāpi", "sīla", "sīlabbataparāmāsa", "soka", "somanassa", "sota", "sotāpanna", "soto", "sugato", "sukha", "suññatā", "suppaṭipanno", "svākkhāto", "taṇhā", "tasinā", "tathāgata", "tatiya jhāna", "tatratatrābhinandinī", "tejodhātu", "thinamiddha", "uddhacca", "uddhaccakukkucca", "uddhambhāgiya", "ujuppaṭipanno", "upādāna", "upadhi", "upakkilesa", "upasamāya", "upāyāsa", "upekkhā", "uposatho", "vagga", "vaya", "vāyodhātu", "vedanā", "vedanānupassanā", "vibhava", "vibhavataṇhā", "vicāra", "vicikicchā", "vicikicchānusaya", "vidhā", "vihāra", "vihesā", "vijja", "vijjācaraṇasampanno", "vīmaṁsāsamādhippadhānasaṅkhārasamannāgata iddhipāda", "vimutti", "vinaya", "viññāṇa", "viññāṇadhātu", "viññāṇañcāyatana", "vipāka", "vipassanā", "virāga", "vīriya", "vīriyabala", "vīriyasamādhippadhānasaṅkhārasamannāgata iddhipāda", "vīriyindriya", "vitakka", "viveka", "vūpasama", "yampicchaṁ na labhati", "yathābhūtaṁ", "yoga", "yogakkhema", "yoniso manasikāra", "adukkhamasukha", "anupassī", "arahant", "ariyasāvaka", "avihiṁsā", "bhikkhu", "bhikkhunī", "ekaggacitta", "ekodibhāva", "evaṁ me sutaṁ", "hirī", "jāgara", "khama", "khanti", "khattiya", "manasi karoti", "nekkhamma", "nimitta", "ottappa", "parinibbāyati", "saddhamma", "sammāsambuddha", "saṅkappa", "sati", "sugata", "vācā", "vāyāma", "viharati", "vihiṁsā", "yoniso"];
  const looseKey = (w) => w.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/(.)\1+/g, '$1');
  const popularByKey = new Map();
  POPULAR.forEach((w) => { const k = looseKey(w); popularByKey.set(k, [...(popularByKey.get(k) || []), w]); });
  // Plain ASCII only: a word typed with diacritics is meant exactly (aṭṭha "eight" is not attha). Common corpus
  // words that collapse onto a key term stay themselves (f3-ultra ran the dg.db vocab through this).
  const NEVER_ALIAS = ['atha', 'pana', 'puna', 'satti', 'sammasati', 'bhaggava'];
  function popularFor(q) {
    const w = (typeof cleanQueryParam === 'function' ? cleanQueryParam(q) : q || '').trim().toLowerCase();
    if (!/^[a-z ]+$/.test(w) || POPULAR.includes(w) || NEVER_ALIAS.includes(w)) return null;
    const hit = popularByKey.get(looseKey(w));
    return hit ? { words: hit } : null;
  }
  function paintAliasNote(a) {
    $('alias-note')?.remove();
    if (!a) return;
    const p = document.createElement('p');
    p.id = 'alias-note';
    p.className = 'alias-note';
    p.innerHTML = (isRu ? 'Возможно, вы имели в виду: ' : 'Did you mean: ')
      + a.words.map((w) => `<a href="#" data-alias-word="${esc(w)}">${esc(w)} →</a>`).join(', ');
    document.querySelector('#s-entry .meta')?.after(p);
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-alias-word]');
    if (!a) return;
    e.preventDefault();
    const sb = $('search-box'); if (sb) sb.value = a.dataset.aliasWord;
    window.handleClientSearch(a.dataset.aliasWord);
  });

  // Wrap the search entry point from extra.js: switch screen, set headword, repaint lists.
  const _search = window.handleClientSearch;
  window.handleClientSearch = async function (q) {
    setWord(q);
    paintAliasNote(popularFor(q));
    const r = await _search.apply(this, arguments);
    paintHist();
    return r;
  };

  function pickWord(w) {
    const sb = $('search-box'); if (sb) sb.value = w;
    closePanels();
    window.handleClientSearch(w);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // keep the popover's right edge from pushing the page wider than the viewport
  function clampStatTip(star) {
    const tip = star.querySelector('.stat-tip');
    if (!tip) return;
    tip.style.left = '';
    const r = tip.getBoundingClientRect();
    let shift = Math.min(0, innerWidth - 8 - r.right);
    if (r.left + shift < 8) shift = 8 - r.left;
    // screen px -> style px under the page zoom (dg-apps#40)
    tip.style.left = shift / (parseFloat(document.documentElement.style.zoom) || 1) + 'px';
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[data-word]');
    if (a) { e.preventDefault(); pickWord(a.dataset.word); return; }
    const f = e.target.closest('button[data-fav]');
    if (f) { e.preventDefault(); favSet(f.dataset.fav); return; }
    const d = e.target.closest('button[data-delhist]');
    if (d) { e.preventDefault(); removeHist(d.dataset.delhist); return; }
    const df = e.target.closest('button[data-delfav]');
    if (df) { e.preventDefault(); removeFav(df.dataset.delfav); return; }
    const star = e.target.closest('.stat-star');
    document.querySelectorAll('.stat-star[data-open]').forEach((b) => { if (b !== star) b.removeAttribute('data-open'); });
    if (star) { star.toggleAttribute('data-open'); if (star.hasAttribute('data-open')) clampStatTip(star); }
  });

  // ---- favorites ---------------------------------------------------------
  function favSet(w) {
    const fav = getFav();
    setFav(fav.includes(w) ? fav.filter((x) => x !== w) : [w].concat(fav));
    paintHist();
  }
  window.favToggle = () => { const w = currentWord(); if (w) favSet(w); };

  // ---- word actions ------------------------------------------------------
  // The big speaker button reads exactly what was searched (inflected forms, compounds, whole
  // phrases) with the Dhamma.Gift voice. If that service is down: the FIRST DPD entry's recording
  // (its data-headword is the lemma, e.g. "satta" for "satto": DPD audio only exists for lemmas).
  const dpdSpeak = (w) => {
    const firstPlay = document.querySelector('#dpd-results .dpd-button.play');
    const headword = firstPlay?.getAttribute('data-headword');
    if (headword && typeof playAudio === 'function') playAudio(headword, firstPlay.getAttribute('data-gender'));
    else if (w && typeof playAudio === 'function') playAudio(w);
  };
  // One reading at a time: while it is being made or played the button (and the hotkey) ignore new
  // presses, so it cannot be spammed into overlapping voices. A safety timer frees the lock anyway.
  let speakBusy = false;
  window.speakWord = () => {
    const w = currentWord();
    if (!w || speakBusy) return;
    speakBusy = true;
    const safety = setTimeout(() => { speakBusy = false; }, 30000);
    const done = (ms) => { clearTimeout(safety); setTimeout(() => { speakBusy = false; }, ms); };
    if (typeof window.dgSpeak !== 'function') { dpdSpeak(w); return done(2500); }
    window.dgSpeak(w).then(ok => { if (ok) done(300); else { dpdSpeak(w); done(2500); } })
      .catch(() => { dpdSpeak(w); done(2500); });
  };
  // The Clipboard API is missing over http and may be refused in a frame or a WebView: then the old way
  function copyOld(text) {
    const ta = document.createElement('textarea');
    ta.value = text; ta.style.cssText = 'position:fixed;top:0;opacity:0';
    B.append(ta); ta.select();
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  }
  async function copyText(text, done) {
    let ok = true;
    try { await navigator.clipboard.writeText(text); } catch (e) { ok = copyOld(text); }
    if (ok) notify(done);
  }
  window.copyWord = () => { const w = currentWord(); if (w) copyText(w, T.copied); };
  window.copyLink = () => copyText(location.href, T.linkCopied);

  // ---- history rail / panels --------------------------------------------
  window.histToggle = function () {
    if (mobile()) { togglePanel('hist'); return; }
    const on = B.dataset.hist !== 'on';
    B.dataset.hist = on ? 'on' : 'off';
    localStorage.setItem('desktopHistoryHidden', String(!on));
    $('histbtn')?.setAttribute('aria-pressed', String(on));
  };
  // Alt+H / Alt+S in extra.js call these names
  window.toggleDesktopHistoryBtn = window.toggleHistory = window.histToggle;

  function openPanel(p) {
    closePanels();
    B.classList.add('pnopen');
    // history opens as a top dropdown (like the resources menu), no dark scrim
    B.classList.toggle('hist-open', p === 'hist');
    $('p-' + p).dataset.open = 'true';
  }
  function closePanels() {
    B.classList.remove('pnopen', 'hist-open');
    document.querySelectorAll('aside.panel').forEach((p) => (p.dataset.open = 'false'));
  }
  function togglePanel(p) { $('p-' + p).dataset.open === 'true' ? closePanels() : openPanel(p); }
  window.openPanel = openPanel; window.closePanels = closePanels;

  // Swipe closes a panel like the sheets of dhamma.gift (dg-apps#27): down on a phone, where the panel is a bottom sheet (dg.css, max-width 767.98px),
  // to the right on a wide screen, where it is a side panel. Touch only. A move across the direction is the panel's own scroll (a list that is
  // not at its top is a scroll too); the panel follows the finger, and on release the CSS transition carries it out or back. The history
  // dropdown of the phone is not a sheet and is left alone.
  const phone = window.matchMedia('(max-width: 767.98px)');
  document.querySelectorAll('aside.panel').forEach((panel) => {
    let x0 = 0, y0 = 0, t0 = 0, d = 0, on = false, drag = false, down = false, scroller = null;
    const end = (close) => { drag = on = false; panel.style.transition = ''; panel.style.transform = ''; if (close) closePanels(); };
    panel.addEventListener('touchstart', (e) => {
      on = e.touches.length === 1 && !B.classList.contains('hist-open'); drag = false; if (!on) return;
      down = phone.matches; x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; t0 = Date.now(); d = 0; scroller = null;
      for (let n = e.target; n && n !== panel; n = n.parentElement) { if (n.scrollHeight > n.clientHeight + 1 && /(auto|scroll)/.test(getComputedStyle(n).overflowY)) { scroller = n; break; } }
    }, { passive: true });
    panel.addEventListener('touchmove', (e) => {
      if (!on) return;
      const x = e.touches[0].clientX, y = e.touches[0].clientY, along = down ? y - y0 : x - x0, across = down ? x - x0 : y - y0;
      d = along;
      if (!drag) {
        if (Math.abs(across) > 8 && Math.abs(across) > Math.abs(along)) { on = false; return; }
        if (along < 0 || (down && scroller && scroller.scrollTop > 0)) { x0 = x; y0 = y; t0 = Date.now(); d = 0; return; }
        if (along < 8) return;
        drag = true; panel.style.transition = 'none';
      }
      e.preventDefault();
      panel.style.transform = (down ? 'translateY(' : 'translateX(') + Math.max(0, d) + 'px)';
    }, { passive: false });
    panel.addEventListener('touchend', () => { if (!drag) { on = false; return; } end(d > 80 || (d > 30 && d / Math.max(1, Date.now() - t0) > 0.5)); });
    panel.addEventListener('touchcancel', () => { if (drag) end(false); });
  });

  document.addEventListener('pointerdown', (e) => {
    if (B.classList.contains('pnopen') && !e.target.closest('.panel') && !e.target.closest('.hbtns')) closePanels();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    closePanels();
    document.querySelectorAll('.stat-star[data-open]').forEach((b) => b.removeAttribute('data-open'));
  });

  // ---- data --------------------------------------------------------------
  // clears both history and favorites (the settings row and any trash button)
  window.clearHistory = () => { localStorage.removeItem('history-list'); localStorage.removeItem('fav-list'); paintHist(); };
  window.resetSettings = () => {
    ['theme', 'fontSize', 'theme-toggle', 'sans-serif-toggle', 'niggahita-toggle', 'grammar-toggle', 'example-toggle',
      'one-button-toggle', 'summary-toggle', 'sandhi-toggle', 'audio-toggle', 'tabsHidden', 'desktopHistoryHidden',
      'extDictStates', 'extDictsOrder', 'sanskritDictStates', 'sanskritDictOrder'].forEach((k) => localStorage.removeItem(k));
    location.reload();
  };

  // ---- init ---------------------------------------------------------------
  document.addEventListener('DOMContentLoaded', () => {
    $('histbtn')?.setAttribute('aria-pressed', String(B.dataset.hist === 'on'));
    $('clear-history-button')?.addEventListener('click', clearHistory); // clears history + favorites, repaints
    const q = new URLSearchParams(location.search).get('q') || window.dgPathWord; // word may be in the path (extra.js)
    if (q) { const h = $('whead-word'); if (h) h.textContent = q; updateDgStats(q); updateDgGloss(q); }
    paintHist();
    // shadow under the sticky bar once the page scrolls (no scroll listener)
    const s = document.createElement('div'); s.style.cssText = 'position:absolute;top:0;height:1px;width:1px';
    B.prepend(s);
    new IntersectionObserver(([en]) => B.classList.toggle('scrolled', !en.isIntersecting)).observe(s);

    // hide the search bar on scroll-down (more room), reveal on scroll-up or on focus (incl. the "/" shortcut)
    const tbar = document.querySelector('.tbar');
    if (tbar) {
      const setH = (h) => document.documentElement.style.setProperty('--tbar-h', h + 'px');
      // ResizeObserver reports the size after layout, instead of forcing one at start and on every resize
      if (window.ResizeObserver) new ResizeObserver(([en]) => setH(en.borderBoxSize?.[0]?.blockSize ?? tbar.offsetHeight)).observe(tbar);
      else { setH(tbar.offsetHeight); addEventListener('resize', () => setH(tbar.offsetHeight)); }
      const hideMinY = 320; // don't hide until scrolled this far down
      // iOS WebKit leaves the caret of a focused field where the field was while the bar slid away and back (owner,
      // TestFlight 563: after scrolling down and up again the caret hung below the search box). So the bar stays while one of
      // its fields has the focus (the field being typed in stays in sight, too), and after the bar has moved or the page has
      // stopped scrolling the caret is set again where it is.
      const typing = () => tbar.contains(document.activeElement) && /^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName);
      const recaret = () => {
        const f = document.activeElement;
        if (!typing() || f.selectionStart == null) return;
        try { f.setSelectionRange(f.selectionStart, f.selectionEnd); } catch (e) { /* a type without a selection */ }
      };
      let lastY = scrollY, ticking = false, settle = 0;
      addEventListener('scroll', () => {
        clearTimeout(settle);
        settle = setTimeout(recaret, 150);
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(() => {
          const y = scrollY, dy = y - lastY;
          if (y < hideMinY || typing()) B.classList.remove('tbar-hide');
          else if (dy > 8) B.classList.add('tbar-hide');
          else if (dy < -8) B.classList.remove('tbar-hide');
          lastY = y;
          ticking = false;
        });
      }, { passive: true });
      tbar.addEventListener('transitionend', (e) => { if (e.target === tbar && e.propertyName === 'transform') recaret(); });
      tbar.addEventListener('focusin', () => B.classList.remove('tbar-hide'));
    }
  });
})();
