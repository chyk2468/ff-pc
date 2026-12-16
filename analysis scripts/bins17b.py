import pickle,sys,numpy as np
S=sys.argv[1]; X,Y,G=pickle.load(open(S+"/bins.pkl","rb"))
Z=np.column_stack([X[:,0],X[:,1:5].sum(1),X[:,5:7].sum(1),X[:,7]]); nm=["first step","6-50 ms","50-150 ms","150-400 ms"]
def reg(m,name):
    m=m&(abs(Y)<250)&(np.abs(X).sum(1)>5); sc=np.ones(len(Y))
    if m.sum()<25: return
    for _ in range(15):
        c,*_=np.linalg.lstsq(Z[m]*sc[m,None],Y[m],rcond=None); r=Y[m]-Z[m]@c*sc[m]; ok=abs(r)<3*1.48*np.median(abs(r))+3; idx=np.flatnonzero(m)[ok]
        c,*_=np.linalg.lstsq(Z[idx]*sc[idx,None],Y[idx],rcond=None)
        for k in set(G[m,0]):
            z=idx[G[idx,0]==k]; p=Z[z]@c
            if len(z)>5: sc[G[:,0]==k]=(p*Y[z]).sum()/(p*p).sum()
        c/=c[-1]
    rng=np.random.default_rng(0); b=[]
    for _ in range(300): j=rng.choice(idx,len(idx)); q,*_=np.linalg.lstsq(Z[j]*sc[j,None],Y[j],rcond=None); b.append(q/q[-1])
    print(f"{name:52} n={len(idx):3} ","  ".join(f"{a} {v:+.2f} +-{s:.2f} (typ. {np.median(abs(Z[idx,i])):.0f} deg)" for i,(a,v,s) in enumerate(zip(nm,c,np.std(b,0)))))
sp=G[:,1]==1; hz=G[:,2]>.8*G[:,3]; vt=G[:,2]<.5*G[:,3]
reg(sp,"nudge first, all"); reg(sp&hz,"nudge first, sideways"); reg(sp&hz&(G[:,0]<=5),"   morning (saved movement came in one step)"); reg(sp&hz&(G[:,0]>5),"   afternoon (saved movement spread out)"); reg(sp&~hz,"nudge first, slanted or up/down"); reg(~sp&hz,"one step")
big=abs(X[:,0])>6; reg(sp&big,"nudge first, first real step over 6 degrees"); reg(sp&~big,"nudge first, first real step under 6 degrees")
