# compare look-finger designs on the real mouse movement in the test logs (100 ms lines, spread evenly)
import re,math
from pathlib import Path
DT=.004
def moves():
    for d in sorted(Path("Test logs").iterdir()):
        L=[(float(l[:9]),l[11:20].strip(),l[20:]) for l in (d/"log.txt").read_text(encoding="utf-8").splitlines() if re.match(r"\s*[\d.]+  mouse",l)]
        for t,_,x in L: dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2]); yield d.name,t,dx,dy
M=list(moves())
def sim(speed,area,start,settle,gap,travel=1.0):
    l,r,t,b=area; dead=moving=0; restarts=0; f=None; ready=0; name=None
    for n,(s,tt,dx,dy) in enumerate(M):
        if s!=name: f=None; name=s
        for i in range(25):
            mx,my=dx/25*speed[0]/1920*travel,dy/25*speed[1]/1920*2.18*travel
            fast=abs(dx)+abs(dy)>=60; moving+=fast
            if not f:
                ready-=DT; dead+=fast
                if ready<=0: f=[*start(dx,dy,l,r),settle]
                continue
            if f[2]>0: f[2]-=DT; dead+=fast; continue
            x,y=f[0]+mx,f[1]+my
            if not(l<=x<=r and t<=y<=b): restarts+=1; f=None; ready=gap; dead+=fast; continue
            f[0],f[1]=x,y
    return 100*dead/moving,restarts
now=lambda dx,dy,l,r:(.54 if dx>0 else .845,.5); one=lambda dx,dy,l,r:(.745,.5)
R=(.52,.97,.05,.95)
for lab,a in {"now":((.5,.42),R,now,.025,.016),
 "one centre start":((.5,.42),R,one,.025,.016),
 "centre, quick restart":((.5,.42),R,one,.008,.008),
 "centre, travel x0.5 (game sens x2)":((.5,.42),R,one,.025,.016,.5),
 "centre, quick + travel x0.5":((.5,.42),R,one,.008,.008,.5),
 "now + travel x0.5":((.5,.42),R,now,.025,.016,.5),
 "centre, quick + travel x0.33":((.5,.42),R,one,.008,.008,.33)}.items(): d,n=sim(*a); print(f"{lab:38} not working {d:4.1f}%  restarts {n}")
