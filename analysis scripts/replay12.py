"""Real mouse and keys through a version of the app, into the game's measured turn curve. How constant is the speed?"""
import sys,re,json; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import *
import numpy as np, collections
if len(sys.argv)>2: Mapper.STEADY=float(sys.argv[2])
L0=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf-8")); TOT=[0,0]
for d in ("2026-12-16 13-20-48","2026-12-16 13-10-55","2026-12-16 05-28-49"):
    d=Path("Test logs")/d; log=(d/"log.txt").read_text(encoding="utf-8")
    q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]
    q+=[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]; q.sort(key=lambda z:z[0])
    clock=[0.]; ev=[]; why=collections.Counter(); m=Mapper(lambda a,p,x,y: ev.append((clock[0],a,p,x*2408,y*1080)),{**L0},note=lambda k,t:why.update([t.split(": ")[-1]]) if " up at" in t else None); t=0; M=[];mv=[]
    for u,k,a,b in q:
        while t<u-.004: t+=.004; clock[0]=t; m.tick(t); mv.append((t,m.stick is not None))
        clock[0]=u
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); M.append((u,a*L0["speed_x"]/1920*2408,m.aim is None or not m.aim["key"]))
    mt=np.array([z[0] for z in mv]); ms=[z[1] for z in mv]; x0={};pos={};T=[];left=0
    for u,a,p,x,y in ev:
        if p not in(2,4): continue
        left+=x<.52*2408-1
        if a==DOWN: x0[p]=x;pos[p]=x
        elif a==MOVE and p==2:
            i=np.searchsorted(mt,u); c=(223,.685) if ms[min(i,len(ms)-1)] else (137,.27)
            th=lambda z:math.copysign(c[0]*max(0,abs(z-x0[p]))+c[1]*(z-x0[p])**2/2,z-x0[p])
            dead=lambda z: math.copysign(max(50,abs(z-x0[p])),z-x0[p] or 1)+x0[p]
            o,n=pos[p],x
            T.append((u,0 if abs(o-x0[p])<1e-6 and abs(n-x0[p])<52 else (th(n)-th(o))/2408)); pos[p]=x
    T=np.array(T); M=np.array(M); g=[];w=[]
    for a in np.arange(0,M[-1,0],.15):
        z=M[(M[:,0]>=a)&(M[:,0]<a+.15)]; s=z[:,1].sum()
        if len(z) and z[:,2].all() and abs(s)>25: g.append(T[(T[:,0]>=a+.004)&(T[:,0]<a+.16),1].sum()/s*2408); w.append(abs(s))
    g=np.array(g);w=np.array(w); TOT[0]+=(np.abs(g)*w).sum(); TOT[1]+=w.sum()
    print(f"{d.name[11:]}: degrees per screen width {np.average(g,weights=w):.0f}; spread 10-90% {np.percentile(g,10):.0f}..{np.percentile(g,90):.0f}, middle half {np.percentile(g,25):.0f}..{np.percentile(g,75):.0f}; restarts {why['no more room, starting again']}, in left half {left}")
print("average",round(TOT[0]/TOT[1]))
