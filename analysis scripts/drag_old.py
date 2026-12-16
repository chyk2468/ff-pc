# sessions where the fire finger itself was dragged: when did the picture follow?
import pickle,os,re,numpy as np
from collections import defaultdict
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/cam.pkl","rb")); b=defaultdict(lambda:[0,0]); holds=[]
for name,ev,cam in data:
    ct=np.array([a for a,_ in cam]); cv=np.array([c for _,c in cam]); held=set(); s=None; prev=None
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k=="press":
            held.add(key)
            if key=="Left click": s=t; prev=None; acc=[0,0]
        elif k=="release":
            held.discard(key)
            if key=="Left click" and s and t-s>.35 and acc[0]>3: holds.append((name[11:],round(s,2),round(t-s,2),round(100*acc[1]/acc[0]),acc[0]))
            if key=="Left click": s=None
        elif k=="mouse" and s and "fire finger" in x:
            dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2]); px,py=map(float,re.search(r"at ([\d.]+), ([\d.]+)",x).groups())
            if abs(dx)+abs(dy)<60: prev=(px,py); continue
            w=(ct>t-.07)&(ct<=t+.06); n=w.sum(); f=(cv[w]<.6).sum(); run=bool(held&set("WASD"))
            edge=px<=.53 or px>=.96 or py<=.06 or py>=.94
            q="edge" if edge else "inside"; a="first 0.15s" if t-s<.2 else "later"
            if not run and "Space" not in held: b[q+" "+a][0]+=n; b[q+" "+a][1]+=f; acc[0]+=n; acc[1]+=f
            prev=(px,py)
for q,(n,f) in b.items(): print(f"{q:22} {n:5} frames, locked {100*f/max(n,1):4.1f}%")
h=np.array([x[3] for x in holds]); print("holds",len(h),"locked share per hold: <15%:",(h<15).sum()," 15-50%:",((h>=15)&(h<50)).sum()," >50%:",(h>=50).sum()); print([x for x in holds if x[3]>=50][:20])
