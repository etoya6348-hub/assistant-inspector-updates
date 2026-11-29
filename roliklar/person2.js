function person(o){
 const {x,y,s=1,shirt='#4E7BB5',skin=SK[0],hair='#3B2A1E',female=false,mood='smile',id='',seated=false,pants='#2E3B4E',look=0,arms='down',hideLegs=false,chair=false}=o;
 const by = seated? -120 : -150;
 const legs = hideLegs ? '' : seated ? `<rect x="-38" y="-120" width="34" height="70" rx="12" fill="${pants}"/><rect x="4" y="-120" width="34" height="70" rx="12" fill="${pants}"/>`
   : `<rect x="-36" y="-150" width="32" height="150" rx="14" fill="${pants}"/><rect x="4" y="-150" width="32" height="150" rx="14" fill="${pants}"/><ellipse cx="-22" cy="-2" rx="24" ry="10" fill="#2a2420"/><ellipse cx="22" cy="-2" rx="24" ry="10" fill="#2a2420"/>`;
 const chairS = chair ? `<rect x="-78" y="${by-200}" width="156" height="210" rx="16" fill="#8B5E34"/>` : '';
 const body=`<path d="M-62 ${by} Q-66 ${by-170} -30 ${by-190} L30 ${by-190} Q66 ${by-170} 62 ${by}Z" fill="${shirt}"/>`;
 const sy=by-165, hd=(hx,hy)=>`<circle cx="${hx}" cy="${hy}" r="15" fill="${skin}"/>`;
 const arm=(d)=>`<path d="${d}" stroke="${shirt}" stroke-width="26" fill="none" stroke-linecap="round" stroke-linejoin="round" filter="brightness(.92)"/>`;
 let armsS='';
 if(arms==='down') armsS=arm(`M-56 ${sy} Q-84 ${by-100} -76 ${by-30}`)+hd(-76,by-22)+arm(`M56 ${sy} Q84 ${by-100} 76 ${by-30}`)+hd(76,by-22);
 if(arms==='table') armsS=arm(`M-56 ${sy} Q-86 ${by-90} -46 ${by-62}`)+hd(-38,by-60)+arm(`M56 ${sy} Q86 ${by-90} 46 ${by-62}`)+hd(38,by-60);
 if(arms==='tableL') armsS=arm(`M-56 ${sy} Q-86 ${by-90} -46 ${by-62}`)+hd(-38,by-60);
 if(arms==='tableR') armsS=arm(`M56 ${sy} Q86 ${by-90} 46 ${by-62}`)+hd(38,by-60);
 const hy=by-250;
 const hairS = female ? `<path d="M-52 ${hy+10} Q-58 ${hy-62} 0 ${hy-66} Q58 ${hy-62} 52 ${hy+10} L56 ${hy+70} Q40 ${hy+40} 40 ${hy} Q0 ${hy-30} -40 ${hy} Q-40 ${hy+40} -56 ${hy+70}Z" fill="${hair}"/>`
   : `<path d="M-50 ${hy-4} Q-50 ${hy-64} 0 ${hy-64} Q50 ${hy-64} 50 ${hy-4} Q30 ${hy-30} 0 ${hy-28} Q-30 ${hy-30} -50 ${hy-4}Z" fill="${hair}"/>`;
 let mouth = mood==='smile'?`<path d="M-16 ${hy+20} Q0 ${hy+34} 16 ${hy+20}" stroke="#7a3b2e" stroke-width="5" fill="none" stroke-linecap="round"/>`
  : mood==='laugh'?`<path d="M-18 ${hy+16} Q0 ${hy+40} 18 ${hy+16}Z" fill="#7a3b2e"/>`
  : mood==='sad'?`<path d="M-14 ${hy+28} Q0 ${hy+18} 14 ${hy+28}" stroke="#7a3b2e" stroke-width="5" fill="none" stroke-linecap="round"/>`
  : `<path d="M-12 ${hy+24} L12 ${hy+24}" stroke="#7a3b2e" stroke-width="5" stroke-linecap="round"/>`;
 const eyes=`<circle cx="${-18+look}" cy="${hy-6}" r="6" fill="#2b2b2b"/><circle cx="${18+look}" cy="${hy-6}" r="6" fill="#2b2b2b"/>`;
 const ears=`<ellipse cx="-50" cy="${hy+2}" rx="9" ry="13" fill="${skin}"/><ellipse cx="50" cy="${hy+2}" rx="9" ry="13" fill="${skin}"/>`;
 const head=`<rect x="-14" y="${by-205}" width="28" height="22" fill="${skin}"/>${ears}<ellipse cx="0" cy="${hy}" rx="50" ry="56" fill="${skin}"/>${hairS}${eyes}${mouth}`;
 return `<g ${id?`id="${id}"`:''} transform="translate(${x},${y}) scale(${s})">${chairS}${legs}${body}${head}${armsS}</g>`;
}
// table seen from the front with a cloth panel that hides the legs of people sitting behind it
function table(x,top,w,cloth='#C99B66'){return `<g><rect x="${x-w/2}" y="${top}" width="${w}" height="24" rx="6" fill="#A8774B"/><rect x="${x-w/2+10}" y="${top+22}" width="${w-20}" height="150" fill="${cloth}"/><rect x="${x-w/2+10}" y="${top+22}" width="${w-20}" height="10" fill="#000" opacity=".08"/></g>`}
// side-view walking person; returns SVG with ids for animation
function walker(id,shirt='#4E7BB5',pants='#2E3B4E',skin=SK[0],hair='#3B2A1E'){
 const leg=(lid)=>`<g id="${lid}"><rect x="-17" y="0" width="34" height="165" rx="15" fill="${pants}"/><path d="M-18 150 L40 150 Q62 152 62 172 L-18 172Z" fill="#2a2420"/></g>`;
 return `<g id="${id}">
  ${leg(id+'B')}
  <g id="${id}AB"><rect x="-14" y="0" width="28" height="120" rx="13" fill="${shirt}" filter="brightness(.85)"/><circle cx="0" cy="124" r="15" fill="${skin}"/></g>
  <rect x="-38" y="-175" width="76" height="190" rx="30" fill="${shirt}"/>
  ${leg(id+'F')}
  <rect x="-10" y="-200" width="22" height="30" fill="${skin}"/>
  <circle cx="6" cy="-236" r="46" fill="${skin}"/>
  <path d="M-40 -250 Q-36 -292 8 -292 Q50 -290 50 -252 Q30 -268 6 -266 Q-14 -264 -40 -250Z" fill="${hair}"/>
  <ellipse cx="-30" cy="-234" rx="9" ry="13" fill="${skin}"/>
  <circle cx="30" cy="-240" r="5.5" fill="#2b2b2b"/>
  <path d="M48 -232 L56 -222 L46 -220" fill="none" stroke="#c89070" stroke-width="3"/>
  <path d="M22 -210 Q32 -206 40 -212" stroke="#7a3b2e" stroke-width="4" fill="none" stroke-linecap="round"/>
  <g id="${id}AF"><rect x="-14" y="0" width="28" height="120" rx="13" fill="${shirt}"/><circle cx="0" cy="124" r="15" fill="${skin}"/></g>
 </g>`;
}
