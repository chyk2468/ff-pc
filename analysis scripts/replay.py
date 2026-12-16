# the real mouse movement from the test logs, through the real Mapper: how long is no camera finger working?
import sys,re; sys.path.insert(0,sys.argv[1]); from touch import *; from pathlib import Path
logs=[[(float(l[:9]),*map(int,re.findall(r"right ([+-]\d+), down ([+-]\d+)",l)[0])) for l in (d/"log.txt").read_text(encoding="utf-8").splitlines() if "; " in l and "down" in l and "  mouse" in l] for d in sorted(Path("Test logs").iterdir())]
for label,k in (("same game sensitivity",1),("double sensitivity in the game",.5)):
    dead=n=rest=0
    for L in logs:
        T=[0.0]; ev=[]; lay=dict(aspect=2.18,speed_x=.5*k,speed_y=.42*k,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.745,y=.5),buttons=[])
        m=Mapper(lambda *a: ev.append(a),lay)
        for t,dx,dy in L:
            fast=abs(dx)+abs(dy)>=60
            for i in range(25):
                T[0]+=.004; m.mouse_move(dx/25/1920,dy/25/1920); c=len(ev); m.tick(T[0])
                if fast: n+=1; dead+=not any(e[0]==MOVE for e in ev[c:])
        rest+=sum(e[0]==DOWN for e in ev)
    print(f"{label:32} not working {100*dead/n:.1f}%  finger starts {rest}")
