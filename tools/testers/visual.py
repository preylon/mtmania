# VISUAL CHECKER: catches things you'd only notice by looking.
#  - vanish: at several zoom levels and floors, hides each on-screen character for a frame and checks the picture
#    actually changed where it stands. No change = that character isn't being drawn.
#  - glare: in first person, measures floor brightness facing each way on several floors (blown-out floors).
#  - contact sheet of everything it looked at, for a human glance (out/visual_*.png).
import asyncio,sys,io;from harness import *
from PIL import Image,ImageChops,ImageStat
async def shot(pg):return Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
async def main(floors=(1,4,7,11,16,19),zooms=(8,14,24)):
    async with async_playwright() as p:
        b,pg=await launch(p);await new_game(pg,god=True)
        await pg.evaluate("()=>{actAcceptJob()}")
        res={'vanish':[],'checked':0,'glare':[],'errors':[]};thumbs=[]
        for d in floors:
            await pg.evaluate("(d)=>{if(FP.on)fpToggle();delete G.levels[d];enterFloor(d,true);const L=G.L;for(let i=0;i<N;i++)L.seen[i]=1;}",d)
            await pg.wait_for_timeout(300);await close_modals(pg)
            # put the hero next to someone if possible
            await pg.evaluate("""()=>{const L=G.L,h=G.hero;const m=L.mobs.find(x=>MOBS[x.k].npc||MOBS[x.k].ally)||L.mobs[0];if(m){const j=[1,-1,W,-W].map(o=>m.pos+o).find(j=>pass(j)&&!mobAt(j));if(j!==undefined)h.pos=j;}updateFov();refresh();}""")
            for z in zooms:
                await pg.evaluate("(z)=>{RD.tiles=z;rdResize();}",z);await pg.wait_for_timeout(450);await close_modals(pg)
                tg=await pg.evaluate("""()=>{const L=G.L,h=G.hero,TS=16*RD.S,k=RD.w/RD.cv.clientWidth;const out=[];const add=(id,pos,lab)=>{const x=(RD.ox+(X(pos)+.5)*TS)/k,y=(RD.oy+(Y(pos)+.5)*TS)/k,r=TS/k*.55;if(x>r&&x<390-r&&y>200&&y<740)out.push({id,x,y,r,lab});};
                    add(-1,h.pos,'hero');for(const m of L.mobs){if(!L.vis[m.pos])continue;add(m.id,m.pos,m.k);if(out.length>=5)break;}return out;}""")
                base=await shot(pg);thumbs.append(base.resize((130,281)))
                for t in tg:
                    await pg.evaluate("(id)=>{const L=G.L;if(id<0){G.hero._v43=G.hero.pos;G._podIn40=1;}else{const m=L.mobs.find(x=>x.id===id);if(m){m._v43=m.pos;window.__hid=m;L.mobs.splice(L.mobs.indexOf(m),1);}}}",t['id'])
                    await pg.wait_for_timeout(160);alt=await shot(pg)
                    await pg.evaluate("(id)=>{const L=G.L;if(id<0){G._podIn40=0;}else if(window.__hid){L.mobs.push(window.__hid);window.__hid=null;}}",t['id'])
                    await pg.wait_for_timeout(120)
                    box=tuple(int(v) for v in (max(0,t['x']-t['r']),max(0,t['y']-t['r']*1.6),min(390,t['x']+t['r']),min(844,t['y']+t['r'])))
                    s=2;bb=tuple(v*s for v in box);diff=ImageChops.difference(base.crop(bb),alt.crop(bb)).convert('L')
                    changed=sum(1 for v in diff.getdata() if v>24);res['checked']+=1
                    if changed<6:res['vanish'].append({'floor':d,'zoom':z,'who':t['lab'],'changed_px':changed})
        # glare in first person
        for d in (0,)+tuple(floors[:4]):
            await pg.evaluate("(d)=>{if(d===0){newGame({name:'Bot',cls:'enforcer',diff:UI.cr.diff,look:Object.assign({},UI.cr.look)});beginPlay();}else{delete G.levels[d];enterFloor(d,true);}if(!FP.on)fpToggle();}",d)
            await pg.wait_for_timeout(400);await close_modals(pg)
            for dr in range(4):
                await pg.evaluate("(dr)=>{FP.dir=dr;FP.yaw=null;FP.init=false;FP.pitch=0;}",dr);await pg.wait_for_timeout(350);await close_modals(pg)
                im=await shot(pg);reg=im.crop((0,int(844*.62*2),int(390*.55*2),int(844*.86*2)))
                lum=ImageStat.Stat(reg.convert('L')).mean[0];thumbs.append(im.resize((130,281)))
                if lum>175:res['glare'].append({'floor':d,'dir':dr,'floor_brightness':round(lum)})
        res['errors']=pg.errs;await b.close()
        cols=8;rows=(len(thumbs)+cols-1)//cols;sheet=Image.new('RGB',(130*cols,281*rows))
        for i,t in enumerate(thumbs):sheet.paste(t,((i%cols)*130,(i//cols)*281))
        sheet.save(os.path.join(OUT,'visual_sheet.png'))
        print(report('visual',res));return res
if __name__=='__main__':r=asyncio.run(main());print(json.dumps({k:v for k,v in r.items()})[:3000])
