# response of the camera per situation, exact touches; works for any set of sessions
import pickle,os,re,sys,json,numpy as np
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; M=pickle.load(open(S+"/"+sys.argv[1],"rb")); L=json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8")); DM={}
def name(x,y): return next((b["name"] for b in L["buttons"] if abs(b["x"]-x)<.0015 and abs(b["y"]-y)<.0015),"?")
T={}; LAT=[]; ALL=[]
for n in sys.argv[2:]:
    d=Path("Test logs")/n; log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1]); rows=[l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]]; end=float(rows[-1][0]); N=int(end*HZ)+400; g=np.arange(N)/HZ; sent=np.zeros(N); mouse=np.zeros(N); pos={}; ev=[]
    sp=float(re.search(r"speed_x ([\d.]+)",log)[1])
    for r in rows:
        t=float(r[0]); i=int(t*HZ)
        if r[1]=="mouse": mouse[i]+=float(r[2])*sp/1920; continue
        p,x=int(r[2]),float(r[3])
        if r[1]=="move" and p in(2,4): sent[i]+=x-pos[p]
        if r[1]!="move": ev.append((t,r[1],p,name(x,float(r[4])) if p>3 else "",x))
        pos[p]=x
    R=M[n]; t=np.array([a for a,_ in R])+beg; C=-np.cumsum([b[0] if b else 0. for _,b in R]); s=np.convolve(sent,np.ones(8)/8,"same"); res=[]
    # the video clock can drift: align in pieces of 30 s
    yaw=np.zeros(N); off0=None
    for a in range(0,N,30*HZ):
        b=min(N,a+30*HZ); best=(-1,0)
        for off in np.arange(-.5,.5,.01):
            q=np.gradient(np.interp(g[a:b],t+off,C)); c=np.corrcoef(s[a:b],q)[0,1] if np.abs(s[a:b]).sum()>.3 else -1
            if c>best[0]: best=(c,off)
        off=best[1] if best[0]>.3 else (off0 or 0); off0=off; yaw[a:b]=np.interp(g[a:b],t+off,C); res.append((round(best[0],2),round(off*1000)))
    print(n,"match, offset per 30 s:",res)
    seg=[]
    for a in range(0,N-300,int(.1*HZ)):
        b=a+int(.1*HZ); t0,t1=a/HZ,b/HZ; e=sent[a:b].sum(); tot=np.abs(sent[a:b]).sum(); y=yaw[b]-yaw[a]
        if tot<.008 or abs(e)<.75*tot: continue
        near=[q for q in ev if t0-.06<q[0]<t1+.0]; names={q[3] for q in near if q[2]>3}; fire=None
        for q in ev:
            if q[0]>t0: break
            if q[2]==4: fire=q[3] if q[1]=="down" else None
        lab=("holding "+fire) if fire else ("tap: "+sorted(names)[0]) if names else "camera finger restarting" if near and any(q[2]==2 for q in near) else "joystick key" if near else "clean"
        seg.append((lab,abs(e),y*np.sign(e),t0))
    ALL.append((n,ev,sent,yaw,seg,log))
    cl=[s for s in seg if s[0]=="clean"]; k=sum(s[2] for s in cl)/max(1e-9,sum(s[1] for s in cl)); print(f"   {k:.0f} deg per screen width, {len(cl)} clean moments; restarts/min {60*sum(q[1]=='down' and q[2]==2 for q in ev)/end:.0f}")
    if len(cl)<15 or k<60: continue
    for s in seg: r=T.setdefault(s[0],[0,0,0,0]); r[0]+=s[2]/k; r[1]+=s[1]; r[2]+=1; r[3]+=s[2]<.2*k*s[1]
print(); [print(f"  {l:32} n={r[2]:4}  turn received {100*r[0]/r[1]:4.0f}%   almost none {100*r[3]/r[2]:3.0f}%") for l,r in sorted(T.items(),key=lambda z:-z[1][2]) if r[2]>7]
pickle.dump(ALL,open(S+"/m5.pkl","wb"))
