"""Do two versions of the app send exactly the same touches for every recorded game? python same_moves.py <folder A> <folder B>"""
import sys,re,json,subprocess,hashlib
from pathlib import Path
if len(sys.argv)==3 and sys.argv[1]!="one":
    import pickle; A,B=(pickle.loads(subprocess.run([sys.executable,__file__,"one",x],stdout=subprocess.PIPE,check=True).stdout) for x in sys.argv[1:]); bad=0
    for n in A:
        a,b=A[n],B[n]; same=len(a)==len(b) and all(x[:3]==y[:3] for x,y in zip(a,b)); far=max([max(abs(x[3]-y[3])*2408,abs(x[4]-y[4])*1080) for x,y in zip(a,b)] or [0]); bad|=not same or far>.01
        print(n,len(a),"touches","same order and times" if same else "DIFFERENT",f"biggest difference {far:.6f} px")
    print("DIFFERENT" if bad else "SAME"); sys.exit(bad)
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[2]); from touch import Mapper
L0=json.load(open(sys.argv[2]+"/layouts/free-fire.json",encoding="utf8")); OUT={}
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 04-2" or not (d/"movement.csv").exists(): continue
    log=(d/"log.txt").read_text(encoding="utf8")
    q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]+[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]; q.sort(key=lambda z:z[0])
    ev=[]; m=Mapper(lambda *a: ev.append((round(t,3),)+a),dict(L0)); t=0.
    for u,k,a,b in q:
        while t<u-.004: t+=.004; m.auto_run=int(t)%7<3; m.tick(t)
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920)
    m.release_all(); OUT[d.name]=ev
import pickle; sys.stdout.buffer.write(pickle.dumps(OUT))
