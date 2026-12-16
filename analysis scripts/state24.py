"""Around given times: mouse asked, camera got, which run state the app used (from its own finger steps), and which the game showed."""
import pickle,sys,numpy as np
S,n=sys.argv[1:3]; d=pickle.load(open(S+"/fin.pkl","rb"))[1][n]; on=pickle.load(open(S+"/on_"+n+".pkl","rb")); ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); R=d["R"]; mt=np.array([r[0] for r in R if r[1]=="mouse"]); mx=np.cumsum([r[2]*.12/1920 for r in R if r[1]=="mouse"]); F=lambda z:np.sign(z)*(172*abs(z)+1025*z*z)
run=[(float(l[:9]),"on" in l) for l in d["log"].splitlines() if "  run  " in l]; keys=d["keys"]
def app(a,b):  # turn the app thought its finger steps make at full speed, between a and b
    e=0;cur=None
    for r in R:
        if r[0]>b: break
        if r[2]==2 and r[1]=="down": cur=[r[3],r[3]]
        elif r[2]==2 and r[1]=="move" and cur:
            if a<r[0]<=b: e+=F(r[3]-cur[0])-F(cur[1]-cur[0])
            cur[1]=r[3]
    return e
for A in map(float,sys.argv[3:]):
    print(f"--- {A}"); 
    for t in np.arange(A-.25,A+.75,.067):
        h=set()
        for a,w,x in keys:
            if a>t: break
            (h.add if w=="press" else h.discard)(x)
        i=min(len(on)-1,np.searchsorted(ft,t+L)); seen=[v for a,v in run if a<=t]; ask=330*(np.interp(t,mt,mx)-np.interp(t-.067,mt,mx)); j0,j1=np.searchsorted(ft,[t-.067+L,t+L]); got=np.nansum(fv[j0:j1]); full=app(t-.067,t); e=[f"{w[0]}:{x}" for a,w,x in keys if t-.067<a<=t]+[("DN" if r[1]=="down" else "UP")+("look" if r[2]==2 else "btn")+f"{r[3]:.2f}" for r in R if t-.067<r[0]<=t and r[1] in("down","up") and r[2]!=1]
        print(f"{t:7.2f} asked {ask:+5.0f} got {got:+5.0f} | finger worth {full*330/310:+5.0f} at full speed -> app used {'auto-run' if ask and full/ask>1.6 else 'full' if ask and abs(ask)>2 else '-':8} | icon in game {'YELLOW' if on[i] else 'white':6} app sees {'on' if seen and seen[-1] else 'off':3} | held {''.join(sorted(k[0] for k in h))} {' '.join(e)}")
