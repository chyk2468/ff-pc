import pickle,os,re,numpy as np
from collections import defaultdict
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/yaw.pkl","rb"))
# per 100 ms mouse line: picture shift in x over the same 100 ms (with lag) against mouse dx, by state
for lag in (.0,.03,.06,.1):
    agg=defaultdict(list)
    for name,ev,res in data:
        t=np.array([r[0] for r in res]); x=np.array([r[1] for r in res]); held=set(); jump=-9; prev=0; speed=float(re.search(r"speed_x ([\d.]+)",next(e[2] for e in ev if e[1]=="settings"))[1]); fs=float(re.search(r"fire_x ([\d.]+)",next(e[2] for e in ev if e[1]=="settings"))[1])
        for tt,k,s in ev:
            key=s.split(" ->")[0].strip()
            if k=="press": held.add(key); jump=tt if key=="Space" else jump
            elif k=="release": held.discard(key)
            elif k=="mouse":
                dx,dy=map(int,re.findall(r"[+-]\d+",s)[:2]); w=(t>tt-.1+lag)&(t<=tt+lag)
                if 40<abs(dx)<260 and w.sum()>=2 and abs(dy)<abs(dx):
                    fire="Left click" in held; air=tt-jump<.8; mv=bool(held&set("WASD"))
                    st="fire" if fire else "jump" if air else "run" if mv else "stand"
                    agg[st].append((dx*(fs if fire else speed),-x[w].mean()*3))
        
    print(f"lag {lag*1000:.0f} ms:",end=" ")
    for s in("stand","run","jump","fire"):
        a=np.array(agg[s]); r=a[:,1]/a[:,0]; print(f"{s}: n={len(a)} turn per travel {np.median(r):.2f} corr {np.corrcoef(a.T)[0,1]:.2f} stuck {100*(np.abs(r)<.1).mean():.0f}% wrong way {100*(r<-.1).mean():.0f}% |",end=" ")
    print()
