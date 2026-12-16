# newest sessions, not firing: how far does the background turn per mouse movement, standing / running / jumping
import os,re,sys,cv2,numpy as np
from pathlib import Path
from collections import defaultdict
src=open(os.path.dirname(os.path.abspath(__file__))+"/follow.py").read(); exec(src[src.index("orb="):src.index("def shift")])
def flow(a,b):
    if a is None or a[0] is None or b[0] is None: return None
    m=[i for i in bf.match(a[1],b[1]) if i.distance<40]
    if len(m)<10: return None
    v=np.array([b[0][i.trainIdx]-a[0][i.queryIdx] for i in m]); mv=v[np.abs(v).max(1)>1.2]
    if len(mv)<8: return 0.0 if len(v)>40 else None
    best=max(mv[::max(1,len(mv)//80)],key=lambda c:(np.abs(mv-c).max(1)<8).sum()); ok=np.abs(mv-best).max(1)<8
    return float(np.median(mv[ok,0])) if ok.sum()>=8 and ok.mean()>.3 else None
G=defaultdict(list)
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 02-07-31": continue
    log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1]); ev=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    c=cv2.VideoCapture(str(d/"video.mp4")); p=None; F=[]; n=0
    while True:
        ok,f=c.read()
        if not ok: break
        q=feats(f); F.append((n/30+beg,flow(p,q))); p=q; n+=1
    held=set(); jump=fire=-9
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k=="press": held.add(key); jump=t if key=="Space" else jump
        elif k=="release": held.discard(key); fire=t if key=="Left click" else fire
        elif k=="mouse" and "finger" in x and "Left click" not in held and t-fire>.25:
            dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2])
            if not 60<abs(dx)<330 or abs(dy)>abs(dx): continue
            for lag in (0,.05,.1): 
                v=[s for tt,s in F if t-.1+lag<tt<=t+lag and s is not None]
                if len(v)>=2: G[(lag,"jump" if .1<t-jump<.8 else "run" if held&set("WASD") else "stand")].append((dx,-np.mean(v)*3))
for lag in (0,.05,.1):
    print(f"lag {lag*1000:.0f} ms",end="  ")
    for s in("stand","run","jump"):
        a=np.array(G[(lag,s)]); 
        if len(a)>5: print(f"{s}: n={len(a)} turn/mouse {(a[:,1]*np.sign(a[:,0])).sum()/np.abs(a[:,0]).sum():.2f} right way {100*(a[:,1]*a[:,0]>0).mean():.0f}% none {100*(np.abs(a[:,1])<3).mean():.0f}%",end=" | ")
    print()
