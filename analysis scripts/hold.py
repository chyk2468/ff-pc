# for every hold of fire / jump: mouse movement and how much the picture changed, frame by frame
import re,sys,cv2,numpy as np,pickle,os
from pathlib import Path
from collections import defaultdict
S=os.path.dirname(os.path.abspath(__file__)); D=[d for d in sorted(Path("Test logs").iterdir()) if d.name>"2026-12-16 02-07"]
tot=defaultdict(lambda:[0,0]); rows=[]; out=[]
for d in D:
    log=(d/"log.txt").read_text(encoding="utf-8"); m=re.search(r"log time - ([\d.]+)",log)
    if not m: continue
    beg=float(m[1]); ev=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    c=cv2.VideoCapture(str(d/"video.mp4")); prev=None; cam=[]; n=0
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); H,W=g.shape; g=g[int(H*.03):int(H*.40),int(W*.22):int(W*.60)].astype(np.int16)
        if prev is not None: cam.append((n/30+beg,float(np.abs(g-prev).mean())))
        prev=g; n+=1
    out.append((d.name,ev,cam)); ct=np.array([a for a,_ in cam]); cv=np.array([b for _,b in cam])
    held={}; 
    mouse=[(t,*map(int,re.findall(r"[+-]\d+",x)[:2])) for t,k,x in ev if k=="mouse" and "finger" in x]
    spans=[]
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k=="press": held[key]=t
        elif k=="release" and key in held: spans.append((key,held.pop(key),t))
    def state(t):
        for key,a,b in spans:
            if key=="Left click" and a<=t<=b: return "fire first 0.3s" if t-a<.3 else "fire later"
        if any(key=="Space" and a<=t<=a+.8 for key,a,b in spans): return "jump"
        if any(key in "WASD" and a<=t<=b for key,a,b in spans): return "run"
        return "stand"
    for t,dx,dy in mouse:
        if abs(dx)+abs(dy)<60: continue
        w=(ct>t-.07)&(ct<=t+.06)
        if w.any(): s=state(t-.05); tot[s][0]+=w.sum(); tot[s][1]+=(cv[w]<.6).sum()
    for key,a,b in spans:
        if key=="Left click" and b-a>.25:
            mm=[(dx,dy) for t,dx,dy in mouse if a<t<b+.05]; w=(ct>a)&(ct<b); rows.append((d.name[11:],a,b-a,sum(abs(x)+abs(y) for x,y in mm),100*(cv[w]<.6).mean() if w.any() else 0))
pickle.dump(out,open(S+"/hold.pkl","wb"))
for s,(n,f) in tot.items(): print(f"{s:16} {n:5} frames with the mouse moving, camera frozen {100*f/max(1,n):4.1f}%")
print("fire holds: session, start, length, mouse px, frozen%"); [print(f"  {a} {b:7.2f} {c:5.2f}s {d:6} {e:4.0f}%") for a,b,c,d,e in rows]
