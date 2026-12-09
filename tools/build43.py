# Applies the v0.43 fix pass to index.html (idempotent: run once on a v0.42e index.html).
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=os.path.join(R,'index.html');s=open(p).read()
assert 'v043 fix pass' not in s,'already applied'
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
rep("if(!pd||e.target.closest('[data-p]'))return;","if(!pd||e.target.closest('[data-p],.pdmin'))return;")
rep("for(let n=0;n<16;n++)RD.parts.push({x:X(f.p)+.5,y:Y(f.p)+.4,vx:(Math.random()-.5)*10,vy:-Math.random()*8,t:now,c:ty===1","const ty=(d.robot&&!d.synth)?0:d.synth?2:1;for(let n=0;n<16;n++)RD.parts.push({x:X(f.p)+.5,y:Y(f.p)+.4,vx:(Math.random()-.5)*10,vy:-Math.random()*8,t:now,c:ty===1")
rep("FP.mapData=RD.mapCv.getContext('2d',{willReadFrequently:true}).getImageData(0,0,W*16,H*16).data;","FP.mapData=RD.mapCv.getContext('2d',{willReadFrequently:true}).getImageData(0,0,W*16,H*16).data;try{fpTone43(FP.mapData);}catch(e){}")
rep("'Two gang kids at the end of the bar size you up, then decide against it.'","'A song you almost remember comes on. Nobody dances.'")
rep("log('A drunk regular leans over: \"The one with the floor key? Saw them holed up over there.\" He draws it on a napkin. (Marked on your map.)','hi')","log('The bartender leans in: \"The one with the floor key? Holed up over there.\" Draws it on a napkin. (Marked on your map.)','hi')")
rep("tl.textContent='v0.42e · LEGEND","tl.textContent='v0.43 · LEGEND")
rep("['v0.42e','","['v0.43','Fix pass, found with new automated testers (a button-masher, a speedrunner, a balance bot and a screenshot checker that run on every build). Paid upgrades now show exactly what changed — Rook shows damage before → after on every button, surgery says what moved — and TwinTicker upgrades finally raise max HP. Tapping – on the Link Sync no longer opens it. Tap the gun again to cancel aiming. Taps on the game view no longer act like a web page (blue oval, text select, long-press menu). Surgery pods only where there is a ripperdoc; NPCs never stand in the pod. Mirrors are rare. Shaken-down civilians run off instead of vanishing. Bar chatter no longer mentions people who are not there. First-person floors no longer glare white in the clinic. Fixed two hidden errors (death sparks, unknown leg-implant icon).'],\n ['v0.42e','")
js=open(os.path.join(R,'tools','patches','v043.js')).read()
rep("</body>","<script>/* v043 fix pass */\n"+js+"\n</script>\n</body>")
open(p,'w').write(s);print('ok',len(s))
