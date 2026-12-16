# the newest real sessions (mouse and keys) through the real Mapper
import sys,re; sys.path.insert(0,sys.argv[1]); from touch import *; from pathlib import Path
import json
L0=json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8")); [b.update(aim=True) for b in L0["buttons"] if b["name"]=="Fire"]
for label,k in (("your speeds now",1),("double General in the game",.5)):
    R={"fire":[0,0,0],"other":[0,0,0]}; two=0
    for d in sorted(Path("Test logs").iterdir()):
        if d.name<"2026-12-16 02-07-31": continue
        E=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in (d/"log.txt").read_text(encoding="utf-8").splitlines() if re.match(r"\s*[\d.]+  \w",l)]
        T=0.0; ev=[]; m=Mapper(lambda *a: ev.append(a),{**L0,"speed_x":.5*k,"speed_y":.42*k}); q=[]
        for t,kind,x in E:
            if kind=="mouse" and "finger" in x: dx,dy=map(int,re.findall(r"[+-]\d+",x)[:2]); q+=[(t-.1+i*.004,"m",dx/25/1920,dy/25/1920,abs(dx)+abs(dy)>=60) for i in range(25)]
            elif kind in("press","release"): q.append((t,kind,x.split(" ->")[0],0,0))
        q.sort(key=lambda z:z[0]); down=set()
        for t,kind,a,b,fast in q:
            if kind=="press": m.key_down(a,t)
            elif kind=="release": m.key_up(a)
            else:
                m.mouse_move(a,b); c=len(ev); m.tick(t)
                if fast: r=R["fire" if "Left click" in m.held else "other"]; r[0]+=1; r[1]+=not any(z[0]==MOVE and z[1] in(2,4) for z in ev[c:]); r[2]+=any(z[0]==UP and z[1] in(2,4) for z in ev[c:])
        for z in ev:
            if z[1] in(2,4): down.add(z[1]) if z[0]!=UP else down.discard(z[1]); two+=len(down)>1
    print(label,{s:f"aim finger busy restarting {100*b/n:.1f}% of {n*.004:.0f}s, {c/(n*.004):.1f} restarts/s" for s,(n,b,c) in R.items()},"two aiming fingers:",two)
