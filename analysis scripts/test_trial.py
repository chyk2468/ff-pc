import sys,json,random; sys.path.insert(0,sys.argv[1]); from touch import *
L=json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8")); random.seed(3)
ok=lambda c,t:(print(("ok   " if c else "FAIL ")+t))
tot={}; seen=set(); bad=0; stuck=0
for k in range(300):
    ev=[];notes=[]; m=Mapper(lambda a,p,x,y:ev.append((a,p,x,y)),L,note=lambda a,b:notes.append(b)); m.trial=True; t=0
    fire=k%2; 
    if fire: m.key_down("Left click",0)
    for i in range(60):
        t+=.004
        if 10<=i<20: m.mouse_move(.01*(1 if k%4<2 else -1),0)
        m.tick(t)
    st=next(n for n in notes if "down at" in n).split("[")[1][:-1]; seen.add(st)
    xs=[e[2] for e in ev if e[1]==(4 if fire else 2)]; tot.setdefault(st,set()).add(round(abs(xs[-1]-xs[0]),4)); m.release_all(); down=set()
    for a,p,x,y in ev:
        down.add(p) if a==DOWN else down.discard(p) if a==UP else None; bad+= x<.52 or x>.985
    stuck+=len(down)
ok(seen=={"plain","extra","jump","split"},f"all four styles used {seen}"); ok(not stuck,"nothing stays pressed"); ok(not bad,"finger always inside the area")
base=.1*L["speed_x"]; print({k:sorted(v) for k,v in tot.items()},"movement asked",round(base,4))
