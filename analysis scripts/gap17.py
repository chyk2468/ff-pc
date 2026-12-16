"""Is a look finger dead when it lands too soon after another finger on the right half was lifted? By the kind of finger and the gap."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); F=lambda x:np.sign(x)*(172*abs(x)+1025*x*x); Q=[]
sc={'13-10':1.0,'13-20':.96,'05-28':1.04,'05-25':1.05,'04-32':1.0,'04-21':1.0,'13-53':1.29,'13-32':1.25,'14-07':1.04}
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None; last=(-9,"")
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="up" and r[2]!=2 and r[2]!=1 and (r[3]>.5): last=(r[0],"fire" if r[2]==4 else "tap")
        if r[1]=="up" and r[2]==2: last=(r[0],"look")
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4:
                q=np.array([(z[0],z[3]-cur[0][3]) for z in cur]); X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]; a,b=q[0,0],min(q[-1,0],q[1,0]+.3); dead=.022
                e=0; prev=0
                for t in np.arange(a,b+.01,.02):
                    x=X(t); s=.44 if st(t) and not ch[np.searchsorted(ct,t)-1][1] and not any(.1<t-z<.9 for z in sp) else 1
                    e+=s*(F(np.sign(x)*max(0,abs(x)-0) if abs(x)>dead else 0)-F(np.sign(prev)*abs(prev) if abs(prev)>dead else 0)) - (s*np.sign(x)*abs(F(dead)) if abs(x)>dead>=abs(prev) else 0); prev=x
                if b-q[1,0]>.08: Q.append((prev_[1],a-prev_[0],e*sc[n[11:16]],cu(b+.03)-cu(a),n[11:16],a))
            cur=[r]; prev_=last
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
for k in("fire","tap","look"):
    print("after a",k,"finger")
    for lo,hi in((-1,.002),(.002,.006),(.006,.0105),(.0105,.018),(.018,.035),(.035,.06),(.06,.2),(.2,2)):
        q=[z for z in Q if z[0]==k and lo<=z[1]<hi and abs(z[2])>5]
        if len(q)>4: r=np.array([z[3]/z[2] for z in q]); e=np.array([z[2] for z in q]); y=np.array([z[3] for z in q]); print(f"   gap {1000*max(lo,0):.0f}-{1000*hi:.0f} ms: n={len(q):3} received {(e*y).sum()/(e*e).sum():.2f}, median {np.median(r):.2f}, nearly dead (<0.35): {100*(r<.35).mean():.0f}%")
