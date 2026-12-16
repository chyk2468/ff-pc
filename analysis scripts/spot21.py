"""Turn received per landing spot, one value per finger (after the dead zone), against the game's curve. Landing spots pooled over recordings."""
import pickle,sys,re,numpy as np,collections
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18","/n21"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb"))
for p,n in(("n17","2026-12-16 14-07-08"),("n18","2026-12-16 14-37-47"),("n21","2026-12-16 16-44-00")): ON[n]=pickle.load(open(f"{S}/{p}/on_{n}.pkl","rb"))
F=lambda z:np.sign(z)*(172*abs(z)+1025*z*z); D=.023; FI=[]
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>5:
                q=np.array([(z[0],z[3]-cur[0][3],z[4]-cur[0][4]) for z in cur]); X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]; t0,t1=q[0,0],q[-1,0]; e=0; prev=0.; armed=False
                for t in np.arange(t0,t1+.01,.016):
                    x=X(t); s=.44 if st(t) and not ch[np.searchsorted(ct,t)-1][1] and not any(.1<t-z<.9 for z in sp) else 1
                    if not armed and np.hypot(x,q[max(0,np.searchsorted(q[:,0],t)-1),2]/2.23)>D: armed=True; prev=np.sign(x)*min(abs(x),D)
                    if armed: e+=s*(F(x)-F(prev)); prev=x
                y=cu(t1+.03)-cu(t0); FI.append((k,round(cur[0][3],2),round(cur[0][4],2),e,y,t0,t1-t0,cur[-1][3]))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
Q=np.array(FI,float); Q=Q[(abs(Q[:,3])>8)&(abs(Q[:,4])<400)]; names=list(fr); pickle.dump((names,Q),open(S+"/spot21.pkl","wb"))
ref={}
for k in set(Q[:,0]):
    z=(Q[:,0]==k)&(Q[:,1]!=.95)&(Q[:,1]!=.96); ref[k]=np.median(Q[z,4]/Q[z,3]) if z.sum()>4 else np.nan
print("speed of each recording, other spots:",{names[int(k)][11:16]:round(v,2) for k,v in ref.items()}); r=Q[:,4]/Q[:,3]/np.array([ref[k] for k in Q[:,0]]); rng=np.random.default_rng(0)
def show(nm,z):
    v=r[z&~np.isnan(r)]
    if len(v)<5: return
    b=[np.median(rng.choice(v,len(v))) for _ in range(400)]; print(f"  {nm:44} n={len(v):4} median {np.median(v):.2f} ({np.percentile(b,5):.2f}..{np.percentile(b,95):.2f})  nearly dead (<0.4): {100*(v<.4).mean():3.0f}%")
for rec in (None,"16-44-00","14-07-08","14-37-47"):
    m=np.ones(len(Q),bool) if rec is None else Q[:,0]==[n[11:] for n in names].index(rec); print("ALL" if rec is None else rec)
    for (a,b),c in collections.Counter((a,b) for a,b in Q[m][:,1:3]).most_common(7):
        for w,s in((-1,"left"),(1,"right")): show(f"landing {a:.2f},{b:.2f} turning {s}",m&(Q[:,1]==a)&(Q[:,2]==b)&(np.sign(Q[:,3])==w))
