# exact mouse steps and keys of the newest sessions through a Mapper; a step counts only if the game sees it (not in the first 18 ms, not in the last 14 ms)
import sys,re; sys.path.insert(0,sys.argv[1]); from touch import *; from pathlib import Path
import json
L0=json.load(open(sys.argv[2],encoding="utf-8")); W=S=seen=n=late=0; err=[]
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 02-40" or not (d/"movement.csv").exists(): continue
    log=(d/"log.txt").read_text(encoding="utf-8"); sp=float(re.search(r"speed_x ([\d.]+)",log)[1]); sy=float(re.search(r"speed_y ([\d.]+)",log)[1]); q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]
    q+=[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]
    q.sort(key=lambda z:z[0]); now=[0.]; ev=[]; m=Mapper(lambda a,p,x,y: ev.append((now[0],a,p,x)),{**L0,"speed_x":sp/2,"speed_y":sy/2}); t=0; want=0
    for u,k,a,b in q:
        while t<u-.004: t+=.004; now[0]=t; m.tick(t)
        now[0]=u
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); W+=abs(a)/1920*sp/2
    up={}; first={}; pos={}; got=0; steps=[]
    for u,a,p,x in ev:
        if p not in(2,4): continue
        if a==DOWN: first[p]=u; steps=[]
        elif a==MOVE: steps.append((u,x-pos[p],u-first[p]))
        else: seen+=sum(abs(s) for v,s,age in steps if age>=.018 and u-v>=.014); n+=1
        pos[p]=x
print(sys.argv[1].split("/")[-2] if "v5" in sys.argv[1] else "running now",f"(game sensitivity doubled) share of your mouse movement the game can see: {100*seen/W:.0f}%   finger lifts {n}")
