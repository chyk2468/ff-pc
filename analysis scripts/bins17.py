"""Which milliseconds after a landing does the game swallow? Received turn = sum over time bins of (share received) x (turn asked in that bin)."""
import pickle,sys,re,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb"))
T=[0,.006,.014,.022,.032,.05,.08,.15,.4]; X=[];Y=[];G=[];W=2408
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None; lab={round(float(l[:9]),2):("split" if "[split]" in l else "jump" if "[jump]" in l else "") for l in d["log"].splitlines() if "look finger down" in l}
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>3:
                t0=cur[1][0]; first=np.hypot((cur[1][3]-cur[0][3])*W,(cur[1][4]-cur[0][4])*1080); gap=cur[2][0]-cur[1][0]
                split=gap>.015 and first<60; base=cur[2][0] if split else t0; x0=cur[0][3]; end=cur[-1][0]; hor=abs(cur[1][3]-x0)*W
                xs=[(z[0]-base,z[3]-x0) for z in cur[1:]]; f=lambda z: np.sign(z)*(172*abs(z)+1025*z*z); row=np.zeros(len(T)-1); prev=xs[0][1] if split else 0.
                m=base+.05; s=.44 if st(m) and not ch[np.searchsorted(ct,m)-1][1] and not any(.1<m-a<.9 for a in sp) else 1
                stop=min(end,base+.4)
                for u,x in (xs[1:] if split else xs):
                    if u>.4: break
                    row[min(len(row)-1,max(0,int(np.searchsorted(T,u+1e-9,"right"))-1))]+=s*(f(x)-f(prev)); prev=x
                y=cu(stop+.04 if stop==end else stop)-cu(cur[0][0]-.0)
                if end-base>.1: X.append(row); Y.append(y); G.append((k,split,hor,first,s,np.sign(row.sum()),cur[0][3]))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
X,Y,G=np.array(X),np.array(Y),np.array(G,float); print(len(Y),"landings,",int(G[:,1].sum()),"split")
def reg(m,name):
    sc=np.ones(len(Y)); m=m&(abs(Y)<250)&(np.abs(X).sum(1)>5)
    for _ in range(8):
        c,*_=np.linalg.lstsq(X[m]*sc[m,None],Y[m],rcond=None); r=Y[m]-X[m]@c*sc[m]; ok=abs(r)<3*1.48*np.median(abs(r))+3
        idx=np.flatnonzero(m)[ok]; c,*_=np.linalg.lstsq(X[idx]*sc[idx,None],Y[idx],rcond=None)
        for k in set(G[m,0]): z=idx[G[idx,0]==k]; p=X[z]@c; sc[G[:,0]==k]=(p*Y[z]).sum()/max(1e-9,(p*p).sum()) if len(z)>5 else 1
        c/=c[-1]
    b=[]
    rng=np.random.default_rng(0)
    for _ in range(200): j=rng.choice(idx,len(idx)); q,*_=np.linalg.lstsq(X[j]*sc[j,None],Y[j],rcond=None); b.append(q/q[-1])
    print(f"{name} (n={len(idx)})"); print("    "," ".join(f"{int(a*1000)}-{int(e*1000)}ms {v:+.2f}±{s:.2f}" for a,e,v,s in zip(T,T[1:],c,np.std(b,0))))
hz=G[:,2]>.8*G[:,3]; reg((G[:,1]==1)&hz,"split landings, mostly sideways"); reg((G[:,1]==1)&hz&(G[:,0]>5),"  only the afternoon recordings"); reg((G[:,1]==0)&hz,"older one-step landings"); reg((G[:,1]==1)&(G[:,2]<.5*G[:,3]),"split landings, first step mostly up/down")
pickle.dump((X,Y,G),open(S+"/bins.pkl","wb"))
