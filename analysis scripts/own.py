# old drag sessions: does the game's fire knob point at our fire finger (= it owns the aim), by what else is pressed?
import cv2,numpy as np,os,re,sys
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.dirname(os.path.abspath(__file__))+"/ring.py").read(); exec(src[src.index("def ring"):src.index("for sess in")])
B=defaultdict(lambda:[0,0,0])
for d in sorted(Path("Test logs").iterdir()):
    if not "2026-12-16 01-40-30"<d.name<"2026-12-16 02-00": continue
    log=(d/"log.txt").read_text(encoding="utf-8"); m=re.search(r"log time - ([\d.]+)",log); beg=float(m[1]); ev=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    pts=[]; held=set(); look=False; s=None; jump=-9
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k=="press":
            held.add(key); s=t if key=="Left click" else s; jump=t if key=="Space" else jump
        elif k=="release": held.discard(key); s=None if key=="Left click" else s
        elif k=="camera": look=" down " in x
        elif k=="mouse" and s and t-s>.12 and "fire finger" in x:
            px,py=map(float,re.search(r"at ([\d.]+), ([\d.]+)",x).groups()); ox,oy=(px-.8141)*2772,(py-.6904)*1272
            if np.hypot(ox,oy)>110: pts.append((t,ox,oy,("jump" if t-jump<.8 else "run" if held&set("WASD") else "stand")+(" +look finger" if look else "")))
    c=cv2.VideoCapture(str(d/"video.mp4")); n=0; fr={round((p[0]-beg-.0)*30):p for p in pts}
    while True:
        ok=c.grab()
        if not ok: break
        if n in fr:
            _,f=c.retrieve(); v=ring(f); t,ox,oy,q=fr[n]
            if v:
                r=np.hypot(v[0],v[1]); a=abs((np.degrees(np.arctan2(v[1],v[0])-np.arctan2(oy,ox))+180)%360-180); B[q][0]+=1; B[q][1]+=r>18 and a<40; B[q][2]+=r<=12
        n+=1
for q,(n,y,z) in sorted(B.items()): print(f"{q:22} n={n:4}  knob follows our fire finger {100*y/n:3.0f}%   knob at rest {100*z/n:3.0f}%")
