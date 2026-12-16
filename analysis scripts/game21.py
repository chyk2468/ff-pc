"""Pure aim panning (no shots, no weapon keys) in a simulated game at 60 pictures per second, fed with real mouse movement.
python game16.py <app folder> <scratch> "<python that changes M, the Mapper>" """
import sys,re,json,pickle,math,numpy as np; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import Mapper
S=sys.argv[2]; M=Mapper; SEE=.07; EARLY=.03; DEAD=.0235; SLOW=.44; exec(sys.argv[3] if len(sys.argv)>3 else ""); ON=pickle.load(open(S+"/on.pkl","rb"))
fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/n16/fin.pkl","rb"))[1],**pickle.load(open(S+"/n17/fin.pkl","rb"))[1],**pickle.load(open(S+"/n18/fin.pkl","rb"))[1],**pickle.load(open(S+"/n24/fin.pkl","rb"))[1]}; ON["2026-12-16 14-37-47"]=pickle.load(open(S+"/n18/on_2026-12-16 14-37-47.pkl","rb")); ON["2026-12-16 16-44-00"]=pickle.load(open(S+"/n24/on_2026-12-16 16-44-00.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb"))
L0=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf-8")); SX=.12; L0["speed_x"]=SX; ALL={}
for n,d in fr.items():
    ft=d["ft"]-np.median(d["lag"]); on=ON[n][:len(ft)]; state=lambda t: bool(on[min(len(on)-1,np.searchsorted(ft,t))])
    q=[(r[0],"m",r[2],r[3]) for r in d["R"] if r[1]=="mouse"]+[(a,w,x,0) for a,w,x in d["keys"] if x in ("W","A","S","D","Shift","Space")]; q.sort(key=lambda z:z[0])
    cur=[None]; ups=[0]; T=[]; cam=0.; want=0.; jump=-9; game=dict(x0=None,x=None,live=False)
    def send(a,p,x,y):
        if p!=2: return
        if a==1: cur[0]=None; ups[0]+=1
        else: cur[0]=(x,y)
    m=M(send,dict(L0)); t=0; nf=0; fire=False
    def frame(u):
        global cam
        c=cur[0]
        if c is None: game["x0"]=None
        elif game["x0"] is None or game["id"]!=ups[0]: game.update(x0=c[0],y0=c[1],x=c[0],live=False,id=ups[0])
        else:
            s=SLOW if state(u+EARLY) and not m.stick and not .1<u-jump<.9 else 1
            if not game["live"]:
                if math.hypot(c[0]-game["x0"],(c[1]-game["y0"])/2.23)<DEAD: return
                game["live"]=True; game["x"]=game["x0"]+math.copysign(min(abs(c[0]-game["x0"]),DEAD),c[0]-game["x0"])
                first=max(0,abs(c[0]-game["x"])-.06); game["lost"]=game.get("lost",0)+first*.5
            f=lambda z: math.copysign(172*abs(z-game["x0"])+1025*(z-game["x0"])**2,z-game["x0"]); k=1-game.pop("lost",0)/max(1e-9,abs(c[0]-game["x"])) if "lost" in game else 1; cam+=k*s*(f(c[0])-f(game["x"])); game["x"]=c[0]
    def step(t):
        global nf
        m.auto_run=state(t-SEE); m.tick(t)
        if t>=nf: nf+=1/60; frame(t); T.append((t,cam,want,bool(m.aim and m.aim["key"]) or bool(m.taps)))
    for u,k,a,b in q:
        while t<u-.004: t+=.004; step(t)
        if k=="press": jump=u if a=="Space" else jump; m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); want+=a/1920*SX
    T=np.array(T,float); dw=np.diff(T[:,2]); dc=np.diff(T[:,1]); free=(T[1:,3]==0); ALL[n]=(dw,dc,free,ups[0])
def show(names,label):
    """lag: how long the camera stays behind the mouse; start: from the first mouse movement after a pause until the camera has made 0.5 degree less than asked"""
    lag=[];lat=[];lost=0;ask=0;ups=0;deg=0
    for n in names:
        dw,dc,f,u=ALL[n]; f=f.astype(bool); ups+=u; K=M.STEADY; deg+=abs(dc[f]).sum(); i=0
        while i<len(dw):  # one gesture: movement with at most 0.1 s between its parts, and no fire or tap in it
            if abs(dw[i])<1e-6 or not f[i]: i+=1; continue
            j=i; quiet=0
            while j<len(dw) and f[j] and quiet<6: quiet=0 if abs(dw[j])>1e-6 else quiet+1; j+=1
            w=np.cumsum(dw[i:j])*K; c=np.cumsum(dc[i:j]); e=w-c
            if abs(w).max()>3 and j-i>6:
                v=np.abs(np.diff(w,prepend=0)); lag.append((np.abs(e).sum()/60,v.sum())); ask+=v.sum(); lost+=abs(e[-1]) if j<len(dw) else 0
                a=next((k for k in range(len(w)) if abs(w[k])>1),None); b=next((k for k in range(len(c)) if abs(c[k])>.5),None)
                if a is not None and b is not None: lat.append((b-a)/60*1000)
            i=j+1
    q=np.array(lag); print(f"{label:16} lifts {ups:4}, per 1000 deg {ups/deg*1000:4.1f} | camera behind the mouse: {1000*q[:,0].sum()/q[:,1].sum():5.1f} ms on average | start delay median {np.median(lat):3.0f} ms, 75% {np.percentile(lat,75):3.0f}, 90% {np.percentile(lat,90):3.0f} ({len(lat)} starts) | missing at the end {100*lost/ask:.1f}%")
N=list(ALL); show(["2026-12-16 16-44-00"],"newest (16:44)"); show(["2026-12-16 14-37-47"],"fast (14:37)"); show(["2026-12-16 13-53-48","2026-12-16 13-32-56"],"panning only"); show(N,"all eleven")
