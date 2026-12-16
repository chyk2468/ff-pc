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
import settings as st_
for n in ("_box_clicked","captured","cancel_capture","build"):
    def wrap(f,n=n):
        def g(self,*a_):
            print("  ",n,[getattr(x,"num",x if isinstance(x,str) else "") for x in a_]); return f(self,*a_)
        return g
    setattr(st_.SettingsWindow,n,wrap(getattr(st_.SettingsWindow,n)))
b0=k.App.bind
def b1(self,i,key,d=None): print("   bind",i.get("name"),key,d); r=b0(self,i,key,d); print("   ->",i.get("key"),i is self.layout["buttons"][1]); return r
k.App.bind=b1
a=k.App("selftest"); root=a.root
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
n=len(a.layout["buttons"])
a.on_press(mev(.5,.5)); a.on_release(mev(.5,.5)); a.on_key(key(86)); assert len(a.layout["buttons"])==n+1 and a.selected["key"]=="V"
a.on_press(mev(.5,.5)); a.on_drag(mev(.55,.45)); a.on_release(mev(.55,.45)); assert abs(a.selected["x"]-.55)<.002
a.on_key(key(32)); jump=[b for b in a.layout["buttons"] if b["name"]=="Jump"][0]; assert jump["key"]=="" and a.selected["key"]=="Space"
a.on_key(key(87)); assert a.selected["key"]=="W" and a.layout["stick"]["keys"][0]==""
a.on_key(key(46)); assert len(a.layout["buttons"])==n
st=a.layout["stick"]; a.on_press(mev(st["x"],st["y"])); a.on_release(mev(0,0)); [a.on_key(key(v)) for v in(38,37,40,39)]; assert st["keys"]==["Up","Left","Down","Right"],st
saved=json.load(open(a.path,encoding="utf-8")); assert saved["stick"]["keys"]==st["keys"]; assert "sensitivity" not in saved and saved["speed_x"]==saved["speed_y"]
print("editing ok"); pump(.2)
a.set_mode("settings"); pump(.5); w=a.settings
import tkinter as tk
def click(b,n):
    b.event_generate(f"<ButtonPress-{n}>"); b.winfo_exists() and b.event_generate(f"<ButtonRelease-{n}>")
def walk(x):
    yield x
    for c in x.winfo_children(): yield from walk(c)
sc=[x for x in walk(w.body) if isinstance(x,tk.Scale)]; assert len(sc)==5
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
print("settings ok"); pump(.3); grab("settings")
a.on_key(key(27)); assert a.mode=="mouse" and not w.window.winfo_viewable()
a.set_mode("play"); pump(.3); ev.clear(); grab("play")
a.on_press(mev(.5,.5,1)); assert ev[0][0]==0 and abs(ev[0][2]-.8141)<.001, ev
pump(.1); assert [e[0] for e in ev if e[1]==ev[0][1]]==[0,1]
ev.clear(); x,y=a.center; t=time.time(); k.user32.SetCursorPos(x+60,y+10); pump(.15); mv=[e for e in ev if e[1]==2]; print("look events",mv[:3])
pump(.5); assert ev[-1][0]==1
a.on_key(key(27)); assert a.mode=="mouse"; pump(.3); grab("mouse")
k.window_pid=real; a.close(); print("ui ok")
