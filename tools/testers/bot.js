// Injected bot brain shared by the testers. Plays one turn per call using the game's own actions.
window.BOT={
  hostiles(){const L=G.L;return L.mobs.filter(m=>{const d=MOBS[m.k];return d&&!d.npc&&!d.ally&&m.hp>0;});},
  pathTo(t){try{const s=heroStep(t);return s;}catch(e){return -1;}},
  seeAll(){const L=G.L;for(let i=0;i<N;i++)L.seen[i]=1;},
  // returns a short string describing what it did
  turn(mode){const h=G.hero,L=G.L;if(G.over)return 'over';
    try{if(document.getElementById('modal')&&!document.getElementById('modal').classList.contains('hide'))closeModal();}catch(e){}
    const hs=this.hostiles(),adj=hs.find(m=>dist(m.pos,h.pos)<=1);
    if(mode!=='speed'&&adj){actMove(adj.pos);return 'hit '+adj.k;}
    if(mode!=='speed'&&h.eq.gun){const vis=hs.filter(m=>L.vis[m.pos]&&dist(m.pos,h.pos)<=6);if(vis.length&&(h.eq.gun.ch===undefined||h.eq.gun.ch>0)){try{if(actFire(vis[0].pos)!==false)return 'shoot '+vis[0].k;}catch(e){}}}
    // key: hunt the keyholder when the exit needs it
    let tgt=L.exit;const need=G.unl==null||G.depth+1>G.unl;
    if(need){const ki=L.items.find(e=>e.it&&e.it.k==='lkey');if(ki)tgt=ki.pos;const kh=L.mobs.find(m=>m.key)||L.mobs.find(m=>MOBS[m.k].boss&&m.hp>0);if(!ki&&!kh)this.nokey=(this.nokey||0)+1;if(kh&&!ki){tgt=kh.pos;if(dist(kh.pos,h.pos)<=1){actMove(kh.pos);return 'hit keyholder';}}}
    if(h.pos===L.exit&&actAscend())return 'ascend';
    this.seeAll();const s=this.pathTo(tgt);
    if(s>=0&&s!==h.pos){const m=mobAt(s);if(m&&!MOBS[m.k].npc&&!MOBS[m.k].ally&&mode==='speed'){actMove(s);return 'hit-in-way';}const w=G.walking;G.walking=1;const ok=actMove(s);G.walking=w;if(ok===false){this.blocked=(this.blocked||0)+1;}return ok===false?'blocked':'move';}
    // no path: note it, then clip next to the target so the run keeps going (counted as 'clip')
    if(s<0){const near=[1,-1,W,-W,W+1,W-1,-W+1,-W-1].map(o=>tgt+o).find(j=>j>=0&&j<N&&pass(j)&&!mobAt(j));if(near!==undefined){h.pos=near;try{updateFov();}catch(e){}return 'clip';}}
    actWait();return 'wait';}
};
