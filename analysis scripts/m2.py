# exact touches and mouse steps against the true camera turn, after the tap fix
import pickle,os,re,json,numpy as np
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; M=pickle.load(open(S+"/mini_tap.pkl","rb")); L=json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8")); out=[]
for n in ("2026-12-16 02-40-20","2026-12-16 02-42-23","2026-12-16 02-49-06"):
    d=Path("Test logs")/n; log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    rows=[l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]]; end=float(rows[-1][0]); N=int(end*HZ)+300; g=np.arange(N)/HZ; want=np.zeros(N); sent=np.zeros(N); pos={}; ev=[]
    for r in rows:
        t=float(r[0]); i=int(t*HZ)
        if r[1]=="mouse": want[i]+=float(r[2])
        else:
            p,x=int(r[2]),float(r[3])
            if r[1]=="move" and p in(2,4): sent[i]+=x-pos[p]
            if r[1]!="move": ev.append((t,r[1],p,x,float(r[4])))
            pos[p]=x
    R=M[n]; t=np.array([a for a,_ in R])+beg; C=-np.cumsum([b[0] if b else 0. for _,b in R]); ker=np.ones(8)/8; s=np.convolve(sent,ker,"same"); best=(0,0)
    for off in np.arange(-.5,.5,.01):
        c=np.corrcoef(s,np.gradient(np.interp(g,t+off,C)))[0,1]
        if c>best[0]: best=(c,off)
    yaw=np.interp(g,t+best[1],C); out.append((n,ev,want,sent,yaw)); print(n,"match",round(best[0],2),"offset",round(best[1]*1000),"restarts/min",round(60*sum(1 for e in ev if e[1]=="down" and e[2]==2)/end))
pickle.dump(out,open(S+"/m2.pkl","wb"))
W=.10; T={}
for n,ev,want,sent,yaw in out:
    base=[]; seg=[]
    for i in range(0,len(sent)-200,int(W*HZ)):
        a,b=i,i+int(W*HZ); t0,t1=a/HZ,b/HZ; e=sent[a:b].sum(); tot=np.abs(sent[a:b]).sum(); y=yaw[b]-yaw[a]; near=[q for q in ev if t0-.05<q[0]<t1]
        if tot<.02 or abs(e)<.7*tot: continue
        lab="clean" if not near else "restart" if all(q[2]==2 for q in near) else "jump" if any(q[2]>10 and abs(q[3]-.9177)<.001 and abs(q[4]-.703)<.01 for q in near) else "gun/melee" if any(q[2]>10 and q[4]<.25 for q in near) else "fire start/stop" if any(q[2]==4 for q in near) else "other key"
        fire=False
        for q in ev:
            if q[0]>t0: break
            if q[2]==4: fire=q[1]=="down"
        if fire and lab=="clean": lab="clean, firing"
        seg.append((lab,abs(e),y*np.sign(e)))
    k=sum(s[2] for s in seg if s[0]=="clean")/sum(s[1] for s in seg if s[0]=="clean"); print(n[11:],f"{k:.0f} deg per screen width")
    for s in seg: r=T.setdefault(s[0],[0,0,0,0]); r[0]+=s[2]/k; r[1]+=s[1]; r[2]+=1; r[3]+=s[2]<.2*k*s[1]
for l,r in sorted(T.items(),key=lambda z:-z[1][2]): print(f"  {l:17} n={r[2]:4} turn received {100*r[0]/r[1]:4.0f}%   almost none {100*r[3]/r[2]:3.0f}%")
