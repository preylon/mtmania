// ===================== v0.43 — fix pass (testers + device notes 2026-12-03) =====================
// 1) Phone feel: stop iOS treating taps on the game view like taps on a web page (blue oval, selection, callout, double-tap zoom).
(function(){const cv=document.getElementById('cv');const no=e=>{e.preventDefault();};
  if(cv){cv.addEventListener('touchstart',no,{passive:false});cv.addEventListener('touchend',no,{passive:false});cv.addEventListener('touchmove',no,{passive:false});}
  document.addEventListener('contextmenu',e=>{if(!e.target.closest('input,textarea'))e.preventDefault();});
  document.addEventListener('selectstart',e=>{if(!e.target.closest('input,textarea,[contenteditable="true"]'))e.preventDefault();});
  document.addEventListener('dblclick',e=>e.preventDefault(),{passive:false});
  const st=document.createElement('style');st.textContent='#cv,#app,body{-webkit-user-select:none!important;user-select:none!important;-webkit-touch-callout:none!important;-webkit-tap-highlight-color:transparent!important}button{-webkit-tap-highlight-color:transparent!important}';document.head.appendChild(st);})();

// 2) Tap the gun button again = cancel aiming (tap the target to shoot).
{const _df43=doFire;doFire=function(){if(UI.mode&&UI.mode.t==='fire'){setMode(null);try{toast('Aim cancelled');}catch(e){}refresh();return;}return _df43.apply(this,arguments);};}

// 3) Paid upgrades: show exactly what changed, and make TwinTicker scale with its level.
function statSnap43(){const h=G.hero,f=h.eq.melee;let fist='';try{h.eq.melee=null;fist=meleeRange(null).join('–');}catch(e){}h.eq.melee=f;
  let dr='';try{dr=heroDR().join('–');}catch(e){}
  return {'Max HP':h.mhp,'Accuracy':Math.round(heroAcc()),'Evasion':Math.round(heroEva()),'Armor':dr,'Stealth':Math.round((heroStealth?heroStealth():0)*100)+'%','Fists':fist};}
function diffText43(a,b){const out=[];for(const k in a)if(String(a[k])!==String(b[k]))out.push(`${k} ${a[k]} → ${b[k]}`);return out;}
{const _asu43=actSurgery;actSurgery=function(kind,arg){const h=G.hero;let it=null,lv0=0,pw0=0,s0=null;
  try{if(kind==='up'){it=h.eq.imp[arg];if(it){lv0=it.lvl|0;pw0=imp(it.k);s0=statSnap43();}}}catch(e){}
  const r=_asu43.apply(this,arguments);
  try{if(r!==false&&kind==='up'&&it){
    if(it.k==='heart2'){const base=h.mhp-(it.hb||0),nb=Math.round(base*(.25+.06*Math.max(0,it.lvl|0)));const d=nb-(it.hb||0);it.hb=nb;h.mhp+=d;h.hp=Math.min(h.mhp,h.hp+Math.max(0,d));}
    const s1=statSnap43(),pw1=imp(it.k),ch=diffText43(s0,s1);
    const msg=`${ITEMS[it.k].name}: power ${pw0} → ${pw1}`+(ch.length?' · '+ch.join(' · '):'');
    setTimeout(()=>{log('UPGRADE — '+msg,'hi');try{toast(msg);}catch(e){}},700);}}catch(e){}
  return r;};}
// Rook's bench: buttons show current → next numbers; the log says what you bought.
function gearNums43(it){try{const d=ITEMS[it.k];if(d.type==='melee')return 'DMG '+meleeRange(it).join('–');if(d.type==='gun')return 'DMG '+gunRange(it).join('–')+' · '+gunMax(it)+' shots';
  if(d.type==='armor'){const h=G.hero,o=h.eq.armor;h.eq.armor=it;const dr=heroDR().join('–');h.eq.armor=o;return 'ARMOR '+dr;}}catch(e){}return '';}
{const _bm43=benchMenu;benchMenu=function(m){const r=_bm43.apply(this,arguments);try{const h=G.hero,list=[];for(const s of ['melee','gun','armor'])if(h.eq[s])list.push(h.eq[s]);
  document.querySelectorAll('#modal [data-b]').forEach(b=>{const it=list[+b.dataset.b];if(!it||(it.lvl|0)>=9||b.querySelector('.bn43'))return;const nx=Object.assign(mk(it.k,{known:true}),{lvl:Math.max(0,it.lvl|0)+1});
    const e=document.createElement('small');e.className='bn43';e.style.cssText='display:block;opacity:.85;margin-top:2px';e.textContent=gearNums43(it)+'  →  '+gearNums43(nx);b.appendChild(e);});
  const p=document.querySelector('#modal .panel');if(p&&!p._b43){p._b43=1;p.addEventListener('click',ev=>{const b=ev.target.closest('[data-b]');if(!b||b.dataset.b==='x'||b.dataset.b==='back')return;const it=list[+b.dataset.b];if(!it)return;const before=gearNums43(it),lv=it.lvl|0;
      setTimeout(()=>{if((it.lvl|0)>lv){const msg=`${itemName(it)}: ${before} → ${gearNums43(it)}`;log('ROOK — '+msg,'hi');try{toast(msg);}catch(e){}}},0);},true);}}catch(e){}return r;};}

// 4) Surgery pods only where there's a doc (ripper stall / ripperdoc shop / street clinic). Fewer, clearer docs.
//    Mirrors: rarer (most rooms had two). NPCs never stand in the pod.
function floorTidy43(){const L=G.L;if(!L||L._t43)return;L._t43=1;
  try{if(L.chair!=null&&G.depth>0){const doc=L.mobs.some(m=>m.k==='vendor'&&m.vt==='ripper')||L.vt==='ripper';if(!doc){if(L.map[L.chair]===T.CHAIR)L.map[L.chair]=T.FLOOR;delete L.chair;}}}catch(e){}
  try{if(L.mir&&G.depth>0){const ks=Object.keys(L.mir);let keep=0;for(const k of ks){if(keep<2&&chance(.18))keep++;else delete L.mir[k];}}}catch(e){}
  try{RD.dirty=true;FP.mapVer=(FP.mapVer|0)+1;}catch(e){}}
{const _ef43=enterFloor;enterFloor=function(){const r=_ef43.apply(this,arguments);try{floorTidy43();}catch(e){}return r;};}
function podClear43(){const L=G.L;if(!L||L.chair==null)return;const m=L.mobs.find(x=>x.pos===L.chair);if(!m)return;
  for(const d of [1,-1,W,-W,W+1,W-1,-W+1,-W-1]){const j=L.chair+d;if(j>=0&&j<N&&pass(j)&&!mobAt(j)&&j!==G.hero.pos&&L.map[j]!==T.CHAIR){m.pos=j;return;}}}
// 5) Shakedown: the civilian visibly runs off instead of blinking out.
function runOff43(){const L=G.L,h=G.hero;if(!L||!L.run43)return;for(const m of L.run43.slice()){if(!L.mobs.includes(m)){L.run43.splice(L.run43.indexOf(m),1);continue;}
  m.run43=(m.run43||0)-1;let best=-1,bd=dist(m.pos,h.pos)-.5;for(const d of DIRS){const j=m.pos+d;if(j<0||j>=N||!pass(j)||mobAt(j)||j===h.pos||j===m.prev43)continue;const dd=dist(j,h.pos)+Math.random()*.3;if(dd>bd){bd=dd;best=j;}}
  if(best>=0){m.prev43=m.pos;m.pos=best;m.stk43=0;}else m.stk43=(m.stk43||0)+1;if(m.run43<=0||m.stk43>=2||(!L.vis[m.pos]&&dist(m.pos,h.pos)>6)){L.mobs.splice(L.mobs.indexOf(m),1);L.run43.splice(L.run43.indexOf(m),1);}}}
{const _ac43=actCiv;actCiv=function(m,act){const L=G.L;const r=_ac43.apply(this,arguments);try{if(act==='rob'&&r&&m&&!L.mobs.includes(m)){m.st='flee';m.cower=1;m.run43=14;L.mobs.push(m);(L.run43||(L.run43=[])).push(m);}}catch(e){}return r;};}
{const _sp43=spend;spend=function(t){const r=_sp43.apply(this,arguments);try{if(G&&!G.over){podClear43();runOff43();}}catch(e){}return r;};}

// 6) First person: tame blown-out bright floors (the white clinic tiles read as a glaring light patch).
function fpTone43(D){for(let i=0;i<D.length;i+=4){const l=(D[i]*3+D[i+1]*6+D[i+2])/10;if(l>150){const k=(150+(l-150)*.45)/l;D[i]*=k;D[i+1]*=k;D[i+2]*=k;}}}

// 7) Unknown implants for the LEGS zone had no icon (threw an error every time the bag drew one).
try{if(window.ZONE_ICON&&!ZONE_ICON.legs)ZONE_ICON.legs=ZONE_ICON.spine||ZONE_ICON.chest||Object.values(ZONE_ICON)[0];}catch(e){}
