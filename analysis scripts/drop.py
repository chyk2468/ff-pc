import pickle,os,re,numpy as np
from collections import Counter,defaultdict
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/cam.pkl","rb")); R=[]; shown=0
for name,ev,cam in data:
    ct=np.array([a for a,_ in cam]); cv=np.array([c for _,c in cam]); held=set(); s=None; look=None; moved=None
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k=="press":
            held.add(key)
            if key=="Left click": s=t; moved=t; trav=0
        elif k=="release":
            held.discard(key)
            if key=="Left click": s=None
        elif k=="camera": look=t if " down " in x else None
        elif k=="mouse" and s and "fire finger" in x:
            dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2]); px,py=map(float,re.search(r"at ([\d.]+), ([\d.]+)",x).groups())
            if abs(dx)+abs(dy)<60 or held&set("WASD") or "Space" in held: continue
            w=(ct>t-.07)&(ct<=t+.06)
            if w.any(): R.append(((cv[w]<.6).mean(),px,py,dx,dy,t-s,look is not None,name,t))
A=np.array([r[:7] for r in R],float); L=A[:,0]>.6
print("samples",len(A),"locked",L.mean().round(3))
for lab,m in {"look finger also down":A[:,6]>0,"look finger up":A[:,6]==0}.items(): print(f"{lab:24} n={m.sum():5} locked {100*L[m].mean():.0f}%")
print("by finger x:",[(f"{a:.2f}-{a+.05:.2f}",int(((A[:,1]>=a)&(A[:,1]<a+.05)).sum()),f"{100*L[(A[:,1]>=a)&(A[:,1]<a+.05)].mean():.0f}%") for a in np.arange(.5,.98,.05)])
print("by finger y:",[(f"{a:.1f}",int(((A[:,2]>=a)&(A[:,2]<a+.1)).sum()),f"{100*L[(A[:,2]>=a)&(A[:,2]<a+.1)].mean():.0f}%") for a in np.arange(0,1,.1)])
up=np.abs(A[:,4])>2*np.abs(A[:,3]); side=np.abs(A[:,3])>2*np.abs(A[:,4])
for lab,m in {"mostly up":up&(A[:,4]<0),"mostly down":up&(A[:,4]>0),"mostly sideways":side}.items(): print(f"{lab:16} n={m.sum():5} locked {100*L[m].mean():.0f}%")
print("by time into shot:",[(f"{a:.1f}",int(((A[:,5]>=a)&(A[:,5]<a+.3)).sum()),f"{100*L[(A[:,5]>=a)&(A[:,5]<a+.3)].mean():.0f}%") for a in np.arange(0,2.1,.3)])
i=A[:,1]>.55; i&=A[:,1]<.95; i&=A[:,2]>.1; i&=A[:,2]<.9; print("sideways, finger well inside, look finger up: locked",f"{100*L[i&side&(A[:,6]==0)].mean():.0f}% of",(i&side&(A[:,6]==0)).sum()," | look finger down:",f"{100*L[i&side&(A[:,6]>0)].mean():.0f}% of",(i&side&(A[:,6]>0)).sum())
