"""Total delay after a landing: how much later than the finger does the camera turn (extra delay D), for landings with and without the 18 ms wait. Total = wait + D."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18","/n24"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb"))
for p,n in(("n17","2026-12-16 14-07-08"),("n18","2026-12-16 14-37-47"),("n24","2026-12-16 16-44-00")): ON[n]=pickle.load(open(f"{S}/{p}/on_{n}.pkl","rb"))
F=lambda z:172*abs(z)+1025*z*z; Z=.0235; sc={'13-10':1.05,'13-20':1.1,'05-28':1.1,'05-25':1.1,'04-32':1.0,'04-21':1.05,'13-53':1.25,'13-32':1.33,'14-07':1.05,'14-37':1.0,'16-44':1.08}; DD=np.arange(-.02,.08,.004); rows=[]
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); nan=np.isnan(fv); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>5 and cur[-1][0]-cur[1][0]>.16:
                q=np.array([(z[0],z[3]-cur[0][3],(z[4]-cur[0][4])/2.23) for z in cur]); t1=q[1,0]; split=q[2,0]-t1>.015 and np.hypot(*q[1,1:])<.0245; T=np.arange(t1-.1,t1+.2,.004); P=np.array([q[max(0,np.searchsorted(q[:,0],t+1e-6,"right")-1),1] for t in T])
                sl=np.array([.44 if st(t) and not ch[np.searchsorted(ct,t)-1][1] and not any(.1<t-z<.9 for z in sp) else 1. for t in T]); g=np.sign(P)*np.maximum(0,F(P)-F(Z)); E=np.cumsum(np.diff(g,prepend=0)*sl)*sc[n[11:16]]; first=abs(np.interp(t1+(.018 if split else 0)+.016,T,np.abs(P)))-Z
                i0,i1=np.searchsorted(ft,[t1-.05+L,t1+.17+L])
                if nan[i0:i1].any() or abs(E[-10])<5:
                    cur=[r]; continue
                U=np.arange(t1+.02,t1+.15,.011); c0=cu(q[0,0]-.0); y=np.array([cu(u) for u in U])-c0; rows.append((n[11:16],split,first,[np.abs(y-np.interp(U-D,T,E)).mean()/max(5,abs(E[-10])) for D in DD]))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
print(len(rows),"landings;",sum(bool(r[1]) for r in rows),"with the wait"); rng=np.random.default_rng(0); C=np.array([r[3] for r in rows]); sp_=np.array([bool(r[1]) for r in rows]); fi=np.array([r[2] for r in rows]); nm=np.array([r[0] for r in rows])
def best(z): return DD[C[z].mean(0).argmin()]*1000
for name,m in(("two recordings with both styles, at random",np.isin(nm,["05-25","05-28"])),("all recordings",np.ones(len(nm),bool))):
    for lo,hi,w in((-1,.06,"small/medium first movement"),(.06,9,"big first movement")):
        a=np.flatnonzero(m&sp_&(fi>=lo)&(fi<hi)); b=np.flatnonzero(m&~sp_&(fi>=lo)&(fi<hi))
        if min(len(a),len(b))<6: continue
        B=[(18+best(rng.choice(a,len(a))))-best(rng.choice(b,len(b))) for _ in range(500)]
        print(f"{name}, {w}: with the wait 18 + {best(a):.0f} = {18+best(a):.0f} ms (n={len(a)}); without {best(b):.0f} ms (n={len(b)}); saved {np.median(B):.0f} ms (10-90%: {np.percentile(B,10):.0f}..{np.percentile(B,90):.0f})")
