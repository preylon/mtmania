# Regression checks for the v0.43 fix pass. Each line prints PASS/FAIL with the evidence.
import asyncio;from harness import *
CHECKS=r"""async()=>{const out={};const h=G.hero;const ok=(k,c,ev)=>out[k]=(c?'PASS ':'FAIL ')+ev;
 // Link Sync minimise must not open the menu
 closeModal&&closeModal();drawPda();const b=document.querySelector('#pda .pdmin');if(b){b.click();await new Promise(r=>setTimeout(r,150));const m=document.getElementById('modal');ok('linksync_minimise',m.classList.contains('hide'),'menu open after tapping –: '+!m.classList.contains('hide'));b.click();}else ok('linksync_minimise',false,'no – button');
 closeModal();
 // tap gun twice = cancel
 h.eq.gun=mk('techpistol',{known:true});h.eq.gun.ch=6;doFire();const m1=UI.mode&&UI.mode.t;doFire();ok('fire_cancel',m1==='fire'&&!UI.mode&&h.eq.gun.ch===6,'mode after 1st '+m1+', after 2nd '+(UI.mode&&UI.mode.t)+', shots left '+h.eq.gun.ch);
 // TwinTicker upgrade raises max HP
 h.creds=99999;h.eq.imp=h.eq.imp.map(()=>null);const tt=mk('heart2',{known:true});tt.lvl=0;h.inv.push(tt);actSurgery('install',tt);const m0=h.mhp;actSurgery('up',h.eq.imp.indexOf(tt));const m2=h.mhp;ok('twinticker_upgrade',m2>m0,'max HP '+m0+' -> '+m2);
 await new Promise(r=>setTimeout(r,900));ok('upgrade_message',G.log.slice(-6).some(l=>/UPGRADE —/.test(l.m)),G.log.slice(-6).map(l=>l.m).filter(m=>/UPGRADE/.test(m)).join(' | ')||'no upgrade line');
 // Rook's bench through the real menu
 h.eq.melee=mk('katana',{known:true});h.eq.melee.lvl=0;const rook={k:'vendor',vt:'guns',pos:h.pos+1};benchMenu(rook);const bt=document.querySelector('#modal [data-b="0"]');const lbl=bt?bt.textContent:'';if(bt)bt.click();await new Promise(r=>setTimeout(r,200));
 ok('rook_bench',h.eq.melee.lvl===1&&/→/.test(lbl)&&G.log.slice(-4).some(l=>/ROOK —/.test(l.m)),'lvl '+h.eq.melee.lvl+' · button "'+lbl.replace(/\s+/g,' ').slice(0,80)+'" · '+(G.log.slice(-4).map(l=>l.m).find(m=>/ROOK —/.test(m))||'no ROOK line'));closeModal();
 // pods + mirrors across many fresh floors
 let podBad=0,pods=0,mirMax=0,flo=0;for(let d=1;d<=29;d++){if(d%5===0)continue;for(let r=0;r<2;r++){delete G.levels[d];enterFloor(d,true);const L=G.L;flo++;if(L.chair!=null){pods++;const doc=L.mobs.some(m=>m.k==='vendor'&&m.vt==='ripper');if(!doc)podBad++;}mirMax=Math.max(mirMax,Object.keys(L.mir||{}).length);}}
 ok('pods_only_at_docs',podBad===0,pods+' pods on '+flo+' floors, '+podBad+' without a doc');ok('mirrors_rare',mirMax<=2,'max mirrors on a floor: '+mirMax);
 // NPC kept out of the pod
 for(let d=6;d<=29;d++){delete G.levels[d];enterFloor(d,true);if(G.L.chair!=null)break;}const L=G.L;if(L.chair!=null){const civ=L.mobs.find(m=>MOBS[m.k].npc&&m.k!=='vendor')||L.mobs.find(m=>m.k!=='vendor');if(civ){civ.pos=L.chair;spend(1);ok('pod_kept_clear',civ.pos!==L.chair,'NPC on pod after a turn: '+(civ.pos===L.chair));}}else ok('pod_kept_clear',false,'no pod found');
 // shakedown: they run, not vanish
 delete G.levels[3];enterFloor(3,true);const L3=G.L;const spot=[1,-1,W,-W].map(o=>h.pos+o).find(j=>pass(j)&&!mobAt(j));const c=mkMob('civ',spot,'npc');c.cower=1;L3.mobs.push(c);const p0=c.pos;actCiv(c,'rob');const still=L3.mobs.includes(c);for(let i=0;i<4;i++)spend(1);
 ok('shakedown_runs',still&&c.pos!==p0,'still on map after robbing: '+still+', moved: '+(c.pos!==p0));
 // iOS: touches on the game view don't act like a web page
 const ev=new TouchEvent('touchstart',{cancelable:true,bubbles:true,touches:[]});document.getElementById('cv').dispatchEvent(ev);ok('no_web_tap',ev.defaultPrevented,'touchstart default prevented: '+ev.defaultPrevented);
 return out;}"""
async def main():
    async with async_playwright() as p:
        b,pg=await launch(p);await new_game(pg,god=True);await pg.evaluate("()=>{actAcceptJob()}");await close_modals(pg)
        r=await pg.evaluate(CHECKS);r['errors']=pg.errs;await b.close();print(report('fixes43',r));return r
if __name__=='__main__':
    r=asyncio.run(main())
    for k,v in r.items():print(k,':',v)
