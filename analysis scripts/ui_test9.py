import sys,time,json,ctypes,os; sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode=True
import keymapper as k
from ctypes import wintypes
from PIL import ImageGrab
S=sys.argv[2]
k.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
k.WINDOW_TITLE="KeyTest Screen"; k.Phone.refresh_size=lambda s: (setattr(s,"size",(2772,1272)),s.size)[1]
hw=k.user32.FindWindowW(None,k.WINDOW_TITLE); assert hw,"phone window not open"
k.user32.WindowFromPoint.argtypes=[wintypes.POINT]; k.user32.WindowFromPoint.restype=wintypes.HWND
k.user32.GetAncestor.restype=wintypes.HWND; r=wintypes.RECT(); o=wintypes.POINT(); k.user32.GetClientRect(hw,ctypes.byref(r)); k.user32.ClientToScreen(hw,ctypes.byref(o))
k.user32.SetForegroundWindow(hw); time.sleep(.5)
pts=[(o.x+r.right*a//10,o.y+r.bottom*b//10) for a in(1,5,9) for b in(2,5,8)]
onTop=all(k.user32.GetAncestor(wintypes.HWND(k.user32.WindowFromPoint(wintypes.POINT(*p))),2)==hw for p in pts)
print("phone window",(o.x,o.y,r.right,r.bottom),"uncovered",onTop)
real=k.window_pid; k.window_pid=lambda h: os.getpid()
ev=[]
orig=k.Phone.touch; k.Phone.touch=lambda self,*a: ev.append(a)
import struct,rawmouse
def only_test_mouse(self,handle):  # movements made by this test have no device; the real mouse has one
    size=wintypes.UINT(64); data=ctypes.create_string_buffer(64)
    if self.user32.GetRawInputData(handle,rawmouse.RID_INPUT,data,ctypes.byref(size),24)<44 or struct.unpack_from("<Q",data,8)[0]: return
    x,y=struct.unpack_from("<ii",data,36)
    with self.lock: self.x+=x; self.y+=y; self.working=True
RAWREAD=k.RawMouse.read; k.RawMouse.read=only_test_mouse
a=k.App("selftest"); root=a.root
a.raw.working=True
def pump(t):
    e=time.time()+t
    while time.time()<e: root.update(); time.sleep(.002)
def grab(n):
    if onTop: ImageGrab.grab(bbox=(o.x,o.y,o.x+r.right,o.y+r.bottom)).save(f"{S}/{n}.png")
pump(.5); print("mode",a.mode,"rect",a.rect)
a.phone.refresh_size(); pump(.4)
a.set_mode("edit"); pump(.6); print("mode",a.mode,"rect",a.rect,"focus",root.focus_get()); grab("edit")
class E: pass
def mev(x,y,num=1):
    e=E(); e.num=num; e.x_root=round(a.rect[0]+x*a.rect[2]); e.y_root=round(a.rect[1]+y*a.rect[3]); e.delta=0; return e
def key(vk): e=E(); e.keycode=vk; return e
assert all(b["key"] for b in a.layout["buttons"]),"leftover empty buttons"
n=len(a.layout["buttons"])
a.on_press(mev(.5,-.02)); a.on_release(mev(.5,-.02)); assert len(a.layout["buttons"])==n
a.on_press(mev(.4,.6)); a.on_release(mev(.4,.6)); a.assign("Left click"); fire=[b for b in a.layout["buttons"] if b["name"]=="Fire"][0]
assert fire["key"]=="Left click" and a.selected["key"]=="Left click" and "also presses Fire" in a.status.cget("text"),a.status.cget("text")
a.on_key(key(46)); a.on_press(mev(.4,.6)); a.on_release(mev(.4,.6)); a.set_mode("edit"); assert len(a.layout["buttons"])==n,"empty button kept"
a.on_press(mev(fire["x"],fire["y"])); a.on_release(mev(fire["x"],fire["y"])); a.duplicate_selected(); c=a.selected; assert c["name"]=="Fire 2" and c["key"]=="Left click" and len(a.layout["buttons"])==n+1
a.on_press(mev(c["x"],c["y"])); a.on_drag(mev(.45,.45)); a.on_release(mev(.45,.45)); assert abs(c["x"]-.45)<.002 and abs(fire["x"]-.8141)<1e-9
pump(.3); grab("edit"); a.on_key(key(87)); assert c["key"]=="W" and a.layout["stick"]["keys"][0]=="W" and "Movement" in a.status.cget("text")
a.on_key(key(46)); assert len(a.layout["buttons"])==n
st=a.layout["stick"]; a.on_press(mev(st["x"],st["y"])); a.on_release(mev(0,0)); [a.on_key(key(v)) for v in(38,37,40,39)]; assert st["keys"]==["Up","Left","Down","Right"],st
saved=json.load(open(a.path,encoding="utf-8")); assert saved["stick"]["keys"]==st["keys"]; assert "sensitivity" not in saved
print("editing ok"); pump(.2)
a.set_mode("settings"); pump(.5); w=a.settings
import tkinter as tk
def click(b,n):
    pump(.1)
    b.event_generate(f"<ButtonPress-{n}>"); b.winfo_exists() and b.event_generate(f"<ButtonRelease-{n}>")
def walk(x):
    yield x
    for c in x.winfo_children(): yield from walk(c)
sc=[x for x in walk(w.body) if isinstance(x,tk.Scale)]; assert len(sc)==6,len(sc)
sc[0].set(.4); pump(.1); sc[1].set(.25); pump(.1)
assert (a.layout["speed_x"],a.layout["speed_y"])==(.4,.25)
plus=[x for x in walk(w.body) if isinstance(x,tk.Button) and x.cget("text")=="+"]; plus[1].invoke(); assert a.layout["speed_y"]==.26
saved=json.load(open(a.path,encoding="utf-8")); assert (saved["speed_x"],saved["speed_y"])==(.4,.26)
box=[x for x in walk(w.body) if isinstance(x,tk.Label) and x.cget("cursor")=="hand2"]
click(box[0],1); pump(.1); assert w.capture; a.on_key(key(87)); assert a.layout["stick"]["keys"][0]=="W"
box=[x for x in walk(w.body) if isinstance(x,tk.Label) and x.cget("cursor")=="hand2"]
click(box[5],1); pump(.1); click(box[5],2); pump(.1); assert a.layout["buttons"][1]["key"]=="Middle click",(a.layout["buttons"][1],w.note.cget("text"),w.capture,a.mode)
box=[x for x in walk(w.body) if isinstance(x,tk.Label) and x.cget("cursor")=="hand2"]
click(box[6],1); pump(.1); a.on_key(key(27)); assert w.capture is None and a.mode=="settings"
en=[x for x in walk(w.body) if isinstance(x,tk.Entry)][0]; en.insert("end","X"); en.event_generate("<KeyRelease>",keysym="x"); pump(.1); print("renamed",a.layout["buttons"][0]["name"])
tb=[x for x in walk(w.body) if isinstance(x,tk.Button) and x.cget("text")=="tap"]; print("tap buttons",len(tb),"hold",len([x for x in walk(w.body) if isinstance(x,tk.Button) and x.cget("text")=="hold"])); b0=[b for b in a.layout["buttons"] if b["x"]>=.5 and not b.get("aim") and not b["hold"]][0]; tb[0].invoke(); assert b0["hold"] and tb[0].cget("text")=="hold"; tb[0].invoke(); assert not b0["hold"]
print("settings ok"); pump(.3); grab("settings")
a.on_key(key(27)); assert a.mode=="mouse" and not w.window.winfo_viewable()
def click_raw(p): a.on_press(mev(.5,.5,1)) if p else a.on_release(mev(.5,.5,1)); a.raw.clicks.put((1,p)); pump(.012)  # Windows and the mouse both report it
a.set_mode("play"); pump(.3); ev.clear(); grab("play")
click_raw(True); assert ev[0][0]==0 and abs(ev[0][2]-.8141)<.001, ev
pump(.1); assert [e[0] for e in ev if e[1]==ev[0][1]]==[0,1]
ev.clear()
# real relative mouse movement, as a mouse would send it
def nudge(dx,dy): k.user32.mouse_event(1,dx,dy,0,0)
nudge(20,0); pump(.2); look=[e for e in ev if e[1]==2]; print("raw working",a.raw.working,"look",look[:2],len(look))
assert a.raw.working and len(look)>=2 and abs((look[-1][2]-look[0][2])-20*3*a.layout["speed_x"]/a.rect[2]-k.Mapper.DEAD_ZONE)<1e-6,look
ev.clear(); g=k.user32.GetAsyncKeyState; k.user32.GetAsyncKeyState=lambda v:0x8000
nudge(20,0); pump(.1); click_raw(True); pump(.06); nudge(40,-30); pump(.15); mid=list(ev); click_raw(False); n=set(); most=0
for e in ev:
    if e[1] in(2,4): n.add(e[1]) if e[0]!=1 else n.discard(e[1]); most=max(most,len(n))
f=[e for e in ev if e[1]==4]; assert most==1 and f[0][0]==0 and abs(f[0][2]-.8141)<1e-3 and f[-1][0]==1 and f[-1][2]>f[0][2]+.02 and f[-1][3]<f[0][3]-.02,f
assert (a.mapper.held==set()) and a.mapper.aim is None; nudge(20,0); pump(.1); assert a.mapper.aim and a.mapper.aim_name()=="look"; print("fire aims:",f[0],f[-1]); ev.clear()
k.RawMouse.read=RAWREAD; pump(.1); ev.clear(); k.user32.mouse_event(2,0,0,0,0); pump(.1); k.user32.mouse_event(4,0,0,0,0); pump(.15); q=[e for e in ev if e[1]==4]; assert [e[0] for e in q if e[0]!=2]==[0,1],("raw click",q); print("real click fires once"); k.RawMouse.read=only_test_mouse; ev.clear()
# hold E: the wall button stays down, the mouse aims it, crouch gets a tap, letting go lifts it
a.on_key(key(69)); pump(.1); nudge(30,-20); pump(.5); g=[e for e in ev if e[1]==4]; assert [e[0] for e in g][0]==0 and abs(g[0][2]-.759)<.001 and not [e for e in g if e[0]==1] and g[-1][0]==2 and g[-1][2]>g[0][2],g
c=[e for e in ev if e[1]>10]; assert [e[0] for e in c]==[0,1],c; a.on_key_up(key(69)); g=[e for e in ev if e[1]==4]; assert g[-1][0]==1; pump(.1); print("hold E ok:",g[0],g[-1]); ev.clear()
# F1 from a real key press: unlock, use the pointer, keys still work, lock again
def f1(): a.hotkeys.put("play"); pump(.3)  # the running app owns the real F1
a.layout["stick"]["keys"]=["W","A","S","D"]; a.on_key(key(87)); pump(.1); n_log=a.log.session
f1(); assert a.mode=="free" and "W" in a.mapper.held and a.mapper.stick and a.catcher.cget("cursor")=="arrow",a.mode
ev.clear(); nudge(50,0); pump(.2); assert not [e for e in ev if e[1]==2],"camera moved while unlocked"
grab("free"); a.on_press(mev(.3,.4,1)); a.on_drag(mev(.35,.45)); a.on_release(mev(.35,.45,1)); f=[e for e in ev if e[1]==3]; assert [e[0] for e in f]==[0,2,1] and abs(f[0][2]-.3)<.002 and abs(f[1][3]-.45)<.002,f
assert not [e for e in ev if e[1]>10 or e[1]==4],"fire pressed while unlocked"; a.on_key(key(82)); a.on_key_up(key(82)); pump(.15); q=[e for e in ev if e[1]>10]; assert len(q)==2 and abs(q[0][2]-.9208333)<1e-6,q
a.on_press(mev(.3,.4,1)); k.user32.GetAsyncKeyState=lambda v:0x8000 if v!=1 else 0; pump(.05); assert a.mapper.pointer is None,"pointer stuck"; k.user32.GetAsyncKeyState=lambda v:0x8000
f1(); assert a.mode=="play" and a.catcher.cget("cursor")=="none" and a.log.session==n_log; ev.clear(); nudge(20,0); pump(.2); assert [e for e in ev if e[1]==2]
a.on_key_up(key(87)); pump(.05); print("F1 ok"); ev.clear()
a.layout["stick"]["keys"]=["W","A","S","D"]; a.on_key(key(87)); a.on_key(key(65)); pump(.2); st=[e for e in ev if e[1]==1]; print("W+A",st[0],st[-1]); assert st[-1][2]<st[0][2] and st[-1][3]<st[0][3]
k.user32.GetAsyncKeyState=g
f1(); a.on_key(key(27)); assert a.mode=="mouse"; assert not a.mapper.held and a.mapper.stick is None and a.mapper.aim is None; pump(.3); grab("mouse"); f1(); assert a.mode=="play"; pump(.2); a.on_key(key(27)); assert a.mode=="mouse"
assert a.log.finishing; a.log.finishing.join(); L=a.log.session; print((L/"log.txt").read_text()); M=max(L.parent.iterdir(),key=lambda q:(q/"movement.csv").stat().st_size); print(sorted(f.name for f in M.iterdir())); assert (M/"video.srt").exists() and (M/"video.mp4").stat().st_size>20000
c=max((q/"movement.csv" for q in L.parent.iterdir()),key=lambda q:q.stat().st_size).read_text().splitlines(); print("movement.csv lines",len(c),c[:3]); assert len(c)>20 and any(",mouse," in l for l in c) and any(",down," in l for l in c)
n0=len(list(L.parent.iterdir())); assert a.layout["test_log"] and a.debug_button.cget("text")=="Debug: on"; pump(.2); grab("debug_on"); a.debug_button.invoke(); pump(.2); assert a.debug_button.cget("text")=="Debug: off" and json.load(open(a.path,encoding="utf-8"))["test_log"] is False
a.set_mode("play"); pump(1.2); assert a.mode=="play" and a.log.file is None and len(list(L.parent.iterdir()))==n0,"recorded while off"; a.set_mode("mouse"); a.set_mode("settings"); pump(.3)
sw=[x for x in walk(w.body) if isinstance(x,tk.Checkbutton) and "Debug" in x.cget("text")][0]; assert not sw.variable.get(); sw.invoke(); assert a.layout["test_log"] and a.debug_button.cget("text")=="Debug: on"; a.set_mode("mouse"); print("debug button ok")
k.window_pid=real; a.close(); print("ui ok")
