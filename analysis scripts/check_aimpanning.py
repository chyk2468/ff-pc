"""Guards aim panning. Run after every change to the app:  python "analysis scripts/check_aimpanning.py" [app folder]
With  --save  it stores the present behaviour as the new reference: only when the user asked for a change to aim panning."""
import sys,json,math,pickle,re
from pathlib import Path
HERE=Path(__file__).resolve().parent; REF=HERE/"aimpanning reference.pkl"; args=[a for a in sys.argv[1:] if a!="--save"]; APP=Path(args[0]) if args else HERE.parent/"keymapper"
sys.dont_write_bytecode=True; sys.path.insert(0,str(APP)); from touch import Mapper
def play(moves,layout):
    """Mouse, sprint, jump and W A S D only: Fire and the weapon keys must not matter here."""
    ev=[]; m=Mapper(lambda a,p,x,y: p==2 and ev.append((round(t,3),a,x,y)),json.loads(json.dumps(layout))); t=0.
    for u,k,a,b in moves:
        while t<u-.004: t+=.004; m.auto_run=int(t)%7<3; m.tick(t)
        if k=="press": m.key_down(a,u)
        elif k=="release": m.key_up(a)
        else: m.mouse_move(a/1920,b/1920)
    m.release_all(); return ev
if "--save" in sys.argv:
    games=dict(pickle.loads(REF.read_bytes())[1]) if REF.exists() else {}  # the mouse movement stays the same, also when the test logs are gone
    for n in () if games else ("2026-12-16 13-53-48","2026-12-16 13-32-56","2026-12-16 13-20-48","2026-12-16 13-10-55"):
        d=HERE.parent/"Test logs"/n; q=[(float(a[0]),"m",float(a[2]),float(a[3])) for a in (l.split(",") for l in (d/"movement.csv").read_text().splitlines()[1:]) if a[1]=="mouse"]
        q+=[(float(l[:9]),l[11:20].strip(),l[20:].strip().split(" ->")[0],0) for l in (d/"log.txt").read_text(encoding="utf8").splitlines() if re.match(r"\s*[\d.]+  (press|release) +(W|A|S|D|Shift|Space)\b",l)]; games[n]=sorted(q,key=lambda z:z[0])
    layout=json.loads((APP/"layouts/free-fire.json").read_text(encoding="utf8")); REF.write_bytes(pickle.dumps((layout,games,{n:play(q,layout) for n,q in games.items()}))); print("reference saved")
layout,games,want=pickle.loads(REF.read_bytes()); bad=False
for n,q in games.items():
    got=play(q,layout); same=len(got)==len(want[n]) and all(a[:2]==b[:2] and math.dist(a[2:],b[2:])<1e-6 for a,b in zip(got,want[n])); bad|=not same
    print("aim panning",n[11:],len(got),"steps:","unchanged" if same else "CHANGED")
now=json.loads((APP/"layouts/free-fire.json").read_text(encoding="utf8")); m=Mapper(lambda *a:None,now)
for way,dx in (("right",.02),("left",-.02)):
    s=m._far_start(dx); ok=bool(s); bad|=not ok; print(f"your buttons, turning {way}:",f"look finger lands at {s['x']:.3f}, {s['y']:.2f}, nearest button {m._clear(s['x'],s['y']):.3f} away" if ok else "NO PLACE on the far side")
print("AIM PANNING CHANGED" if bad else "aim panning ok"); sys.exit(bad)
