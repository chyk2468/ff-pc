import pickle,numpy as np,re
from pathlib import Path
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; HZ=250; F=4
def load(pk,n,width):
    R=pickle.load(open(S+pk,"rb"))[n]; d=Path("Test logs")/n; beg=float(re.search(r"log time - ([\d.]+)",(d/"log.txt").read_text(encoding="utf-8"))[1]); rows=[l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]]
    N=int(float(rows[-1][0])*HZ)+400; N-=N%(F*5); g=np.arange(N)/HZ; raw=np.zeros((3,N)); ids=np.zeros(N,int); pos={}; k=0; fire=np.zeros(N,bool); fd=None
    for r in rows:
        if r[1]=="mouse": continue
        i=min(N-1,int(float(r[0])*HZ)); p,x,y=int(r[2]),float(r[3]),float(r[4])
        if p==4 and r[1]=="down": fd=i
        if p==4 and r[1]=="up" and fd is not None: fire[max(0,fd-15):i+25]=1
        if p in(2,4):
            if r[1]=="down": k+=1; ids[i:]=k
            elif r[1]=="move": raw[0,i]+=(x-pos[p][0])*width; raw[1,i]+=(y-pos[p][1])*width/2.2
        pos[p]=(x,y)
    tv=np.array([a for a,_ in R])+beg; C=-np.cumsum([b[0] if b else 0. for _,b in R]); tot=np.convolve(raw[0],np.ones(8)/8,"same"); yaw=np.zeros(N); o0=0
    for a in range(0,N,30*HZ):
        b=min(N,a+30*HZ); best=(-1,0)
        for off in np.arange(-.5,.5,.01):
            c=np.corrcoef(tot[a:b],np.gradient(np.interp(g[a:b],tv+off,C)))[0,1] if np.abs(tot[a:b]).sum()>800 else -1
            if c>best[0]: best=(c,off)
        o0=best[1] if best[0]>.3 else o0; yaw[a:b]=np.interp(g[a:b],tv+o0,C)
    return raw,ids,yaw,fire,N
def swallow(raw,ids,D):
    out=raw[0].copy(); L=np.hypot(raw[0],raw[1]); edges=np.flatnonzero(np.diff(ids))+1
    for a,b in zip(edges,np.r_[edges[1:],len(ids)]):
        c=np.cumsum(L[a:b]); k=np.diff(np.r_[0,np.clip(c-D,0,None)]); l=L[a:b]; out[a:b]*=np.divide(k,l,out=np.zeros_like(k),where=l>0)
    return out
def capped(x,C):  # average over the 4 possible frame phases, as the game's frame start is unknown
    if C is None: return x
    o=np.zeros_like(x)
    for ph in range(F):
        z=np.roll(x,-ph); s=z.reshape(-1,F).sum(1); r=np.divide(np.clip(s,-C,C),s,out=np.ones_like(s),where=s!=0); o+=np.roll(z*np.repeat(r,F),ph)/F
    return o
def score(x,yaw,keep):
    y=np.gradient(yaw).reshape(-1,5).sum(1); s=x.reshape(-1,5).sum(1); k=keep.reshape(-1,5).all(1)&(np.abs(y)<150); X=np.stack([np.roll(s,l) for l in range(-4,7)],1)
    c=np.linalg.lstsq(X[k],y[k],rcond=None)[0]; return 1-((y-X@c)[k]**2).sum()/(y[k]**2).sum(),c.sum()
for pk,n,w in(("mini_np.pkl","2026-12-16 04-21-48",2408),("mini.pkl","2026-12-16 03-05-15",2772),("mini.pkl","2026-12-16 03-24-22",2772)):
    raw,ids,yaw,fire,N=load(pk,n,w); print(n,"(fire excluded)  explained% / deg per width"); 
    for D in(0,30,60,90):
        sw=swallow(raw,ids,D); print(f"  swallow {D:3}:"," ".join(f"cap {C}: {100*a:4.1f}/{b*w:3.0f}" for C in(None,300,200,140,100,80,60,45,30) for a,b in[score(capped(sw,C),yaw,~fire)]))
