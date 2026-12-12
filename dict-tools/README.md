# dict-tools

Data work behind the DG entries of the dictionary (reader popup and this Dictionary's DG card):
canon definitions, metaphors (adhivacana, seyyathāpi/evameva, yathā, no formula), assāda/ādīnava/nissaraṇa.
Not served: the site's DocumentRoot is `public/`.

- `HANDOVER.md` — start here (Russian): rules, pipeline, state, next steps.
- `metaphors/` — scripts and batches that write sheet columns T/U (add-metaphors.py), pairs, seyyathāpi clusters.
- `canon-defs/` — definitions without the question template: prompt, quote check, portion status. Portion working files are not kept in git.

Scripts were written on the f3 server: absolute paths (/root/work/metaphors, /root/.secrets) need adjusting elsewhere.
