# BALANCE SIMULATOR
# Part 1 (upgrade audit): every paid upgrade must change a number. For each weapon/armor (Rook's bench, Forge Kit,
#   Firmware) and each implant (surgery UPGRADE), compare the hero's real numbers before and after.
# Part 2 (class table): starting HP/STR/creds/gear per class, then auto-play runs per class with the shared bot
#   and report the floor reached, turns, creds per floor and cause of death.
import asyncio,sys;from harness import *
AUDIT_JS=r"""()=>{const h=G.hero,out={weapons:[],implants:[],dead:[]};
 const avg=(f,n=400)=>{let s=0;for(let i=0;i<n;i++)s+=f();return s/n;};
 const dummy=()=>({k:'thug',hp:1e6,mhp:1e6,pos:-1,b:{},st:'hunt',id:-77});
 const wnum=(it)=>{const d=ITEMS[it.k];if(d.type==='melee'){const r=meleeRange(it);return {dmgMin:r[0],dmgMax:r[1]};}
   if(d.type==='gun'){const r=gunRange(it);return {dmgMin:r[0],dmgMax:r[1],max:gunMax(it)};}
   if(d.type==='armor'){const o=h.eq.armor;h.eq.armor=it;const dr=heroDR(),ev=heroEva();h.eq.armor=o;return {dr,eva:+ev.toFixed(3)};}return {};};
 for(const k of Object.keys(ITEMS)){const d=ITEMS[k];if(!['melee','gun','armor'].includes(d.type))continue;
   const a=mk(k,{known:true});a.lvl=0;const b=mk(k,{known:true});b.lvl=3;let A,B;try{A=wnum(a);B=wnum(b);}catch(e){out.weapons.push({k,err:String(e)});continue;}
   const same=JSON.stringify(A)===JSON.stringify(B);out.weapons.push({k,type:d.type,lvl0:A,lvl3:B,changes:!same});}
 const snap=()=>{const f=h.eq.melee;h.eq.melee=null;const fist=meleeRange(null);h.eq.melee=f;
   return {mhp:h.mhp,acc:+heroAcc().toFixed(3),dr:heroDR(),eva:+heroEva().toFixed(3),stealth:+(heroStealth()||0).toFixed(3),fist:fist.join('-')};};
 const base=snap();const saveImp=h.eq.imp.slice(),saveMhp=h.mhp;
 for(const k of Object.keys(ITEMS)){if(ITEMS[k].type!=='implant')continue;
   h.eq.imp=h.eq.imp.map(()=>null);h.mhp=saveMhp;h.hp=h.mhp;
   const it=mk(k,{known:true});it.lvl=0;const free=0;
   // install through the real surgery code path (free)
   h.inv.push(it);const cr=h.creds;h.creds=1e6;let ok=false;try{ok=actSurgery('install',it);}catch(e){out.implants.push({k,err:String(e)});h.creds=cr;continue;}
   const s0=snap(),i0=imp(k);try{actSurgery('up',h.eq.imp.indexOf(it));}catch(e){}const s1=snap(),i1=imp(k);h.creds=cr;
   const diff=Object.keys(s0).filter(x=>s0[x]!==s1[x]);
   out.implants.push({k,name:ITEMS[k].name,installed:ok,impLevel:[i0,i1],before:s0,after:s1,statsThatMoved:diff,note:diff.length?'':'upgrade changed none of: max HP, accuracy, armor, dodge, stealth, fist damage'});}
 h.eq.imp=saveImp;h.mhp=saveMhp;h.hp=h.mhp;out.base=base;return out;}"""
CLASS_JS=r"""()=>Object.entries(CLASSES).map(([k,c])=>{newGame({name:'B',cls:k,diff:UI.cr.diff,look:Object.assign({},UI.cr.look)});const h=G.hero;
  return {cls:k,name:c.n||c.name||k,hp:h.mhp,str:h.str,creds:h.creds,melee:h.eq.melee&&h.eq.melee.k,gun:h.eq.gun&&h.eq.gun.k,armor:h.eq.armor&&h.eq.armor.k,inv:h.inv.map(i=>i.k)};})"""
BRAIN=os.environ.get('BOT','smart')
async def run_class(p,cls,turns=1500):
    b,pg=await launch(p);await new_game(pg,cls=cls)
    await pg.add_script_tag(path=os.path.join(os.path.dirname(__file__),'bot.js'))
    await pg.add_script_tag(path=os.path.join(os.path.dirname(__file__),'bot2.js'))
    await pg.evaluate("()=>{actAcceptJob()}")
    per=[];last=-1;cause=None;acts={}
    for t in range(turns):
        a=await pg.evaluate("()=>BOT2.turn()") if BRAIN=='smart' else await pg.evaluate("()=>BOT.turn('fight')")
        kk=str(a).split(' ')[0];acts[kk]=acts.get(kk,0)+1
        st=await pg.evaluate("()=>[G.depth,G.hero.creds,G.hero.hp,G.hero.mhp,G.over?(G.cause||G.deathCause||'dead'):null]") if t%10==0 or a in('ascend','over') else None
        if st:
            if st[0]!=last:per.append({'floor':st[0],'turn':t,'creds':st[1],'hp':f"{st[2]}/{st[3]}"});last=st[0]
            if st[4]:cause=st[4];break
        if t%200==0:await close_modals(pg)
    d=await pg.evaluate("()=>({floor:G.depth,lvl:G.hero.lvl,creds:G.hero.creds,over:!!G.over,log:G.log.slice(-4).map(l=>l.m)})")
    errs=pg.errs;await b.close();return {'cls':cls,'end':d,'cause':cause,'floors':per,'acts':acts,'errors':errs}
async def main(runs=1,turns=1500):
    async with async_playwright() as p:
        b,pg=await launch(p);await new_game(pg,god=True)
        audit=await pg.evaluate(AUDIT_JS);classes=await pg.evaluate(CLASS_JS);await b.close()
        res={'upgrade_audit':{'weapons_no_change':[w['k'] for w in audit['weapons'] if not w.get('changes',True)],
             'implants_no_change':[{'k':i['k'],'name':i.get('name'),'impLevel':i.get('impLevel')} for i in audit['implants'] if not i.get('statsThatMoved')],
             'detail':audit},'classes':classes,'runs':[]}
        sem=asyncio.Semaphore(int(os.environ.get('PAR','5')))
        async def one(c):
            async with sem:return await run_class(p,c,turns)
        res['runs']=await asyncio.gather(*[one(c['cls']) for c in classes for _ in range(runs)])
        summ={}
        for r in res['runs']:
            s_=summ.setdefault(r['cls'],{'runs':0,'floors':[],'killers':{},'creds':[]});s_['runs']+=1;s_['floors'].append(r['end']['floor']);s_['creds'].append(r['end']['creds'])
            k=(r['end']['log'][-1] if r['end']['over'] and r['end']['log'] else 'alive');k=k.replace('You were killed by ','').rstrip('.');s_['killers'][k]=s_['killers'].get(k,0)+1
        for c,v in summ.items():v['avg_floor']=round(sum(v['floors'])/len(v['floors']),1);v['best']=max(v['floors'])
        res['summary']=summ
        print(report('balance',res));return res
if __name__=='__main__':
    r=asyncio.run(main(int(sys.argv[1]) if len(sys.argv)>1 else 1,int(sys.argv[2]) if len(sys.argv)>2 else 1500))
    print('WEAPONS NO CHANGE:',r['upgrade_audit']['weapons_no_change'])
    print('IMPLANTS NO CHANGE:',r['upgrade_audit']['implants_no_change'])
    for c in r['classes']:print('CLASS',c)
    for c,v in r['summary'].items():print('SUMMARY',c,'avg floor',v['avg_floor'],'best',v['best'],'floors',v['floors'],'killers',sorted(v['killers'].items(),key=lambda x:-x[1])[:4])
    print('ERRORS',[e for x in r['runs'] for e in x['errors']][:5])
