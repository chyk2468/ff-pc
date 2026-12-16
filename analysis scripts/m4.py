import pickle,os,numpy as np
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; D=pickle.load(open(S+"/m2.pkl","rb")); K={"2026-12-16 02-40-20":355,"2026-12-16 02-42-23":295,"2026-12-16 02-49-06":378}
A=[(0,.010),(.010,.018),(.018,.026),(.026,.040),(.040,9)]; B=[(0,.006),(.006,.014),(.014,.022),(.022,.034),(.034,9)]; XA=[];XB=[];Y=[]
for n,ev,want,sent,yaw in D:
    k=K[n]; pos={}; first={}; mv=[]
    for l in (Path("Test logs")/n/"movement.csv").read_text().splitlines()[1:]:
        r=l.split(","); t=float(r[0])
        if r[1]=="mouse": continue
        p,x=int(r[2]),float(r[3])
        if r[1]=="down": first[p]=t
        if r[1]=="move" and p==2: mv.append([t,x-pos[p],t-first[p],9.])
        if r[1]=="up" and p==2:
            for q in reversed(mv):
                if q[0]<first[p]: break
                q[3]=t-q[0]
        pos[p]=x
    taps=[e[0] for e in ev if e[2]>10 or e[2]==4]
    for e in ev:
        if e[2]!=2: continue
        t=e[0]
        if e[1]!="up" or any(abs(t-q)<.2 for q in taps): continue
        a,b=t-.11,t+.17
        if a<0 or int(b*HZ)>=len(yaw): continue
        w=[q for q in mv if a<=q[0]<b]
        if sum(abs(q[1]) for q in w)<.03: continue
        XA.append([sum(q[1] for q in w if lo<=q[2]<hi and q[3]>.022) for lo,hi in A]); XB.append([sum(q[1] for q in w if lo<=q[3]<hi) for lo,hi in B[:4]]); Y.append((yaw[int(b*HZ)]-yaw[int(a*HZ)])/k)
X=np.hstack([np.array(XA),np.array(XB)]); Y=np.array(Y); lam=1e-4*np.eye(X.shape[1]); c=np.linalg.solve(X.T@X+lam,X.T@Y); rng=np.random.default_rng(1); bs=[]
for _ in range(300): i=rng.integers(0,len(Y),len(Y)); bs.append(np.linalg.solve(X[i].T@X[i]+lam,X[i].T@Y[i]))
sd=np.std(bs,0); full=c[4]; print("n",len(Y),"fit r",round(np.corrcoef(X@c,Y)[0,1],2)); 
print("after touching down:"); [print(f"  {lo*1000:3.0f}-{min(hi,.2)*1000:3.0f} ms: {100*c[i]/full:4.0f}% arrives (+-{100*sd[i]/full:.0f}), motion used {np.abs(X[:,i]).sum():.2f}") for i,(lo,hi) in enumerate(A)]
print("before lifting:"); [print(f"  {lo*1000:3.0f}-{hi*1000:3.0f} ms: {100*c[5+i]/full:4.0f}% arrives (+-{100*sd[5+i]/full:.0f}), motion used {np.abs(X[:,5+i]).sum():.2f}") for i,(lo,hi) in enumerate(B[:4])]
for w0 in (.010,.014,.018):
    Z=[]
    for a,b in zip(XA,XB): pass
# one number for the last game frame before lifting
A2=np.column_stack([np.array(XA)[:,0]+np.array(XA)[:,1],np.array(XA)[:,2:].sum(1)+np.array(XB)[:,2]+np.array(XB)[:,3],np.array(XB)[:,0]+np.array(XB)[:,1]]); c=np.linalg.lstsq(A2,Y,rcond=None)[0]; b=[]
for _ in range(500): i=rng.integers(0,len(Y),len(Y)); q=np.linalg.lstsq(A2[i],Y[i],rcond=None)[0]; b.append(q/q[1])
print("share arriving: first 18 ms %.2f, middle 1.00, last 14 ms %.2f; 80%% ranges"%(c[0]/c[1],c[2]/c[1]),np.percentile(b,[10,90],0).round(2).tolist())
