// usage: node preview.js page.html outprefix t1 t2 ...
const {chromium}=require('playwright');const path=require('path');
const [page,pre,...ts]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.resolve(page));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
for(const t of ts){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${pre}_${t}.png`});}
await b.close();})();
