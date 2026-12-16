# your 35+ real combos through the old and the new Mapper: for how long after the jump is the camera unable to follow?
import sys,re,json; sys.path.insert(0,sys.argv[1]); from touch import *; from pathlib import Path
L0=json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8")); new=hasattr(Mapper,"TAP"); dead=tot=n=0
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 02-20": continue
    E=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in (d/"log.txt").read_text(encoding="utf-8").splitlines() if re.match(r"\s*[\d.]+  \w",l)]; q=[]; J=[]
    for i,(t,k,x) in enumerate(E):
        if k=="mouse" and "finger" in x: dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2]); q+=[(t-.1+i*.004,"m",dx/25/1920,dy/25/1920) for i in range(25)]
        elif k in("press","release"):
            q.append((t,k,x.split(" ->")[0],0))
            if k=="press" and x.startswith("1 ") and any(kk=="press" and xx.startswith("Space") and t-tt<1 for tt,kk,xx in E[max(0,i-60):i]): J.append(t)
    q.sort(key=lambda z:z[0]); ev=[]; now=[0]; m=Mapper(lambda a,p,x,y: ev.append((now[0],a,p,x)),L0)
    last=0
    for t,k,a,b in q:
        while last<t-.004: last+=.004; now[0]=last; m.tick(last)
        now[0]=t
        if k=="press": m.key_down(a,t)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a,b)
    # the rule measured in the game: right-half button down = dead; after a gun button the look finger is dead until it touches again
    i=0; down={}; gun=False
    for s in range(int(last/.004)):
        u=s*.004
        while i<len(ev) and ev[i][0]<=u:
            _,a,p,x=ev[i]; i+=1
            if a==DOWN:
                down[p]=x; gun=gun and p not in(2,4)
                if p>10 and x>.5 and any(abs(x-g["x"])<1e-6 for g in L0["buttons"] if g["key"] in "123"): gun=True
            elif a==UP: down.pop(p,None)
        if any(0<=u-j<.8 for j in J): tot+=1; dead+=gun or any(p>10 and x>=.5 for p,x in down.items()) or not(2 in down or 4 in down)
    n+=len(J)
print("new" if new else "old",f"{n} combos: camera unable to follow {100*dead/tot:.0f}% of the 0.8 s after pulling the gun")
