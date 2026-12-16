"""The Real Cricket profile: one key = one finger, no camera finger, its own modes and settings. Windows are never shown."""
import sys,json,types,queue,tempfile,random,tkinter as tk; from pathlib import Path
sys.dont_write_bytecode=True; A=Path(sys.argv[1]); sys.path.insert(0,str(A)); import keymapper as k; from touch import *
L=k.load_layout(A/"layouts/real-cricket.json"); T=[1.0]; ev=[]; m=Mapper(lambda *a: ev.append((round(T[0],3),)+a),L)
def run(s):
    for _ in range(round(s/.004)): T[0]+=.004; m.tick(T[0])
P={b["key"]:(b["x"],b["y"]) for b in L["buttons"]}; st=L["stick"]; assert set(P)=={"Space","R","F","Q","E","V"}
for key,at in P.items():   # down at once, up only when the key is let go
    ev.clear(); m.key_down(key,T[0]); assert ev[0][1]==DOWN and ev[0][3:]==at; run(.3); assert len(ev)==1; m.key_up(key); assert [e[1] for e in ev]==[DOWN,UP]
r=.5**.5
for keys,(dx,dy) in {"W":(0,-1),"WD":(r,-r),"D":(1,0),"SD":(r,r),"S":(0,1),"AS":(-r,r),"A":(-1,0),"WA":(-r,-r)}.items():
    ev.clear(); [m.key_down(c,T[0]) for c in keys]; run(.2); e=[x for x in ev if x[2]==1]; assert e[0][1]==DOWN and abs(e[0][3]-st["x"])<1e-9 and abs(e[-1][3]-st["x"]-dx*st["radius"])<1e-6 and abs(e[-1][4]-st["y"]-dy*st["radius"]*L["aspect"])<1e-6
    n=len(ev); m.key_down("Space",T[0]); run(.1); m.key_up("Space"); assert not [x for x in ev[n:] if x[2]==1],"the direction must hold still during the hit"; [m.key_up(c) for c in keys]; run(.02); assert ev[-1][1:3]==(UP,1)
rnd=random.Random(4); ev.clear()
for _ in range(20000):
    if rnd.random()<.1: c=rnd.choice([*P,"W","A","S","D"]); m.key_down(c,T[0]) if c not in m.held else m.key_up(c)
    run(.004)
m.release_all(); down=set()
for e in ev:
    assert e[2] not in (2,4),"no camera or fire finger in cricket"
    if e[1]==DOWN: assert e[2] not in down; down.add(e[2])
    else: assert e[2] in down; e[1]==UP and down.discard(e[2])
assert not down; print("cricket keys ok,",len(ev),"touches")
# the app around it
App=k.App; a=App.__new__(App); tmp=Path(tempfile.mkdtemp())
def start(name):
    global a
    a=App.__new__(App); a.path=tmp/f"{name}.json"; a.path.write_text((A/f"layouts/{name}.json").read_text(encoding="utf8"),encoding="utf8"); a.layout=k.load_layout(a.path); a.layout["test_log"]=False; a.game=name.replace("-"," ").title(); a.camera=a.layout.get("camera",True)
    a.phone=types.SimpleNamespace(heat=lambda:"",refresh_size=lambda:(2408,1080),size=(2408,1080),touch=lambda *z:sent.append(z)); a.log=types.SimpleNamespace(start=lambda *x:None,stop=lambda:None,write=lambda *z:None,step=lambda *z:None,held=lambda *z:None); a.mode="mouse"; a.rect=(0,0,1920,861); a.client=(0,0,1920,1080); a.selected=a.drag=None; a.stick_step=0; a.visible=True; a.hotkeys=queue.Queue(); a.phone_window=None; a.raw=types.SimpleNamespace(working=True,take=lambda:(0,0),take_clicks=lambda:[],take_seen=lambda:[]); a.moved=[0,0]; a.last_loop=a.last_moved=0.; a.clicked=0.
    a.mapper=Mapper(a.send,a.layout,note=a.note); a.show_windows=lambda:None; a.fit=lambda:None; a.place_bar=lambda:None; centred.clear(); a.center_mouse=lambda: centred.append(1) or setattr(a,"center",(0,0)); a._build_windows(); a.root.after=lambda *z:None; a.catcher.focus_force=lambda:None; a.read_mouse=lambda:None
sent=[]; centred=[]; texts=lambda:[a.canvas.itemcget(i,"text") for i in a.canvas.find_all() if a.canvas.type(i)=="text"]
k.user32=types.SimpleNamespace(GetAsyncKeyState=lambda v:0x8000 if v in pressed else 0,SetForegroundWindow=lambda w:None,SetCursorPos=lambda *z:None); pressed=set()
start("real-cricket"); a.set_mode("play"); assert a.mode=="free" and not centred and str(a.catcher.cget("cursor"))=="arrow" and not any("UNLOCKED" in t for t in texts()) and {"Space","R","Q","E","F","V","W"}<=set(texts()) and "Look" not in texts(),(a.mode,texts())
E=lambda **q:types.SimpleNamespace(**q); pressed={32}; a.on_key(E(keycode=32)); a.loop(); a.on_key_up(E(keycode=32)); assert [s[0] for s in sent]==[DOWN,UP]
sent.clear(); pressed={1}; a.on_press(E(num=1,x_root=960,y_root=430)); a.on_drag(E(x_root=1000,y_root=400)); a.loop(); a.on_release(E(num=1,x_root=1000,y_root=400)); assert [s[0] for s in sent]==[DOWN,MOVE,UP] and abs(sent[0][2]-.5)<1e-3   # the mouse is a finger
a.hotkeys.put("play"); a.loop(); assert a.mode=="mouse"; a.hotkeys.put("play"); a.loop(); assert a.mode=="free"
a.set_mode("edit"); assert "Look" not in texts(); a.select(a.layout["stick"]); assert a.status.cget("text").startswith("Shot:"); a.set_mode("mouse"); a.settings.build()
def walk(x):
    yield x
    for c in x.winfo_children(): yield from walk(c)
t=[str(x.cget("text")) for x in walk(a.settings.body) if isinstance(x,(tk.Label,tk.Button))]; assert "Mouse speed" not in t and "Shot up" in t and "tap" not in t and "hold" not in t,t; assert a.settings.window.title()=="Real Cricket - Settings"; a.save(); a.root.destroy()
start("free-fire"); a.set_mode("play"); assert a.mode=="play" and centred and str(a.catcher.cget("cursor"))=="none"; a.hotkeys.put("play"); a.loop(); assert a.mode=="free" and any("UNLOCKED" in t for t in texts()); a.hotkeys.put("play"); a.loop(); assert a.mode=="play"
a.set_mode("edit"); assert "Look" in texts(); a.set_mode("mouse"); a.settings.build(); t=[str(x.cget("text")) for x in walk(a.settings.body) if isinstance(x,(tk.Label,tk.Button))]; assert "Mouse speed" in t and "Move up" in t and "tap" in t; a.save(); assert "camera" not in json.loads(a.path.read_text(encoding="utf8")); a.root.destroy(); print("app modes ok for both games")
