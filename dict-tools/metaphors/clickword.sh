#!/bin/bash
# usage: clickword.sh WORD ANCHOR OUT.png — the page is open on /<sutta>:<seg>, the reader has scrolled to that line itself
W="$1"; A="$2"; OUT="$3"
XY=$(playwright-cli eval "(()=>{const sp=[...document.querySelectorAll('.pli-lang')].find(e=>e.textContent.includes('$A'));if(!sp)return 'ns';const w=document.createTreeWalker(sp,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const i=n.textContent.indexOf('$W');if(i>=0){const r=document.createRange();r.setStart(n,i+2);r.setEnd(n,i+3);const b=r.getBoundingClientRect();return Math.round(b.x)+','+Math.round(b.y)}}return 'nf'})()" | sed -n 2p | tr -d '"')
echo "xy=$XY"
playwright-cli run-code "async page => { await page.mouse.click(${XY%,*},${XY#*,}); await page.waitForTimeout(3000); }" >/dev/null
playwright-cli eval "(()=>{const f=document.querySelector('.popup-iframe');if(!f)return 'nopop';const s=f.contentDocument.querySelector('details.dg-meta summary');f.contentDocument.querySelectorAll('details.dg-meta').forEach(d=>d.open=true);return f.contentDocument.body.innerText.slice(0,120)})()" | sed -n 2p
sleep 1; playwright-cli screenshot --filename="$OUT" >/dev/null
