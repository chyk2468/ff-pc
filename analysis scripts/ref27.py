"""From which moment does the game count a new look finger? For each finger: turn = curve(distance from where it was DELAY ms after its first step).
DELAY 0 is what the app assumes. The right DELAY gives the smallest error, above all for fingers that start fast."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18","/n24"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb"))
for p,n in(("n17","2026-12-16 14-07-08"),("n18","2026-12-16 14-37-47"),("n24","2026-12-16 16-44-00")): ON[n]=pickle.load(open(f"{S}/{p}/on_{n}.pkl","rb"))
DL=[0,.004,.008,.012,.016,.02,.024,.03,.036,.045,.06,.08]; G2=lambda z:np.sign(z)*(215*abs(z)+1025*z*z); rows=[]
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); nan=np.isnan(fv); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>5:
                q=np.array([(z[0],z[3]) for z in cur]); t1=q[1,0]; X=lambda t:q[max(0,np.searchsorted(q[:,0],t+1e-6,"right")-1),1]; end=min(q[-1,0],t1+.3); i0,i1=np.searchsorted(ft,[q[0,0]+L,end+L+.03])
                split=q[2,0]-q[1,0]>.015
                if split and end-t1>.09 and nan[i0:i1].sum()<2:
                    T=np.arange(t1,end+.001,.008); sl=np.array([.44 if st(t) and not ch[np.searchsorted(ct,t)-1][1] and not any(.1<t-z<.9 for z in sp) else 1. for t in T]); P=np.array([X(t) for t in T]); e=[]
                    for D in DL:
                        xr=X(t1+.018+D) if D>0 else X(t1); z=P-xr; z[T<t1+.018+D]=0; g=G2(z); e.append((np.diff(g,prepend=0)*sl).sum())
                    rows.append((k,cu(end+.03)-cu(q[0,0]),abs(X(t1+.018+.016)-X(t1))/.016,sl.mean(),*e))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
A=np.array(rows,float); Y=A[:,1]; E=A[:,4:]; print(len(A),"landings with a first step and then movement"); big=np.abs(E[:,0])>6; rng=np.random.default_rng(0)
for nm,m in(("slow start  (under 1 width/s)",A[:,2]<1),("medium start (1-2.5)",(A[:,2]>=1)&(A[:,2]<2.5)),("fast start  (over 2.5)",A[:,2]>=2.5)):
    m=m&big; print(nm,"n =",m.sum())
    res=[]
    for j,D in enumerate(DL):
        e=E[m,j]; y=Y[m]; c=(e*y).sum()/(e*e).sum(); r=y/np.where(abs(e)>2,e,np.nan); res.append(np.abs(y-e*1.05).mean()); print(f"     DELAY {1000*D:3.0f} ms: received/expected {c:.2f}, mean error {res[-1]:.1f} deg")
    print("     best DELAY",1000*DL[int(np.argmin(res))],"ms")
pickle.dump(A,open(S+"/ref27.pkl","wb"))
