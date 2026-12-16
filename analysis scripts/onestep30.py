"""Is the 18 ms wait after the first small step needed? Old landings sent the first step and the movement together ("one step"), newer ones wait ("split").
If the game loses nothing but the dead zone in both, the wait can go."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18","/n24"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb"))
for p,n in(("n17","2026-12-16 14-07-08"),("n18","2026-12-16 14-37-47"),("n24","2026-12-16 16-44-00")): ON[n]=pickle.load(open(f"{S}/{p}/on_{n}.pkl","rb"))
F=lambda z:172*abs(z)+1025*z*z; D=.0235; A=[]
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); nan=np.isnan(fv); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4:
                q=np.array([(z[0],z[3]-cur[0][3],(z[4]-cur[0][4])/2.23) for z in cur]); t1=q[1,0]; X=lambda t:q[max(0,np.searchsorted(q[:,0],t+1e-6,"right")-1),1]; split=q[2,0]-t1>.015 and np.hypot(*q[1,1:])<.0245
                for W in(.06,.12,.25):
                    end=t1+W+(.018 if split else 0)
                    if end>q[-1,0]+.01: break
                    i0,i1=np.searchsorted(ft,[q[0,0]+L,end+L+.03])
                    if nan[i0:i1].any(): continue
                    T=np.arange(t1,end+.001,.004); P=np.array([X(t) for t in T]); g=np.sign(P)*np.maximum(0,F(P)-F(D)); sl=np.array([.44 if st(t) and not ch[np.searchsorted(ct,t)-1][1] and not any(.1<t-z<.9 for z in sp) else 1. for t in T]); e=(np.diff(g,prepend=0)*sl).sum(); ok=np.all(np.diff(np.abs(P))>=-1e-4)
                    if ok: A.append((k,split,W,abs(q[1,1])-D if not split else abs(X(t1+.022))-abs(q[1,1]),e,cu(end+.0)-cu(q[0,0])))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
A=np.array(A,float); sc={}
for k in set(A[:,0]): z=(A[:,0]==k)&(A[:,2]==.25)&(abs(A[:,4])>6); sc[k]=np.median(A[z,5]/A[z,4]) if z.sum()>5 else 1.05
e=A[:,4]*np.array([sc[k] for k in A[:,0]]); y=A[:,5]; rng=np.random.default_rng(0); print("recording speeds",{list(fr)[int(k)][11:16]:round(v,2) for k,v in sc.items()})
for W in(.06,.12,.25):
    for nm,s in(("split (18 ms wait)",1),("one step (no wait)",0)):
        for lo,hi in((-1,.02),(.02,.06),(.06,9)):
            z=np.flatnonzero((A[:,2]==W)&(A[:,1]==s)&(A[:,3]>=lo)&(A[:,3]<hi)&(abs(e)>5))
            if len(z)>7: f=lambda z:(e[z]*y[z]).sum()/(e[z]**2).sum(); b=[f(rng.choice(z,len(z))) for _ in range(300)]; print(f"  first {int(W*1000)} ms, {nm}, first movement {max(0,lo)*2408:.0f}-{hi*2408 if hi<1 else 999:.0f} px: received {f(z):.2f} ({np.percentile(b,5):.2f}..{np.percentile(b,95):.2f}) n={len(z)}")
