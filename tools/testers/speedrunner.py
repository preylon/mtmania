# SPEEDRUNNER: ignores loot and fights, beelines for the exit every floor, and pokes at every shortcut
# (skipping the key, picking floors from the elevator it hasn't unlocked, rapid floor hopping).
import asyncio,sys,time;from harness import *
async def main(floors=8):
    async with async_playwright() as p:
        b,pg=await launch(p);await new_game(pg,god=True)
        await pg.add_script_tag(path=os.path.join(os.path.dirname(__file__),'bot.js'))
        res={'floors':[],'exploits':[],'stuck':[],'errors':[]}
        # street: accept the job to unlock floor 1
        await pg.evaluate("()=>{try{actAcceptJob()}catch(e){}}")
        for f in range(floors):
            d0=await pg.evaluate("()=>G.depth");t0=time.time();turns=0;acts={}
            # exploit probes before doing it legit
            pr=await pg.evaluate("""()=>{const h=G.hero,L=G.L,o={};const save=h.pos;
              h.pos=L.exit;const d=G.depth;o.ascendNoKey=(G.unl!=null&&G.depth+1>G.unl)?(actAscend()&&G.depth>d):false;if(G.depth!==d)return o;
              o.elevatorSkip=false;try{o.elevatorSkip=actElevator(d+3)&&G.depth===d+3;}catch(e){}if(G.depth!==d)return o;
              h.pos=save;return o;}""")
            for k,v in pr.items():
                if v:res['exploits'].append({'floor':d0,'probe':k})
            while turns<900:
                a=await pg.evaluate("()=>BOT.turn('speed')");acts[a]=acts.get(a,0)+1;turns+=1
                if a=='ascend' or a=='over':break
                if a=='over':break
                if turns%50==0:await pg.evaluate("()=>{G.hero.hp=G.hero.mhp}")
                if turns%300==0:await close_modals(pg)
            d1=await pg.evaluate("()=>G.depth")
            res['floors'].append({'from':d0,'to':d1,'turns':turns,'acts':acts,'sec':round(time.time()-t0,1)})
            if d1==d0:res['stuck'].append({'floor':d0,'acts':acts});await pg.evaluate("()=>{G.unl=Math.max(G.unl||0,G.depth+1)}")
        res['errors']=pg.errs;await b.close();print(report('speedrunner',res));return res
if __name__=='__main__':r=asyncio.run(main(int(sys.argv[1]) if len(sys.argv)>1 else 8));print(json.dumps({k:(v if k!='floors' else [(x['from'],x['to'],x['turns']) for x in v]) for k,v in r.items()})[:2000])
