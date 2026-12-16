"""Real camera against the mouse while only the look finger is used: by state, by distance, around landings."""
import pickle,sys,re,json,numpy as np,cv2
S=sys.argv[1]; n=sys.argv[2]; sys.path.insert(0,"keymapper"); import runicon
d=pickle.load(open(S+"/fin.pkl","rb"))[1][n]; ft,fv,R=d["ft"],d["fv"],d["R"]; lag=d["lag"]; L=np.median(lag); sx=float(re.search(r"speed_x ([\d.]+)",d["log"])[1])
b=[x for x in json.load(open("keymapper/layouts/free-fire.json",encoding="utf8"))["buttons"] if x["name"]=="Run"][0]
try: on=pickle.load(open(S+"/on_"+n+".pkl","rb"))
except OSError:
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); on=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        f=cv2.cvtColor(f,cv2.COLOR_BGR2BGRA); on.append(runicon.is_on((0,0,1280,574),b,lambda x,y,w,h:f[y:y+h,x:x+w].tobytes()))
    on=np.array(on); pickle.dump(on,open(S+"/on_"+n+".pkl","wb"))
cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); st=lambda t:on[min(len(on)-1,np.searchsorted(ft,t+L))]
mt=np.array([r[0] for r in R if r[1]=="mouse"]); mx=np.cumsum([r[2]*sx/1920 for r in R if r[1]=="mouse"]); mc=lambda t:np.interp(t,mt,mx)
ev=[(r[0],r[1],r[2],r[3]) for r in R if r[1] in("down","up") and r[2] in(2,4)]; 
def finger(t):  # (id, landed, x0) of the finger down at t
    c=None
    for e in ev:
        if e[0]>t: break
        c=e if e[1]=="down" else None
    return c
sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,"")]
for t,w,x in d["keys"]:
    if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,"".join(sorted(h))))
ct=[c[0] for c in ch]; wasd=lambda t: ch[np.searchsorted(ct,t)-1][1]
print("video lag over time",np.round(lag[::300],3),"speed_x",sx,"degrees turned",round(np.nansum(abs(fv))))
P=[]
for win in(.1,):
    for t in np.arange(.2,ft[-1]-.3,win):
        m=mc(t+win)-mc(t)
        if abs(m)<.006: continue
        f=finger(t+win/2); lands=[e for e in ev if t-.06<e[0]<t+win]
        air=any(.1<t+win/2-s<.9 for s in sp); a=st(t+win/2); k=wasd(t+win/2)
        P.append((t,m,cu(t+win)-cu(t),2 if f and f[2]==2 else 4 if f else 0,t+win/2-f[0] if f else 0,bool(lands),"fire" if f and f[2]==4 else "air" if air else "auto" if a and not k else "keys" if k else "stand",abs(m)/win))
def show(name,q):
    if len(q)<6: return
    m=np.array([p[1] for p in q]); y=np.array([p[2] for p in q]); r=y/m; print(f"  {name:34} n={len(q):4} fit {(m*y).sum()/(m*m).sum():5.0f}  median {np.median(r):5.0f}  middle half {np.percentile(r,25):5.0f}..{np.percentile(r,75):5.0f}  10-90% {np.percentile(r,10):5.0f}..{np.percentile(r,90):5.0f}")
look=[p for p in P if p[6]!="fire"]; show("everything but firing",look); show("firing",[p for p in P if p[6]=="fire"])
for s in("stand","auto","keys","air"): show(s,[p for p in look if p[6]==s]); show(s+", settled finger (>0.2 s)",[p for p in look if p[6]==s and not p[5] and p[4]>.2])
for lo,hi in((0,.1),(.1,.2),(.2,.4),(.4,.8),(.8,1.5),(1.5,9)): show(f"mouse {lo}-{hi} widths/s, settled",[p for p in look if not p[5] and p[4]>.2 and lo<=p[7]<hi])
show("a landing in or just before it",[p for p in look if p[5]])
for lo,hi in((0,.1),(.1,.2),(.2,.4),(.4,1),(1,99)): show(f"finger age {lo}-{hi} s",[p for p in look if not p[5] and lo<=p[4]<hi])
pickle.dump(P,open(S+"/P17.pkl","wb"))
