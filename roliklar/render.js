// usage: node render.js page.html outdir duration [fps]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [page,OUT,DUR,FPSs]=process.argv.slice(2);const FPS=+(FPSs||25);
(async()=>{fs.mkdirSync(OUT,{recursive:true});const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.resolve(page));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
for(let i=0;i<FPS*+DUR;i++){await p.evaluate(t=>render(t),i/FPS);await p.screenshot({path:`${OUT}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();console.log('frames done');})();
