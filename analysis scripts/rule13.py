import pickle,sys,numpy as np
S=sys.argv[1]; N,P=pickle.load(open(S+"/P13.pkl","rb")); W=2408
fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/new/fin.pkl","rb"))[1]}
sp=np.array([min([p[6]+.033-a for a,w,x in fr[N[int(p[0])]]["keys"] if w=="press" and x=="Space" and a<=p[6]+.033] or [99]) for p in P])
wasd=P[:,4]==1; yel=P[:,5]>.035; air=(sp>.1)&(sp<.9); slow=yel&~wasd&~air; d=abs(P[:,3])/W; g=(abs(P[:,1])>12)&(abs(P[:,2])<90)
def fit(m):
    A=np.column_stack([P[m,1],P[m,1]*d[m]]); k=np.linalg.lstsq(A,P[m,2],rcond=None)[0]*W; return k.round()
print("fast",fit(g&wasd&(P[:,0]<6)),"slow",fit(g&slow&(P[:,0]<6)))
F=fit(g&wasd&(P[:,0]<6)); Z=fit(g&slow&(P[:,0]<6))
v12=np.where(wasd,223+1649*d,137+650*d); new=np.where(slow,Z[0]+Z[1]*d,F[0]+F[1]*d)
for i,n in enumerate(N):
    out=[]
    for nm,c in(("finger only",np.full(len(P),300.)),("last version",v12),("new rule",new)):
        # what the camera really did divided by what the rule expects, in runs of 3 pieces (0.2 s)
        ii=np.flatnonzero(P[:,0]==i); ii=ii[:len(ii)//3*3].reshape(-1,3); e=(P[ii,1]*c[ii]/W).sum(1); y=P[ii,2].sum(1); m=abs(e)>np.percentile(abs(e),70) ; r=y[m]/e[m]; r=r/np.median(r)
        out.append(f"{nm}: middle half {np.percentile(r,25):.2f}..{np.percentile(r,75):.2f}, 10-90% {np.percentile(r,10):.2f}..{np.percentile(r,90):.2f}")
    print(n[11:]," | ".join(out))
