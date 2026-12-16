"""Replays the keys and mouse of real sessions through a version of the app: python replay11.py <app folder>"""
import sys,re,json; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import *
import numpy as np
L0=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf-8"))
for d in ("2026-12-16 13-10-55","2026-12-16 05-28-49"):
    d=Path("Test logs")/d; log=(d/"log.txt").read_text(encoding="utf-8")
    q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]
    q+=[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]; q.sort(key=lambda z:z[0])
    clock=[0.]; ev=[]; m=Mapper(lambda a,p,x,y: ev.append((clock[0],a,p,x*2408,y*1080)),{**L0}); t=0; sent=0
    for u,k,a,b in q:
        while t<u-.004: t+=.004; clock[0]=t; m.tick(t)
        clock[0]=u
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); sent+=math.hypot(a*L0["speed_x"],b*L0["speed_y"])/1920*2408
    pos={}; F={}; arr=0; path={}; left=0; lifts=[]
    for u,a,p,x,y in ev:
        if p not in (2,4): continue
        left+=x<.52*2408-1
        if a==DOWN: path[p]=0
        elif a==UP: lifts.append(u)
        elif a==MOVE:
            s=math.hypot(x-pos[p][0],y-pos[p][1]); o=path[p]; path[p]+=s; got=max(0,path[p]-58)-max(0,o-58) if p==2 else s; arr+=got; F[int(u*60)]=F.get(int(u*60),0)+got
        pos[p]=x,y
    out=[f"{d.name[11:]}: movement that turns the camera {100*arr/sent:.0f}%, restarts {len(lifts)}, in left half {left}"]
    for key in ("Shift","Space"):
        J=[z[0] for z in q if z[1]=="press" and z[2]==key]
        snap=[max(F.get(int(j*60)+i,0) for i in range(3,9)) for j in J]; cut=sum(any(j-.001<=l<j+.01 for l in lifts) for j in J)
        out.append(f"{'sprint' if key=='Shift' else 'jump'} x{len(J)}: finger lifted {cut}, biggest turn in one picture {max(snap):.0f} px, 90% under {np.percentile(snap,90):.0f}")
    print("\n   ".join(out))
