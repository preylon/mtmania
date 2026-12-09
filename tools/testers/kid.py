# LITTLE KID: mashes every part of the screen fast — HUD, menus, D-pad, toolbar, map — in top-down and first person.
# Flags: script errors, NaN/broken numbers, the hero leaving the map, menus that won't close, and anything that grabs keyboard focus
# (focus is what iOS draws the blue oval around).
import asyncio,sys,random;from harness import *
async def main(taps=1500,seed=1):
    random.seed(seed)
    async with async_playwright() as p:
        b,pg=await launch(p);await new_game(pg,god=True)
        res={'taps':0,'focus_grabbers':{},'nan':[],'badpos':[],'stuck_modal':0,'errors':[],'fp_toggles':0}
        stuck=0
        for i in range(taps):
            x=random.randint(2,388);y=random.choice([random.randint(2,840),random.randint(700,840),random.randint(60,200)])
            await pg.touchscreen.tap(x,y);res['taps']+=1
            if random.random()<.03:await pg.wait_for_timeout(250)
            if i%15==0:
                st=await pg.evaluate("""()=>{const h=G.hero,a=document.activeElement,o={};
                  o.focus=a&&a!==document.body?(a.tagName+'#'+(a.id||'')+'.'+String(a.className||'').slice(0,30)):null;
                  o.nan=['hp','mhp','creds','str','lvl'].filter(k=>typeof h[k]!=='number'||!isFinite(h[k]));
                  o.badpos=!(h.pos>=0&&h.pos<N);const m=document.getElementById('modal');o.modal=!!(m&&!m.classList.contains('hide'));o.fp=!!(window.FP&&FP.on);o.depth=G.depth;return o;}""")
                if st['focus']:res['focus_grabbers'][st['focus']]=res['focus_grabbers'].get(st['focus'],0)+1
                if st['nan']:res['nan'].append({'tap':i,'fields':st['nan']})
                if st['badpos']:res['badpos'].append(i)
                stuck=stuck+1 if st['modal'] else 0
                if stuck>=6:res['stuck_modal']+=1;await close_modals(pg);stuck=0
                if G_GOD:await pg.evaluate("()=>{G.hero.hp=G.hero.mhp=9999}")
        res['errors']=pg.errs;await b.close();print(report('kid',res));return res
G_GOD=True
if __name__=='__main__':r=asyncio.run(main(int(sys.argv[1]) if len(sys.argv)>1 else 1500));print(json.dumps(r)[:2500])
