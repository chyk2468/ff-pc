import re,sys,numpy as np
from pathlib import Path
from collections import defaultdict
agg=defaultdict(lambda:[0.0,0.0,0,0]); lives=[]; pingpong=0; total=0; sp=[]
for d in sorted(Path("Test logs").iterdir()):
    L=[(float(l[:9]),l[11:20].strip(),l[20:]) for l in (d/"log.txt").read_text(encoding="utf-8").splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    held=set(); jump=-9; downs=[]; ups=[]; cur=None; seg=[]
    for t,k,x in L:
        key=x.split(" ->")[0].strip()
        if k=="press": held.add(key); jump=t if key=="Space" else jump
        elif k=="release": held.discard(key)
        elif k=="camera":
            x0=float(re.search(r"at ([\d.]+)",x)[1])
            if "down" in x: cur=(t,x0); downs.append(t)
            else:
                if cur: seg.append((cur[0]+.025,t)); 
                if cur and "starting again" in x: total+=1; lives.append(t-cur[0]); pingpong+=(t-cur[0])<.07
                cur=None
        elif k=="mouse":
            dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2])
            if abs(dx)+abs(dy)<60: continue
            sp.append((abs(dx)+abs(dy))*10)
            s="fire" if "Left click" in held else "jump" if t-jump<.8 else "run" if held&set("WASD") else "stand"
            a=agg[s]; a[0]+=.1; a[3]+=1
            if s!="fire":
                live=sum(max(0,min(t,e)-max(t-.1,b)) for b,e in seg[-12:])+(max(0,t-max(t-.1,cur[0]+.025)) if cur else 0)
                a[1]+=.1-min(.1,live); a[2]+=sum(t-.1<e<=t for _,e in seg[-12:])
for s,(T,D,R,n) in agg.items(): print(f"{s:6} mouse moving {T:5.1f}s" + ("" if s=="fire" else f"  camera finger not working {100*D/T:4.1f}% of it, restarts per second {R/T:.1f}"))
print("edge restarts",total,"of which lived under 70 ms:",pingpong,"median life ms",round(1000*np.median(lives)))
print("mouse speed px/s: median",np.median(sp),"p90",np.percentile(sp,90))
