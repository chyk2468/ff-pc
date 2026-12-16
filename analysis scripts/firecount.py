"""Restarts while firing, replaying real bursts: python firecount.py <app folder> [speed factor]"""
import sys,re,json; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import *
k=float(sys.argv[2]) if len(sys.argv)>2 else 1
L0=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf8")); tot=[0,0,0]
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 04-21" or not (d/"movement.csv").exists(): continue
    log=(d/"log.txt").read_text(encoding="utf8"); sp=re.search(r"speed_x ([\d.]+), speed_y ([\d.]+)",log)
    if not sp: continue
    q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]+[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]; q.sort(key=lambda z:z[0])
    n=[0]; b=set(); cur=[0]; m=Mapper(lambda *a:None,{**L0,"speed_x":.16*k,"speed_y":.29*k},note=lambda a,t:(n.__setitem__(0,n[0]+1),b.add(cur[0])) if "fire finger up" in t and "no more" in t else None); t=0; c=0
    for u,w,a,y in q:
        while t<u-.004: t+=.004; m.tick(t)
        if w=="press": cur[0]+=a=="Left click"; c+=a=="Left click"; m.key_down(a,u)
        elif w=="release": m.key_up(a)
        else: m.mouse_move(a/1920,y/1920)
    tot=[tot[0]+c,tot[1]+n[0],tot[2]+len(b)]
print(f"{tot[0]} bursts, {tot[1]} restarts, {tot[2]} bursts with a restart")
