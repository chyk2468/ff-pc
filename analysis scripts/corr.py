# for each test session: did the camera follow the mouse, split by what the player was doing?
import sys,re,cv2,numpy as np,statistics as st
from pathlib import Path
from collections import defaultdict
tot=defaultdict(lambda:[0,0,0]); why=defaultdict(int); downs=0; dur=0
for d in sys.argv[1:]:
    d=Path(d); log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    ev=[(float(l[:9]),l[11:20].strip(),l[20:]) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    dur+=ev[-1][0]
    for t,k,x in ev:
        if k=="camera" and " up " in x: why[x.split(": ")[1]]+=1
    c=cv2.VideoCapture(str(d/"video.mp4")); prev=None; cam=[]
    n=0
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); H,W=g.shape; g=np.float32(g[int(H*.12):int(H*.40),int(W*.22):int(W*.62)]); g=cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        if prev is not None:
            (dx,dy),r=cv2.phaseCorrelate(prev,g,cv2.createHanningWindow(g.shape[::-1],cv2.CV_32F)); cam.append((n/30+beg,abs(dx)+abs(dy)))
        prev=g; n+=1
    ct=np.array([a for a,_ in cam]); cv=np.array([b for _,b in cam])
    held=set(); last=-9; fire=None; jump=-9; i=0; stick=False
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k=="press":
            held.add(key)
            if key=="Space": jump=t
        elif k=="release": held.discard(key)
        elif k=="mouse":
            a,b=map(int,re.findall(r"[+-]\d+",x)[:2])
            if abs(a)+abs(b)<40: continue
            move=any(q in held for q in "WASD"); state="fire" if "Left click" in held else "jump" if t-jump<.9 else "moving" if move else "standing"
            w=(ct>t-.10)&(ct<=t+.10)
            if w.sum()<3: continue
            tot[state][0]+=1; tot[state][1]+=cv[w].sum()<3; tot[state][2]+=(cv[w]<.4).mean()
print("seconds",round(dur),"restart reasons",dict(why))
for s,(n,z,f) in tot.items(): print(f"{s:9} {n:5} fast mouse moves; camera did not react at all in {100*z/n:4.1f}%, frozen frames {100*f/n:4.1f}%")
