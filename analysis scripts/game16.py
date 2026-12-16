"""Aim panning in a simulated game at 60 pictures per second, fed with real mouse movement.
python game16.py <app folder> <scratch> "<python that changes M, the Mapper>" """
import sys,re,json,pickle,math,numpy as np; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import Mapper
S=sys.argv[2]; M=Mapper; exec(sys.argv[3] if len(sys.argv)>3 else ""); ON=pickle.load(open(S+"/on.pkl","rb"))
fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/n16/fin.pkl","rb"))[1]}
L0=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf-8")); L0["speed_x"]=.18; ALL={}
for n,d in fr.items():
    ft=d["ft"]-np.median(d["lag"]); on=ON[n][:len(ft)]; state=lambda t: bool(on[min(len(on)-1,np.searchsorted(ft,t))])
    q=[(r[0],"m",r[2],r[3]) for r in d["R"] if r[1]=="mouse"]+[(a,w,x,0) for a,w,x in d["keys"]]; q.sort(key=lambda z:z[0])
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
            s=.44 if state(u) and not m.stick and not .1<u-jump<.9 else 1
            if not game["live"]:
                if math.hypot(c[0]-game["x0"],(c[1]-game["y0"])/2.23)<.0235: return
                game["live"]=True; game["x"]=game["x0"]+math.copysign(min(abs(c[0]-game["x0"]),.0235),c[0]-game["x0"])
            f=lambda z: math.copysign(172*abs(z-game["x0"])+1025*(z-game["x0"])**2,z-game["x0"]); cam+=s*(f(c[0])-f(game["x"])); game["x"]=c[0]
    def step(t):
        global nf
        m.auto_run=state(t-.06); m.tick(t)
        if t>=nf: nf+=1/60; frame(t); T.append((t,cam,want,bool(m.aim and m.aim["key"]) or bool(m.taps)))
    for u,k,a,b in q:
        while t<u-.004: t+=.004; step(t)
        if k=="press": jump=u if a=="Space" else jump; m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); want+=a/1920*.18
    T=np.array(T,float); dw=np.diff(T[:,2]); dc=np.diff(T[:,1]); free=(T[1:,3]==0); ALL[n]=(dw,dc,free,ups[0])
def show(names,label):
    dw=np.concatenate([ALL[n][0] for n in names]); dc=np.concatenate([ALL[n][1] for n in names]); f=np.concatenate([ALL[n][2] for n in names]).astype(bool); ups=sum(ALL[n][3] for n in names)
    K=dc[f].sum() and (np.abs(dc[f]).sum()/np.abs(dw[f]).sum()); k=6; c=lambda v:np.convolve(v,np.ones(k),"valid"); g=np.convolve(f,np.ones(k),"valid")==k; W,C=c(dw)[g],c(dc)[g]; z=abs(W)>.03; r=C[z]/W[z]/K
    pan=f&(abs(dw)>.004); still=(abs(dc[pan])<.15*K*abs(dw[pan])).mean()
    print(f"{label:22} speed {K:4.0f}, finger lifts {ups:4}, per 1000 deg {ups/np.abs(dc[f]).sum()*1000:4.1f}, camera standing still while the mouse moves {100*still:4.1f}%, speed in 0.1 s pieces 10-90%: {np.percentile(r,10):.2f}..{np.percentile(r,90):.2f}, middle half {np.percentile(r,25):.2f}..{np.percentile(r,75):.2f}")
N=list(ALL); show(["2026-12-16 13-53-48"],"newest (13:53)"); show(["2026-12-16 13-32-56"],"13:32"); show(N,"all eight")
