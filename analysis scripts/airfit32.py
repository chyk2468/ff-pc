"""Fits auto-run share, in-air share and the in-air time step by step; every recording is also judged with the values fitted on the others."""
import sys,pickle,numpy as np,itertools; sys.path.insert(0,"analysis scripts")
S=sys.argv[1]; RS=[("n32","2026-12-16 17-32-13"),("n26","2026-12-16 17-17-04"),("n17","2026-12-16 14-07-08"),("n25","2026-12-16 16-53-23")]; W=.1
def prep(folder,n):
    d=pickle.load(open(f"{S}/{folder}/fin.pkl","rb"))[1][n]; on=pickle.load(open(f"{S}/{folder}/on_{n}.pkl","rb")); ft,fv=d["ft"],np.nan_to_num(d["fv"]); R=d["R"]; L=float(np.median(d["lag"])); cu_=np.cumsum(fv)
    sp=np.array([-99]+[t for t,w,x in d["keys"] if w=="press" and x=="Space"]); h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; st=[];x0=None;fires=[];a=None;ends=[];dead=True
    for r in R:
        if r[2]==2 and r[1]!="mouse":
            if r[1]=="down": x0=x=r[3]; dead=True; ends.append(r[0])
            elif r[1]=="up": x0=None; ends.append(r[0])
            elif x0 is not None and (abs(r[3]-x0)>.0235 or not dead):
                f=lambda z:172*(z-x0)+1025*(z-x0)*abs(z-x0)
                if dead: x=x0+np.sign(r[3]-x0)*.0235; dead=False
                t=r[0]; au=bool(on[min(len(on)-1,np.searchsorted(ft,t+L+.03))]) and not ch[np.searchsorted(ct,t)-1][1]
                st.append((t,f(r[3])-f(x),t-sp[np.searchsorted(sp,t,"right")-1],au)); x=r[3]
        if r[1]=="down" and r[2]==4: a=r[0]
        if r[1]=="up" and r[2]==4 and a: fires.append((a,r[0])); a=None
    T=np.array([t for t in np.arange(.4,ft[-1]-.4,W) if not any(p-.1<t+W and t<q+.15 for p,q in fires) and not any(t-.06<e<t+W+.02 for e in ends)])
    return np.array(st,float),T,np.interp(T+W+L,ft,cu_)-np.interp(T+L,ft,cu_)
D={n:prep(f,n) for f,n in RS}
def err(n,auto,air,s,e,G=None):
    st,T,got=D[n]; a=(st[:,3]==1); inair=(st[:,2]>s)&(st[:,2]<e); k=np.where(a,np.where(inair,air,auto),1.)
    c=np.concatenate([[0],np.cumsum(st[:,1]*k)]); p=c[np.searchsorted(st[:,0],T+W)]-c[np.searchsorted(st[:,0],T)]
    if G is None: G=min(np.arange(.9,1.35,.02),key=lambda g:np.abs(got-g*p).sum())
    return np.abs(got-G*p).sum()/np.abs(got).sum(),G
grid=list(itertools.product((.4,.44,.48),(1.,1.1,1.2,1.3,1.4),(0,.03,.06,.1),(.8,.85,.9,.95)))
tab={n:{g:err(n,*g)[0] for g in grid} for n in D}; now=(.44,1.,.1,.9)
for n in D:
    other=min(grid,key=lambda g:sum(tab[m][g] for m in D if m!=n)); own=min(grid,key=tab[n].get)
    print(n[11:],f"wrong now {100*tab[n][now]:.1f}%  with values from the OTHER recordings {100*tab[n][other]:.1f}% {other}  best possible {100*tab[n][own]:.1f}% {own}  scale {err(n,*own)[1]:.2f}")
b=sorted(grid,key=lambda g:sum(t[g] for t in tab.values())); print("together:",[(g,round(100*sum(t[g] for t in tab.values())/len(tab),1)) for g in b[:6]],"now",round(100*sum(t[now] for t in tab.values())/len(tab),1))
