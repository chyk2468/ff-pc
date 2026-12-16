"""When exactly does the game change camera speed after a key? For every event with turning around it: turn = sum(speed(t) x finger step); find the switching time that explains the received turn best."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18","/n24"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb"))
for p,n in(("n17","2026-12-16 14-07-08"),("n18","2026-12-16 14-37-47"),("n24","2026-12-16 16-44-00")): ON[n]=pickle.load(open(f"{S}/{p}/on_{n}.pkl","rb"))
F=lambda z:np.sign(z)*(172*abs(z)+1025*z*z); sc={'13-10':1.05,'13-20':1.1,'05-28':1.1,'05-25':1.1,'04-32':1.0,'04-21':1.05,'13-53':1.25,'13-32':1.33,'14-07':1.05,'14-37':1.0,'16-44':1.08}; E={"move key ends auto-run":[],"Run key starts auto-run":[],"Jump in auto-run, take-off":[],"Jump in auto-run, landing":[]}
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); nan=np.isnan(fv); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; icon=lambda t:bool(on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]); K=d["keys"]; c=sc[n[11:16]]
    st=[];cur=None
    for r in d["R"]:
        if r[2]==2 and r[1]=="down": cur=[r[3],r[3],False,r[4]]
        elif r[2]==2 and r[1]=="up": cur=None
        elif r[2]==2 and r[1]=="move" and cur:
            z=r[3]-cur[0]
            if cur[2]: st.append((r[0],c*(F(z)-F(cur[1]-cur[0]))))
            elif np.hypot(z,(r[4]-cur[3])/2.23)>.0235: cur[2]=True; st.append((r[0],c*np.sign(z)*max(0,abs(F(z))-F(.0235))))
            cur[1]=r[3]
    st=np.array(st); h=set(); H=[(-9,frozenset())]
    for a,w,x in K: (h.add if w=="press" else h.discard)(x); H.append((a,frozenset(h)))
    ha=[a for a,_ in H]; held=lambda u:H[max(0,np.searchsorted(ha,u)-1)][1]; P=[(a,x) for a,w,x in K if w=="press"]; jumps=[a for a,x in P if x=="Space"]
    for a,x in P:
        before=held(a-1e-4)&set("WASD"); was=icon(a-.06) and icon(a-.12); jb=any(0<a-j<1. for j in jumps)
        def add(nm,A,B):
            i0,i1=np.searchsorted(ft,[A+L,B+L])
            q=st[(st[:,0]>=A)&(st[:,0]<B)]
            if len(q)>4 and np.abs(q[:,1]).sum()>8 and nan[i0:i1+1].sum()==0: E[nm].append((q[:,0]-a,q[:,1],cu(B)-cu(A)))
        if x in "WASD" and not before and was and not jb and not (held(a)&{"Left click"}): add("move key ends auto-run",a-.1,a+.2)
        if x=="Shift" and not before and not icon(a-.06) and icon(a+.25) and not jb and not any(a<b<a+.2 and z in "WASD" for b,z in P): add("Run key starts auto-run",a-.1,a+.2)
        if x=="Space" and not before and was and not any(0<a-j<1.2 for j in jumps if j!=a):
            if not any(a<b<a+.35 and z in "WASD" for b,z in P): add("Jump in auto-run, take-off",a-.05,a+.35)
            if not any(a<b<a+1.2 and z!="Space" and z in("W","A","S","D","Left click") for b,z in P) and not any(a<j<a+1.2 for j in jumps): add("Jump in auto-run, landing",a+.6,a+1.2)
rng=np.random.default_rng(0)
for nm,q in E.items():
    b4,af=(.44,1) if "ends" in nm or "take" in nm else (1,.44); T=np.arange(-.06,.2,.01) if "landing" not in nm else np.arange(.62,1.2,.03)
    cost=np.array([[min(25,abs(y-(np.where(t<tau,b4,af)*s).sum())) for tau in T] for t,s,y in q]); m=cost.mean(0); bs=[T[cost[rng.integers(0,len(q),len(q))].mean(0).argmin()] for _ in range(400)] if len(q) else []
    print(f"{nm}: {len(q)} events, best {1000*T[m.argmin()]:.0f} ms (10-90%: {1000*np.percentile(bs,10):.0f}..{1000*np.percentile(bs,90):.0f})"," error by time:"," ".join(f"{1000*t:.0f}:{v:.1f}" for t,v in list(zip(T,m))[::2]))
