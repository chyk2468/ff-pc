import pickle,re,os,numpy as np
from pathlib import Path
from collections import defaultdict
D=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/mini.pkl","rb")); rows=[]; lagbest=[]
for n,R in D.items():
    log=(Path("Test logs")/n/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1]); E=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    t=np.array([a+beg+(.28 if n.endswith("02-21-16") else .04) for a,_ in R]); y=np.array([b[0] if b else 0. for _,b in R]); C=np.cumsum(y); Y=lambda u,t=t,C=C: np.interp(u,t,C)
    held=set(); J=G1=Sh=-9; prev=None; rs=[]
    for a,k,x in E:
        key=x.split(" ->")[0].strip()
        if k=="press": held.add(key); J=a if key=="Space" else J; G1=a if key=="1" else G1; Sh=a if key=="Shift" else Sh
        elif k=="release": held.discard(key); 
        elif k=="camera" and " up " in x: rs.append((a,x.split(": ")[1]))
        elif k=="mouse" and "finger" in x:
            dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2]); b=prev if prev and a-prev<.16 else a-.1; prev=a
            st="fire" if "Left click" in held else "gun just out" if a-G1<.6 else "jump" if a-J<.8 else "sprint/run" if held&set("WASD") or a-Sh<.8 else "stand"
            r=[w for u,w in rs if b-.0<u<=a]; rows.append((n,b,a,dx,dy,st,sum("no more" in w for w in r),sum("stopped" in w for w in r),len(r),Y))
for lag in (-.06,-.04,-.02,0,.02,.04,.06):
    X=np.array([r[3] for r in rows if r[8]==0 and abs(r[3])>100],float); Z=np.array([r[9](r[2]+lag)-r[9](r[1]+lag) for r in rows if r[8]==0 and abs(r[3])>100]); lagbest.append((np.corrcoef(X,Z)[0,1],lag)); print(f"lag {lag*1000:3.0f} ms  match between mouse and true turn {np.corrcoef(X,Z)[0,1]:+.3f}")
lag=max(lagbest,key=lambda q:abs(q[0]))[1]; print("best lag",lag)
P=np.array([(r[3],r[9](r[2]+lag)-r[9](r[1]+lag),r[6],r[7]) for r in rows],float); st=np.array([r[5] for r in rows])
g0=(P[:,0]*P[:,1])[(P[:,2]+P[:,3])==0].sum()/(P[:,0]**2)[(P[:,2]+P[:,3])==0].sum(); print(f"degrees per 1000 mouse px without restarts: {1000*g0:.1f}")
for lab in ("stand","sprint/run","jump","gun just out","fire"):
    m=(st==lab)&(abs(P[:,0])>60)
    o=[f"{lab:13} n={m.sum():4}"]
    for q,mm in (("no restart",m&(P[:,2]+P[:,3]==0)),("1 restart",m&(P[:,2]==1)),("2+",m&(P[:,2]>=2))):
        if mm.sum()>5: e=P[mm,0]*g0; o.append(f"{q}: {mm.sum():3}x got {100*(P[mm,1]*np.sign(e)).sum()/abs(e).sum():4.0f}% of the turn, error {np.abs(P[mm,1]-e).mean():5.1f} deg, dead {100*(np.abs(P[mm,1])<.15*abs(e)).mean():3.0f}%")
    print(" | ".join(o))
pickle.dump([(r[:9],float(p[1])) for r,p in zip(rows,P)],open(os.path.dirname(os.path.abspath(__file__))+"/gain.pkl","wb"))
