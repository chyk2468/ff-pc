"""How much of the turn arrives, by finger speed, for settled look fingers. 80 ms pieces; everything in degrees of the game's own curve."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18","/n24"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb"))
for p,n in(("n17","2026-12-16 14-07-08"),("n18","2026-12-16 14-37-47"),("n24","2026-12-16 16-44-00")): ON[n]=pickle.load(open(f"{S}/{p}/on_{n}.pkl","rb"))
F=lambda z:np.sign(z)*(172*abs(z)+1025*z*z); Q=[]; W=.08
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); nan=np.isnan(fv); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4:
                q=np.array([(z[0],z[3]-cur[0][3],(z[4]-cur[0][4])/2.23) for z in cur]); X=lambda t,c=1:q[max(0,np.searchsorted(q[:,0],t)-1),c]; a=q[1,0]+.03
                while a+W<=q[-1,0]+.04:
                    b=a+W; m=(a+b)/2; kd=ch[np.searchsorted(ct,m)-1][1]; s0,s1=st(a-.05),st(b+.05); air=any(.0<m-z<1. for z in sp)
                    i0,i1=np.searchsorted(ft,[a+L,b+L])
                    if s0==s1 and not air and not nan[i0:i1+1].any() and kd==ch[np.searchsorted(ct,a-.15)-1][1]:
                        path=sum(abs(q[i+1,1]-q[i,1]) for i in range(len(q)-1) if a<=q[i+1,0]<b); slow=s0 and not kd; net=X(b)-X(a)
                        if path>0 and abs(net)>.8*path: Q.append((k,path/W,(F(X(b))-F(X(a)))*(.44 if slow else 1),cu(b+.01)-cu(a+.01),slow,m-q[0,0]))
                    a=b
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
Q=np.array(Q,float); Q=Q[abs(Q[:,2])>2.5]; sc={}
for k in set(Q[:,0]): z=(Q[:,0]==k)&(Q[:,1]<1.6)&(Q[:,5]>.1); sc[k]=(Q[z,2]*Q[z,3]).sum()/(Q[z,2]**2).sum() if z.sum()>8 else 1
e=Q[:,2]*np.array([sc[k] for k in Q[:,0]]); y=Q[:,3]; rng=np.random.default_rng(0)
for nm,m in(("not in auto-run",Q[:,4]==0),("auto-run",Q[:,4]==1),("all, finger older than 0.1 s",Q[:,5]>.1)):
    print(nm)
    for lo,hi in((0,.5),(.5,1),(1,1.5),(1.5,2),(2,2.5),(2.5,3),(3,4),(4,12)):
        z=np.flatnonzero(m&(Q[:,1]>=lo)&(Q[:,1]<hi))
        if len(z)>7: f=lambda z:(e[z]*y[z]).sum()/(e[z]**2).sum(); b=[f(rng.choice(z,len(z))) for _ in range(300)]; print(f"   finger {lo}-{hi} widths/s: received {f(z):.2f} ({np.percentile(b,5):.2f}..{np.percentile(b,95):.2f}) n={len(z)}  typical {np.median(abs(e[z]))/W:.0f} deg/s")
pickle.dump(Q,open(S+"/fast26.pkl","wb"))
