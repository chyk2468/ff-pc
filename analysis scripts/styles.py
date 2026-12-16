import numpy as np,re
exec(open(r"C:/Users/91630/AppData/Local/Temp/claude/s/460932768148/scratchpad/cap.py").read().split("for pk,n,w in")[0])
w=2408; P=[]
NM=["swallowed jump","swallowed split","first 60ms jump","first 60ms split","60-150ms jump","60-150ms split","later","fire plain <150ms","fire extra <150ms","fire plain later","fire extra later"]
for n in("2026-12-16 05-25-03","2026-12-16 05-28-49"):
    raw,ids,yaw,fire,N=load("mini_0525.pkl",n,w); sw=swallow(raw,ids,50); log=(Path("Test logs")/n/"log.txt").read_text(encoding="utf-8")
    st=re.findall(r"finger down at [\d., ]+ \[(\w+)\]",log); rows=[l.split(",") for l in (Path("Test logs")/n/"movement.csv").read_text().splitlines()[1:]]
    dn=[r for r in rows if r[1]=="down" and r[2] in("2","4")]; print(n,len(st),len(dn),{k:st.count(k) for k in set(st)})
    style=np.full(N,"",object); age=np.full(N,9.); own=np.zeros(N,int); k=0
    # gloo/grenade fingers also carry [plain]
    L=re.findall(r"camera   ([\w ]+?) finger down at [\d., ]+ \[(\w+)\]",log)
    for i,r in enumerate(dn):
        a=int(float(r[0])*HZ); b=int(float(dn[i+1][0])*HZ) if i+1<len(dn) else N; own[a:b]=int(r[2]); nm,s=L[i] if len(L)==len(dn) else("fire",st[i]); style[a:b]=s if r[2]=="2" or nm=="fire" else "wall"
        L0=np.hypot(raw[0][a:b],raw[1][a:b]); nz=np.flatnonzero(L0); f=a+(nz[0] if len(nz) else 0); age[a:f]=0; age[f:b]=np.arange(b-f)/HZ
    lost=raw[0]-sw; C=[]
    e=raw[0].copy()
    for s in("jump","split"): C.append(lost*(own==2)*(style==s))
    for lo,hi in((0,.06),(.06,.15)):
        for s in("jump","split"): C.append(sw*(own==2)*(style==s)*(age>=lo)*(age<hi))
    C.append(sw*(own==2)*(age>=.15))
    for lo,hi in((0,.15),(.15,9.1)):
        for s in("plain","extra"): C.append(raw[0]*(own==4)*(style==s)*(age>=lo)*(age<hi))
    y=np.gradient(yaw).reshape(-1,5).sum(1); P.append((y,np.stack([c.reshape(-1,5).sum(1) for c in C])))
y=np.concatenate([p[0] for p in P]); C=np.concatenate([p[1] for p in P],1); k=np.abs(y)<150; m=len(y)
X0=[np.stack([np.roll(c,l) for l in range(-4,7)],1) for c in C]; g=np.ones(len(C))
for _ in range(30):
    X=sum(q*c for q,c in zip(g,X0)); h=np.linalg.lstsq(X[k],y[k],rcond=None)[0]; h/=h.sum(); Z=np.stack([c@h for c in X0],1); g=np.linalg.lstsq(Z[k],y[k],rcond=None)[0]
rng=np.random.default_rng(1); bl=np.arange(m)//100; G=[]
for _ in range(200):
    s=np.sqrt(np.bincount(rng.integers(0,bl.max()+1,bl.max()+1),minlength=bl.max()+1)[bl]*k); G.append(np.linalg.lstsq(Z*s[:,None],y*s,rcond=None)[0])
G=np.array(G); lo,hi=np.percentile(G,[10,90],axis=0); print("explained",1-((y-Z@g)[k]**2).sum()/(y[k]**2).sum())
for a,b,c,d,q in zip(NM,g,lo,hi,C): print(f"  {a:20} {b*w:5.0f} deg/width ({c*w:.0f} to {d*w:.0f})  movement {np.abs(q).sum()/w:.1f}")
for a,b in((3,2),(5,4),(8,7),(10,9)): print(NM[a],"better than",NM[b],"in",(G[:,a]>G[:,b]).mean().round(2),"of resamples")
