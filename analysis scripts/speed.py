import numpy as np
exec(open(r"C:/Users/91630/AppData/Local/Temp/claude/s/460932768148/scratchpad/cap.py").read().split("for pk,n,w in")[0])
w=2408; P=[]; ED=[0,300,1000,2500,5000,9000,1e9]; AG=[(0,.06),(.06,.15),(.15,9.1)]
names=["swallowed"]+[f"{a*1000:.0f}-{min(b,1)*1000:.0f} ms, {lo:.0f}-{hi:.0f} px/s" for a,b in AG for lo,hi in zip(ED,ED[1:])]+["fire"]
for n in("2026-12-16 04-21-48","2026-12-16 04-32-02","2026-12-16 05-25-03","2026-12-16 05-28-49"):
    raw,ids,yaw,fire,N=load("mini_all.pkl",n,w); sw=swallow(raw,ids,50); L=np.hypot(raw[0],raw[1]); sp=np.convolve(L,np.ones(12)/12,"same")*HZ; age=np.full(N,9.); ed=np.flatnonzero(np.diff(ids))+1
    for a,b in zip(ed,np.r_[ed[1:],N]):
        nz=np.flatnonzero(L[a:b])
        if len(nz): f=a+nz[0]; age[a:f]=0; age[f:b]=np.arange(b-f)/HZ
    ok=~fire; C=[(raw[0]-sw)*ok]+[sw*ok*(age>=a)*(age<b)*(sp>=lo)*(sp<hi) for a,b in AG for lo,hi in zip(ED,ED[1:])]+[raw[0]*fire]
    P.append((np.gradient(yaw).reshape(-1,5).sum(1),np.stack([c.reshape(-1,5).sum(1) for c in C])))
def fit(P,show=True):
    y=np.concatenate([p[0] for p in P]); C=np.concatenate([p[1] for p in P],1); k=np.abs(y)<150; m=len(y); X0=[np.stack([np.roll(c,l) for l in range(-4,7)],1) for c in C]; g=np.ones(len(C))
    for _ in range(25):
        X=sum(q*c for q,c in zip(g,X0)); h=np.linalg.lstsq(X[k],y[k],rcond=None)[0]; h/=h.sum(); Z=np.stack([c@h for c in X0],1); g=np.linalg.lstsq(Z[k],y[k],rcond=None)[0]
    rng=np.random.default_rng(1); bl=np.arange(m)//100; G=[]
    for _ in range(100):
        s=np.sqrt(np.bincount(rng.integers(0,bl.max()+1,bl.max()+1),minlength=bl.max()+1)[bl]*k); G.append(np.linalg.lstsq(Z*s[:,None],y*s,rcond=None)[0])
    lo,hi=np.percentile(G,[10,90],axis=0)
    for a,b,c,d,q in zip(names,g,lo,hi,C): print(f"  {a:32} {b*w:5.0f} ({c*w:.0f} to {d*w:.0f})  movement {np.abs(q).sum()/w:.1f}")
print("TRAINING/old code"); fit(P[:2]); print("MATCH/new code"); fit(P[2:])
