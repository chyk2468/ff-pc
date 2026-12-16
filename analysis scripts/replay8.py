import sys,re,json,collections; sys.path.insert(0,sys.argv[1]); from touch import *; import touch
from pathlib import Path
if len(sys.argv)>3: exec(sys.argv[3],{"M":touch.Mapper})
L0=json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8"))
for d in ("2026-12-16 04-21-48","2026-12-16 03-05-15"):
    d=Path("Test logs")/d; log=(d/"log.txt").read_text(encoding="utf-8"); sp,sy=(float(re.search(k+r" ([\d.]+)",log)[1]) for k in("speed_x","speed_y"))
    q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]+[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]; q.sort(key=lambda z:z[0])
    now=[0.]; ev=[]; why=collections.Counter(); m=Mapper(lambda a,p,x,y: ev.append((now[0],a,p,x,y)),{**L0,"speed_x":sp,"speed_y":sy},note=lambda k,t: why.update([t.split(": ")[-1]]) if k=="camera" and " up" in t else None); t=0; W=0
    for u,k,a,b in q:
        while t<u-.004: t+=.004; now[0]=t; m.tick(t)
        now[0]=u
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920); W+=math.hypot(a*sp,b*sy)/1920
    tot=first=0; pos={}; f0={}; left=0; D=58/2408; arr=0; path={}; wait=0; up=None
    for u,a,p,x,y in ev:
        if p not in(2,4): continue
        if a==DOWN: path[p]=0; f0[p]=None; left+= x<.52
        elif a==MOVE:
            s=math.hypot(x-pos[p][0],(y-pos[p][1])/2.23); f0[p]=f0[p] or u; o=path[p]; path[p]+=s
            if p==2: e=max(0,path[p]-D)-max(0,o-D); arr+=e*(.67 if u-f0[p]<.014 else 1)
            else: arr+=s*.4
            left+= x<.52-1e-9
        pos[p]=(x,y)
    print(f"{d.name[11:]}: turn received {100*arr/W:.0f}%, look fingers {sum(why.values())}, no more room {why['no more room, starting again']}, mouse stopped {why['mouse stopped']}, touches in left half {left}")
