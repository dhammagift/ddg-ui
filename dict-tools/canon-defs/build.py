import json, sys
src = sys.argv[1]
seg = dict(l.rstrip('\n').split('\t', 1) for l in open(src, encoding='utf-8'))
F = [
 ("an3.101:2.1", ["an3.101:2.2","an3.101:2.3"], "upakkilesa (adhicitta)", "santi adhicittamanuyuttassa bhikkhuno oḷārikā upakkilesā kāyaduccaritaṁ vacīduccaritaṁ manoduccaritaṁ", "simile", "gold ore washing (an3.101:1.1): coarse defilements of one pursuing higher mind are misconduct of body, speech, mind; middling are thoughts of desire, ill will, harming; subtle are thoughts of relatives, country, reputation"),
 ("an3.102:3.1", ["an3.102:2.1"], "nimitta (samādhi, paggaha, upekkhā)", "Evamevaṁ kho, bhikkhave, adhicittamanuyuttena bhikkhunā tīṇi nimittāni kālena kālaṁ manasi kātabbāni", "simile", "goldsmith blowing, sprinkling, watching the gold in turn: the three signs of concentration, exertion, equanimity attended to in turn"),
 ("an3.103:1.4", ["an3.103:1.5","an3.103:1.6"], "loka (assāda, ādīnava, nissaraṇa)", "yaṁ kho lokaṁ paṭicca uppajjati sukhaṁ somanassaṁ, ayaṁ loke assādo.", "assada-adinava-nissarana", "gratification in the world: pleasure and joy arising dependent on it; danger: it is unreliable, painful, subject to change; escape: removal of desire and lust for it (already in column U)"),
 ("an3.107:1.1", ["an3.107:1.2","an3.107:1.3"], "gīta, nacca, hasita", "Ruṇṇamidaṁ, bhikkhave, ariyassa vinaye yadidaṁ gītaṁ.", "ariyassa-vinaye", "in the noble discipline singing is wailing, dancing is madness, excessive laughing showing the teeth is childishness"),
 ("an3.109:3.1", ["an3.109:2.1","an3.109:6.1","an3.110:1.5","an3.110:2.4"], "citta arakkhita / rakkhita", "Evamevaṁ kho, gahapati, citte arakkhite kāyakammampi arakkhitaṁ hoti", "simile", "badly roofed peaked house: when the mind is unguarded (spoiled), bodily, verbal, mental action are unguarded, leak and rot; well roofed: the opposite"),
 ("an3.111:1.4", ["an3.111:1.5","an3.111:1.6"], "akusala kamma", "Yaṁ, bhikkhave, lobhapakataṁ kammaṁ lobhajaṁ lobhanidānaṁ lobhasamudayaṁ, taṁ kammaṁ akusalaṁ", "identification", "action born of greed, hate, delusion is unwholesome, blameworthy, with painful result, leads to more action"),
 ("an3.111:2.4", ["an3.111:2.5","an3.111:2.6"], "kusala kamma", "Yaṁ, bhikkhave, alobhapakataṁ kammaṁ alobhajaṁ alobhanidānaṁ alobhasamudayaṁ, taṁ kammaṁ kusalaṁ", "identification", "action born of non-greed, non-hate, non-delusion is wholesome, blameless, with pleasant result, leads to the ending of action"),
 ("an3.112:1.10", ["an3.112:2.5","an3.112:3.5"], "saṁyojana", "Etamahaṁ, bhikkhave, saṁyojanaṁ vadāmi yo cetaso sārāgo.", "passing", "the fetter is the passion of the mind"),
 ("an3.118:4.7", ["an3.118:4.6","an3.118:8.6","an3.118:8.7"], "sīlavipatti / sīlasampadā (cittavipatti, diṭṭhivipatti…)", "evamevaṁ kho, bhikkhave, sīlavipattihetu vā sattā", "simile", "a die thrown up lands squarely wherever it falls: so beings go to a bad destination because of failure in virtue, mind, view, to a good one because of their accomplishment"),
 ("an3.121:4.3", [], "suci (soceyyasampanna)", "Suciṁ soceyyasampannaṁ,", "passing", "verse: one pure in body, speech and mind, without taints, accomplished in purity, is called one who has washed off evil (an3.121:4.1–4.4)"),
 ("an3.122:4.3", [], "muni (moneyyasampanna)", "Muniṁ moneyyasampannaṁ,", "passing", "verse: a sage in body, speech and mind, without taints, accomplished in sagacity, is called one who has abandoned everything (an3.122:4.1–4.4)"),
 ("an3.123:3.9", ["an3.123:5.9"], "pamatta / appamatta", "Pamatto hi, bhikkhave, bhikkhu viharati.", "passing", "a monk who eats the alms food tied, infatuated, not seeing the danger, and thinks thoughts of desire, ill will, harming dwells heedless; the opposite dwells heedful"),
 ("an3.128:5.1", ["an3.128:5.2","an3.128:5.3"], "kaṭuviya, āmagandha, makkhikā", "Abhijjhā kho, bhikkhu, kaṭuviyaṁ;", "identification", "putrefaction is covetousness, the stench of carrion is ill will, the flies are bad unwholesome thoughts"),
 ("an3.128:6.3", ["an3.128:6.4"], "makkhikā", "Makkhikānupatissanti,", "identification", "verse: the flies that pursue one unguarded in eye and ear are thoughts dependent on lust (saṅkappā rāganissitā)"),
 ("an3.130:2.2", [], "māna", "idaṁ te mānasmiṁ.", "passing", "the thought 'I survey a thousand worlds with the divine eye' is conceit"),
 ("an3.130:2.4", [], "uddhacca", "idaṁ te uddhaccasmiṁ.", "passing", "the thought 'my energy is roused, mindfulness established, body calm, mind collected' is restlessness"),
 ("an3.130:2.6", [], "kukkucca", "idaṁ te kukkuccasmiṁ.", "passing", "the thought 'yet my mind is not freed from the taints' is remorse"),
 ("an3.133:2.2", ["an3.133:2.7","an3.133:1.5"], "dūre pātī (bhikkhu)", "sabbaṁ rūpaṁ: ‘netaṁ mama, nesohamasmi, na meso attā’ti evametaṁ yathābhūtaṁ sammappaññāya passati.", "simile", "warrior who shoots far (an3.133:1.3): a monk who sees every form, feeling, perception, saṅkhāra, consciousness as 'not mine, not I, not my self'"),
 ("an3.133:3.2", ["an3.133:3.3"], "akkhaṇavedhī (bhikkhu)", "Idha, bhikkhave, bhikkhu ‘idaṁ dukkhan’ti yathābhūtaṁ pajānāti;", "simile", "warrior who shoots like lightning: a monk who knows the four noble truths as they are"),
 ("an3.133:4.2", ["an3.133:4.3"], "mahato kāyassa padāletā (bhikkhu)", "Idha, bhikkhave, bhikkhu mahantaṁ avijjākkhandhaṁ padāleti.", "simile", "warrior who splits a great body: a monk who splits the great mass of ignorance"),
 ("an3.136:1.1", ["an3.136:1.6","an3.136:1.11"], "dhammaṭṭhitatā, dhammaniyāmatā", "ṭhitāva sā dhātu dhammaṭṭhitatā dhammaniyāmatā.", "passing", "whether Tathāgatas arise or not, the element stands, the fixity and regularity of dhamma: all saṅkhāras are unreliable, all saṅkhāras are painful, all dhammas are not-self (an3.136:1.2, 1.7, 1.12)"),
 ("an3.137:1.3", ["an3.137:1.1"], "makkhalivāda", "makkhalivādo tesaṁ paṭikiṭṭho akkhāyati.", "simile", "as a hair blanket is the worst of woven cloths (cold in cold, hot in heat, ugly, smelly, rough), so Makkhali's doctrine is the worst of doctrines"),
 ("an3.137:3.2", ["an3.137:3.1"], "makkhali moghapurisa", "makkhali moghapuriso manussakhippaṁ maññe loke uppanno", "simile", "as a fish trap set at a river mouth harms many fish, so Makkhali is a trap for people, for the harm of many beings"),
 ("an3.140:4.3", ["an3.140:4.5","an3.140:4.7"], "java, vaṇṇa, ārohapariṇāha (purisakhaḷuṅka)", "Idamassa javasmiṁ vadāmi.", "simile", "wild colt (an3.140:2.2): his speed is knowing the four noble truths; his beauty is answering questions on the Dhamma and discipline; his stature is receiving robes, alms, lodging, medicine"),
]
bad = 0
with open(sys.argv[2], 'w', encoding='utf-8') as out:
    for s, also, term, pali, typ, en in F:
        ok = s in seg and pali in seg[s] and all(a in seg for a in also)
        if not ok: bad += 1; print('BAD', s, pali[:50])
        out.write(json.dumps({"seg": s, "also": also, "term": term, "pali": pali, "type": typ, "en": en}, ensure_ascii=False) + '\n')
print(len(F), 'findings,', bad, 'bad')
