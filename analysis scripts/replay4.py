# newest sessions through a Mapper; what the game sees: no steps in the first 18 ms or last 14 ms of a touch, and the first 50 px of each look finger are swallowed
import sys,re,json; sys.path.insert(0,sys.argv[1]); from touch import *; from pathlib import Path
L0=json.load(open(sys.argv[2],encoding="utf-8")); W=seen=n=0
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 03-05-10": continue
    log=(d/"log.txt").read_text(encoding="utf-8"); sp=float(re.search(r"speed_x ([\d.]+)",log)[1]); sy=float(re.search(r"speed_y ([\d.]+)",log)[1]); q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]
    q+=[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]; q.sort(key=lambda z:z[0]); now=[0.]; ev=[]; m=Mapper(lambda a,p,x,y: ev.append((now[0],a,p,x,y)),{**L0,"speed_x":sp,"speed_y":sy}); t=0
    for u,k,a,b in q:
        while t<u-.004: t+=.004; now[0]=t; m.tick(t)
        now[0]=u
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); W+=math.hypot(a*sp,b*sy)/1920
    steps=[]; pos={}; first={}
    for u,a,p,x,y in ev:
        if p not in(2,4): continue
        if a==DOWN: first[p]=u; steps=[]
        elif a==MOVE: steps.append((u,math.hypot(x-pos[p][0],(y-pos[p][1])/2.18),u-first[p]))
        else: seen+=max(0,sum(s for v,s,age in steps if age>=.018 and u-v>=.014)-(50/2772 if p==2 else 0)); n+=1
        pos[p]=(x,y)
print(sys.argv[3],f"{100*seen/W:.0f}% of your movement arrives, finger lifts {n}")
