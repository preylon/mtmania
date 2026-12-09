// SMART bot brain: plays like a careful, decent player (heals, shoots first, backs off, equips upgrades,
// spends stat points, eats, buys a few heals). Deaths from this bot mean the game is hard there, not that the bot is dumb.
window.BOT2={
  hostiles(){const h=G.hero;return G.L.mobs.filter(m=>{const d=MOBS[m.k];if(!d||d.npc||d.ally||m.hp<=0)return false;if((m.st==='sleep'||m.k==='warden')&&!m.key&&!(m.tgt===h||m.st==='hunt'))return false;return true;});},
  heal(){const h=G.hero;for(const k of ['heal','regen','halo']){if(invFind(k)){try{if(actUse(k))return k;}catch(e){}}}return null;},
  food(){const h=G.hero;const f=h.inv.find(i=>ITEMS[i.k].type==='food');if(f){try{if(actUse(f.k))return f.k;}catch(e){}}return null;},
  upkeep(){const h=G.hero;let did=[];
    try{initStats(h);while(h.sp>0){const st=['str','str','per','tech'][(h.lvl+h.sp)%4];h[st]++;h.sp--;did.push('stat '+st);}}catch(e){}
    for(const it of h.inv.slice()){const d=ITEMS[it.k];if(!['melee','gun','armor'].includes(d.type))continue;if(it.cursed)continue;
      try{const cur=h.eq[d.type];if(strGap(it)===0&&gearScore(it)>gearScore(cur)*1.05){if(actEquip(it)!==false)did.push('equip '+it.k);}}catch(e){}}
    try{const L=G.L;if(L.items.some(e=>e.price)){let n=0;for(const e of L.items.filter(e=>e.price&&(e.it.k==='heal'||(ITEMS[e.it.k].type==='food'&&h.inv.filter(i=>ITEMS[i.k].type==='food').length<3)))){if(n>=2||h.inv.filter(i=>i.k==='heal').reduce((a,i)=>a+(i.q||1),0)>=3)break;if(h.creds>=priceOf(e)+40){h.pos=h.pos;if(actBuy(e))n++;}}if(n)did.push('buy heal x'+n);}}catch(e){}
    return did;},
  turn(){const h=G.hero,L=G.L;if(G.over)return 'over';
    try{const m=document.getElementById('modal');if(m&&!m.classList.contains('hide'))closeModal();}catch(e){}
    if(!this.t||this.t%25===0)this.upkeep();this.t=(this.t||0)+1;
    const hs=this.hostiles(),adj=hs.filter(m=>dist(m.pos,h.pos)<=1),vis=hs.filter(m=>L.vis[m.pos]&&dist(m.pos,h.pos)<=7);
    const hpf=h.hp/h.mhp;
    if(hpf<.4&&(adj.length||vis.length)){const k=this.heal();if(k)return 'heal '+k;}
    if(h.hunger>=HUNGRY&&!adj.length){const f=this.food();if(f)return 'eat';}
    if(hpf<.6&&!vis.length&&!adj.length&&(this.rest||0)<30&&h.hunger<HUNGRY-60){this.rest=(this.rest||0)+1;actWait();return 'rest';}if(vis.length||hpf>=.6)this.rest=0;
    // back off when hurt and swarmed, if there's room
    if(adj.length&&(hpf<.3||adj.length>=3)){let best=-1,bd=-1;for(const d of DIRS){const j=h.pos+d;if(j<0||j>=N||!pass(j)||mobAt(j))continue;const s=Math.min(...hs.map(m=>dist(m.pos,j)));if(s>bd){bd=s;best=j;}}if(best>=0&&bd>1){actMove(best);return 'retreat';}}
    const g=h.eq.gun;if(g&&vis.length){const tgt=vis.sort((a,b)=>dist(a.pos,h.pos)-dist(b.pos,h.pos))[0];const rng=ITEMS[g.k].rng||5;if(dist(tgt.pos,h.pos)<=rng&&(g.ch===undefined||g.ch>0)){try{if(actFire(tgt.pos)!==false)return 'shoot '+tgt.k;}catch(e){}}}
    if(adj.length){actMove(adj.sort((a,b)=>a.hp-b.hp)[0].pos);return 'hit';}
    // loose loot nearby when it's quiet
    if(!vis.length){this.skip=this.skip||{};const it=L.items.find(e=>!e.price&&e.it.k!=='lkey'&&dist(e.pos,h.pos)<=5&&L.seen[e.pos]&&(this.skip[G.depth+':'+e.pos]|0)<15);if(it)this.skip[G.depth+':'+it.pos]=(this.skip[G.depth+':'+it.pos]|0)+1;if(it&&h.inv.length<packCap()-1){if(it.pos===h.pos){try{pickUp(it);}catch(e){}return 'pickup';}const s=heroStep(it.pos);if(s>=0&&s!==h.pos){actMove(s);return 'to loot';}}}
    return BOT.turn('fight');}
};
