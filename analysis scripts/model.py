import pickle,numpy as np
HZ=250; A=pickle.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/m5.pkl',"rb")); n,ev,sent,yaw,seg,log=A[0]; N=len(yaw); K=372
E=[e for e in ev if e[2] in(2,4)]
T=[]
for k,e in enumerate(E):
    if e[1]!="down": continue
    u=next((q[0] for q in E[k+1:] if q[1]=="up" and q[2]==e[2]),None)
    if u: T.append((e[2],e[0],u,e[3],e[4]))
own=np.zeros(N,int); trav=np.zeros(N); age=np.zeros(N)
for p,d,u,nm,x0 in T:
    a,b=int(d*HZ),int(u*HZ)+1; own[a:b]=p; trav[a:b]=np.cumsum(np.abs(sent[a:b]))*2408; age[a:b]=np.arange(b-a)/HZ
B=5; m=N//B; y=np.gradient(yaw)[:m*B].reshape(m,B).sum(1)/K
L=range(-4,7)
def bins(mask): return (sent*mask)[:m*B].reshape(m,B).sum(1)
def fit(cols,names,keep=None):
    # shared shape h over lags, separate gain per column (alternating least squares)
    C=[np.stack([np.roll(c,l) for l in L],1) for c in cols]; g=np.ones(len(C)); keep=np.ones(m,bool) if keep is None else keep
    for _ in range(30):
        X=sum(gi*c for gi,c in zip(g,C)); h=np.linalg.lstsq(X[keep],y[keep],rcond=None)[0]; h/=h.sum(); Z=np.stack([c@h for c in C],1); g=np.linalg.lstsq(Z[keep],y[keep],rcond=None)[0]
    r=1-((y-Z@g)[keep]**2).sum()/(y[keep]**2).sum(); G=[]
    rng=np.random.default_rng(1); blk=np.arange(m)//100
    for _ in range(60):
        w=np.bincount(rng.integers(0,blk.max()+1,blk.max()+1),minlength=blk.max()+1)[blk]*keep; s=np.sqrt(w)[:,None]; G.append(np.linalg.lstsq(Z*s,y*s[:,0],rcond=None)[0])
    lo,hi=np.percentile(G,[10,90],axis=0); print("explained",round(r,2),"shape"," ".join(f"{l*20}:{q:.2f}" for l,q in zip(L,h)))
    for a,b,c,d,c0 in zip(names,g,lo,hi,cols): print(f"   {a:26} gain {b:5.2f}  ({c:.2f} to {d:.2f})  movement {np.abs(c0).sum():.1f} widths")
def by(edges,val,p,u): return [bins((own==p)&(val>=a)&(val<b)) for a,b in zip(edges,edges[1:])],[f"{'look' if p==2 else 'fire'} {a:g}-{b:g} {u}" for a,b in zip(edges,edges[1:])]
tr=[0,30,60,100,180,300,600,1200,1e5]
c1,n1=by(tr,trav,2,"px moved"); c2,n2=by([0,30,60,100,180,300,1e5],trav,4,"px moved"); print("BY TRAVEL"); fit(c1+c2,n1+n2)
sp=np.abs(np.convolve(sent,np.ones(12)/12,"same"))*2408*HZ; ok=trav>100
c1,n1=by([0,100,300,700,1500,3000,6000,1e6],np.where(ok,sp,-1),2,"px/s"); c2,n2=by([0,300,1500,6000,1e6],np.where(ok,sp,-1),4,"px/s"); print("BY SPEED (after 100 px)"); fit(c1+c2+[bins((own>0)&~ok)],n1+n2+["first 100 px"])
c1,n1=by([0,.018,.04,.08,.15,.3,.6,1.2,99],age,2,"s old"); c2,n2=by([0,.018,.04,.08,.15,.3,.6,99],age,4,"s old"); print("BY AGE"); fit(c1+c2,n1+n2)
d=np.array([u-a for p,a,u,_,_ in T if p==4]); print("fire holds:",len(d),"median length",np.median(d).round(2),"under 0.15 s:",(d<.15).sum()); pickle.dump((own,trav,age,T),open(__file__[:-8]+"own.pkl","wb"))
