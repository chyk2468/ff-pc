"""Replays one log's mouse and key events through the app's mapper and prints the look finger, to see what the app itself sends.
python replay34.py <app folder> <session folder>"""
import sys,json,csv,re; sys.dont_write_bytecode=True; from pathlib import Path
A,S=Path(sys.argv[1]),Path(sys.argv[2]); sys.path.insert(0,str(A)); from touch import Mapper
L=json.loads((A/"layouts/free-fire.json").read_text(encoding="utf-8")); L["speed_x"]=float(re.search(r"speed_x ([\d.]+)",(S/"log.txt").read_text(encoding="utf-8"))[1])
mv=[]
for r in csv.reader(open(S/"movement.csv",encoding="utf-8")):
    if r and r[0]!="seconds" and r[1]=="mouse": mv.append((float(r[0]),"m",float(r[2]),float(r[3])))
for l in (S/"log.txt").read_text(encoding="utf-8").splitlines():
    m=re.match(r"\s*([\d.]+)  (press|release) +(\S+)",l)
    if m and m.group(3) in ("W","A","S","D","Shift","Space","Left"): mv.append((float(m.group(1)),m.group(2)[:1],m.group(3),0))
mv.sort(key=lambda z:z[0])
ev=[]; t=0.
m=Mapper(lambda a,p,x,y: p==2 and ev.append((round(t,3),a,round(x,3),round(y,3))),L)
for u,k,a,b in mv:
    while t<u-.004:
        t+=.004; m.auto_run=False; m.tick(t)
    if k=="p": m.key_down(a,u)
    elif k=="r": m.key_up(a)
    elif k=="m": m.mouse_move(a/1920,b/1920)
    if 49.8<=t<=51.4 and k=="m" and a: print(f"{t:7.3f} mouse {a:+6.0f}  pending {m.pending[0]*1920/0.12:+7.0f}px  aim {(m.aim or {}).get('x')}")
print("look finger events 49.8-51.4:")
for e in ev:
    if 49.8<=e[0]<=51.4: print(e)
