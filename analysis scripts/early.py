import numpy as np
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/cap.py').read().split("for pk,n,w in")[0])
for pk,n,w in(("mini_np.pkl","2026-12-16 04-21-48",2408),("mini.pkl","2026-12-16 03-05-15",2772)):
    raw,ids,yaw,fire,N=load(pk,n,w); sw=swallow(raw,ids,58*w/2408); L=np.hypot(raw[0],raw[1]); since=np.full(N,9.); fs=np.zeros(N)
    edges=np.flatnonzero(np.diff(ids))+1
    for a,b in zip(edges,np.r_[edges[1:],N]):
        nz=np.flatnonzero(L[a:b])
        if len(nz): f=a+nz[0]; since[f:b]=np.arange(b-f)/HZ; fs[a:b]=L[f:f+4].sum()
    ok=~fire; sets=[("swallowed part",(raw[0]-sw)*ok)]
    for lo,hi in((0,100),(100,200),(200,9e9)): sets.append((f"first step, {lo}-{hi:.0f}px jump",sw*ok*(since<.014)*(fs>=lo)*(fs<hi)))
    for lo,hi in((.014,.034),(.034,.054),(.054,.09),(.09,.15),(.15,.3),(.3,.8),(.8,9.1)): sets.append((f"{lo*1000:.0f}-{hi*1000:.0f} ms after it",sw*ok*(since>=lo)*(since<hi)))
    sets.append(("fire finger",raw[0]*fire)); y=np.gradient(yaw).reshape(-1,5).sum(1); k=np.abs(y)<150; m=len(y)
    cols=[c.reshape(-1,5).sum(1) for _,c in sets]; C=[np.stack([np.roll(c,l) for l in range(-4,7)],1) for c in cols]; g=np.ones(len(C))
    for _ in range(30):
        X=sum(q*c for q,c in zip(g,C)); h=np.linalg.lstsq(X[k],y[k],rcond=None)[0]; h/=h.sum(); Z=np.stack([c@h for c in C],1); g=np.linalg.lstsq(Z[k],y[k],rcond=None)[0]
    rng=np.random.default_rng(1); bl=np.arange(m)//100; G=[]
    for _ in range(100):
        s=np.sqrt(np.bincount(rng.integers(0,bl.max()+1,bl.max()+1),minlength=bl.max()+1)[bl]*k); G.append(np.linalg.lstsq(Z*s[:,None],y*s,rcond=None)[0])
    lo,hi=np.percentile(G,[10,90],axis=0); print(n,"shape",h.round(2))
    for (nm,_),a,b,c,q in zip(sets,g,lo,hi,cols): print(f"   {nm:34} {a*w:5.0f} deg/width ({b*w:.0f} to {c*w:.0f})  movement {np.abs(q).sum()/w:.1f} widths")
    # longer windows: does turn per movement settle down?
    for win in(.1,.25,.5,1,2):
        q=int(win*HZ); M=N//q; a=sw[:M*q].reshape(M,q).sum(1); b=np.add.reduceat(np.gradient(yaw)[:M*q],np.arange(0,M*q,q)); f=fire[:M*q].reshape(M,q).any(1); u=~f&(np.abs(a)>20); print(f"   window {win}s: corr {np.corrcoef(a[u],b[u])[0,1]:.2f} n={u.sum()}",end="")
    print()
