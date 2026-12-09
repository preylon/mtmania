# Shared Playwright harness for the Mega Tower Mania testers.
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
GAME='file://'+os.path.join(ROOT,os.environ.get('MTM_FILE','index.html'))
OUT=os.path.join(os.path.dirname(__file__),'out');os.makedirs(OUT,exist_ok=True)
async def launch(p,mobile=True):
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=mobile,is_mobile=mobile)
    pg=await ctx.new_page();pg.errs=[]
    pg.on('pageerror',lambda e:pg.errs.append((str(e)+' @ '+(e.stack or '').split('\n')[1].strip() if e.stack and len((e.stack or '').split('\n'))>1 else str(e))[:300]))
    await pg.goto(GAME);await pg.wait_for_timeout(1200)
    return b,pg
async def new_game(pg,cls='enforcer',god=False):
    await pg.evaluate("(c)=>{localStorage.setItem('mtm_tut','1');newGame({name:'Bot',cls:c,diff:UI.cr.diff,look:Object.assign({},UI.cr.look)});beginPlay();}",cls)
    await pg.wait_for_timeout(500);await close_modals(pg)
    if god: await pg.evaluate("()=>{G.hero.hp=G.hero.mhp=9999}")
async def close_modals(pg,n=6):
    await pg.evaluate("()=>{const m=document.getElementById('mirror');if(m){m.classList.add('hide');m.style.display='none';}}")
    for _ in range(n):
        o=await pg.evaluate("()=>{const m=document.getElementById('modal');const open=m&&!m.classList.contains('hide');if(open){try{closeModal()}catch(e){}}return open}")
        if not o:break
        await pg.wait_for_timeout(120)
def report(name,data):
    path=os.path.join(OUT,name+'.json');json.dump(data,open(path,'w'),indent=1);return path
