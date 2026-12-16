"""Real mouse and keys + the true auto-run state of each video, through a version of the app into the measured game."""
import sys,re,json,pickle; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import *
import numpy as np
S=sys.argv[2]; ON=pickle.load(open(S+"/on.pkl","rb")); fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/new/fin.pkl","rb"))[1]}
L0=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf-8")); allg=[]
for n,d in fr.items():
    ft=d["ft"]-np.median(d["lag"]); on=ON[n][:len(ft)]; state=lambda t: bool(on[min(len(on)-1,np.searchsorted(ft,t))])
    q=[(r[0],"m",r[2],r[3]) for r in d["R"] if r[1]=="mouse"]+[(a,w,x,0) for a,w,x in d["keys"]]; q.sort(key=lambda z:z[0])
    clock=[0.]; pos={}; x0={}; T=[]; M=[]; jump=-9; m=None
    def send(a,p,x,y):
        if p!=2: return
        if a==DOWN: x0[p]=x; pos[p]=x
        elif a==MOVE:
            u=clock[0]; s=.42 if state(u) and not m.stick and not .1<u-jump<.9 else 1
            th=lambda z: math.copysign(223*abs(z-x0[p])+825*(z-x0[p])**2,z-x0[p])
            if not(pos[p]==x0[p] and abs(x-x0[p])<.0215): T.append((u,s*(th(x)-th(pos[p]))))
            pos[p]=x
    m=Mapper(send,{**L0}); t=0
    def step(t):
        clock[0]=t
        if hasattr(m,"auto_run"): m.auto_run=state(t-.06)
        m.tick(t)
    for u,k,a,b in q:
        while t<u-.004: t+=.004; step(t)
        clock[0]=u
        if k=="press": jump=u if a=="Space" else jump; m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); M.append((u,a*L0["speed_x"]/1920,not(m.aim and m.aim["key"])))
    T=np.array(T);M=np.array(M);g=[]
    for a in np.arange(0,M[-1,0],.2):
        z=M[(M[:,0]>=a)&(M[:,0]<a+.2)]; s=z[:,1].sum()
        if len(z) and z[:,2].all() and abs(s)>.02: g.append(T[(T[:,0]>=a+.004)&(T[:,0]<a+.21),1].sum()/s)
    allg+=g; print(n[11:],"10/25/50/75/90%:",np.percentile(g,[10,25,50,75,90]).round())
print("ALL","10/25/50/75/90%:",np.percentile(allg,[10,25,50,75,90]).round())
