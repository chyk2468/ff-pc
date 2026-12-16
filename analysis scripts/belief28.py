"""For each whole movement: the turn the finger should have made with the game's TRUE run state (icon in the video) - if that explains what was received, the app's belief was the error."""
import pickle,sys,numpy as np
S,n=sys.argv[1:3]; d=pickle.load(open(S+"/fin.pkl","rb"))[1][n]; on=pickle.load(open(S+"/on_"+n+".pkl","rb")).astype(bool); sc,out=pickle.load(open(S+"/gest.pkl","rb")); ft=d["ft"]; L=np.median(d["lag"]); R=d["R"]; K=d["keys"]; F=lambda z:np.sign(z)*(172*abs(z)+1025*z*z)
sp=[a for a,w,x in K if w=="press" and x=="Space"]; h=set(); H=[(-9,frozenset())]
for t,w,x in K:
    (h.add if w=="press" else h.discard)(x); H.append((t,frozenset(h)))
ha=[a for a,_ in H]; held=lambda t:H[np.searchsorted(ha,t)-1][1]; icon=lambda t:bool(on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))])
def true(a,b,shift,share,air=True,keys=True):
    e=0;cur=None
    for r in R:
        if r[0]>b+.15: break
        if r[2]==2 and r[1]=="down": cur=[r[3],r[3]]
        elif r[2]==2 and r[1]=="up": cur=None
        elif r[2]==2 and r[1]=="move" and cur:
            if r[0]>=a:
                t=r[0]; slow=icon(t+shift) and not(keys and held(t)&set("WASD")) and not(air and any(.1<t-z<.9 for z in sp)); dead=.024; f=lambda z:np.sign(z)*max(0,abs(F(z))-F(dead)) if abs(z)>dead else 0; e+=(share if slow else 1)*(f(r[3]-cur[0])-f(cur[1]-cur[0]))
            cur[1]=r[3]
    return e*1.06
ok=[o for o in out if not(22<o["a"]<23)]; got=np.array([o["got"] for o in ok]); ask=np.array([o["ask"] for o in ok])*sc; tot=np.array([o["tot"] for o in ok]).sum()
def err(p): k=(p*got).sum()/(p*p).sum(); return 100*np.abs(got-k*p).sum()/(tot*sc),k
print("app as it was:            wrong %.1f%%"%err(ask)[0])
for share in(.36,.4,.44): print(f"true state, share {share}: ",[f"icon {int(1000*s):+d} ms: {err(np.array([true(o['a'],o['b'],s,share) for o in ok]))[0]:.1f}%" for s in(-.1,-.066,-.033,0,.033,.066,.1)])
p=np.array([true(o["a"],o["b"],.0,.4) for o in ok]); k=err(p)[1]
for o,q in zip(ok,p):
    e0=o["got"]/sc-o["ask"]; e1=(o["got"]-k*q)/sc
    if abs(e0)>9: print(f"{o['a']:6.2f} asked {o['ask']:+5.0f} got {o['got']/sc:+5.0f} | with the true state the finger should give {k*q/sc:+5.0f} -> {'app believed wrong' if abs(e1)<.5*abs(e0) else 'NOT explained'} | yellow {100*o['icon']:.0f}% {o['keys']}")
