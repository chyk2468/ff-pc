"""Camera turn per finger travel by state and by time since Jump. python air32.py <folder with fin.pkl and on_*.pkl> <recording> ..."""
import pickle,sys,numpy as np
A=sys.argv[1:]; W=.1; BINS=[(-.05,.05),(.05,.15),(.15,.3),(.3,.45),(.45,.6),(.6,.75),(.75,.9),(.9,1.05),(1.05,1.3)]
def load(folder,n):
    d=pickle.load(open(folder+"/fin.pkl","rb"))[1][n]; on=pickle.load(open(folder+"/on_"+n+".pkl","rb")); ft,fv=d["ft"],np.nan_to_num(d["fv"]); R=d["R"]; L=float(np.median(d["lag"]))
    cu_=np.cumsum(fv); sp=[t for t,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; keyed=lambda t:ch[np.searchsorted(ct,t)-1][1]; icon=lambda t:bool(on[min(len(on)-1,np.searchsorted(ft,t+L+.03))])
    S=[];x0=x=None;fires=[];a=None;ends=[]
    for r in R:
        if r[1]=="mouse": continue
        if r[2]==2:
            if r[1]=="down": x0=x=r[3]; ends.append(r[0]); dead=True
            elif r[1]=="up": x0=None; ends.append(r[0])
            elif x0 is not None:
                if abs(r[3]-x0)>.0235 or not dead:
                    f=lambda z:np.array([z-x0,(z-x0)*abs(z-x0)]); 
                    if dead: x=x0+np.sign(r[3]-x0)*.0235; dead=False
                    S.append((r[0],*(f(r[3])-f(x)))); x=r[3]
        if r[2]==4:
            if r[1]=="down": a=r[0]
            elif r[1]=="up" and a: fires.append((a,r[0])); a=None
    S=np.array(S); rows=[]
    for t in np.arange(.4,ft[-1]-.4,.033):
        if any(p-.1<t+W and t<q+.15 for p,q in fires) or any(t-.06<e<t+W+.02 for e in ends): continue
        m=(S[:,0]>=t)&(S[:,0]<t+W); b=S[m,1:].sum(0)
        if abs(b[0])<.008: continue
        last=[t+W/2-s for s in sp if s-.1<t+W/2]; since=last[-1] if last else 99
        k=keyed(t+W/2); au=icon(t+W/2) and not k
        rows.append((t,b[0],b[1],np.interp(t+W+L,ft,cu_)-np.interp(t+L,ft,cu_),since,au,k))
    return np.array(rows,float)
def gain(q):  # share of the standing curve 172x+1025x^2, robust: median weighted by the turn expected
    e=172*q[:,1]+1025*q[:,2]; r=q[:,3]/e; o=np.argsort(r); c=np.cumsum(np.abs(e[o])); pick=lambda p:r[o][np.searchsorted(c,c[-1]*p)]; return pick(.25),pick(.5),pick(.75)
if __name__=="__main__":
    for i in range(0,len(A),2):
        q=load(A[i],A[i+1]); print("\n"+A[i+1],len(q),"windows")
        for name,m in (("standing, no jump",(q[:,5]==0)&(q[:,6]==0)&(q[:,4]>1.5)),("W A S D, no jump",(q[:,6]==1)&(q[:,4]>1.5)),("auto-run, no jump",(q[:,5]==1)&(q[:,4]>1.5))):
            if m.sum()>7: print(f"  {name:22} n={m.sum():4} share {gain(q[m])[1]:.2f}  ({gain(q[m])[0]:.2f}..{gain(q[m])[2]:.2f})")
        for lab,st in (("auto",q[:,5]==1),("other",q[:,5]==0)):
            for lo,hi in BINS:
                m=st&(q[:,4]>=lo)&(q[:,4]<hi)
                if m.sum()>7: print(f"  {lab} {lo:+.2f}..{hi:.2f} after jump n={m.sum():4} share {gain(q[m])[1]:.2f}  ({gain(q[m])[0]:.2f}..{gain(q[m])[2]:.2f})")
