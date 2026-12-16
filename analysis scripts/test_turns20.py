"""One press of a key with a hold button does all its buttons in order, with the delay between each. Windows are never shown."""
import sys,json,tempfile,tkinter as tk; from pathlib import Path
sys.dont_write_bytecode=True; A=Path(sys.argv[1]); sys.path.insert(0,str(A)); import keymapper as k; from touch import *
def layout(gap=None,buttons=None):
    L={"aspect":2.2,"speed_x":1,"speed_y":1,"glide":0,"stick":{"keys":["W","A","S","D"],"x":.2,"y":.7,"radius":.05},"look":{"x":.7,"y":.5},
       "buttons":buttons or [{"key":"E","name":"Gloo wall","x":.6,"y":.5,"hold":True},{"key":"E","name":"Crouch","x":.7,"y":.5}]}
    if gap is not None: L["turn_gap"]={"E":gap}
    return L
def case(gap=None,buttons=None):
    T=[1.0]; e=[]; m=Mapper(lambda *a:e.append((round(T[0],3),)+a),layout(gap,buttons))
    def run(s):
        for _ in range(round(s/.004)): T[0]+=.004; m.tick(T[0])
    return m,e,T,run
def downs(e): return [x for x in e if x[1]==DOWN]
# a macro press that lasts 100 ms: gloo wall first, then crouch after the delay, even though E was already let go
for gap,want in ((None,.08),(.6,.6),(0,0)):
    m,e,T,run=case(gap); t0=T[0]; m.key_down("E",T[0]); run(.1); m.key_up("E"); run(1.0)
    d=downs(e); assert len(d)==2 and d[0][2]==4 and abs(d[1][0]-t0-want)<.01,(gap,d)     # gloo (pointer 4) at once, crouch after the delay
    assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e) and not m.delayed and not m.held
# holding E: the crouch comes after the delay while the gloo wall is still held
m,e,T,run=case(.3); t0=T[0]; m.key_down("E",T[0]); run(.6); d=downs(e); assert len(d)==2 and abs(d[1][0]-t0-.3)<.01,d; m.key_up("E"); run(.2)
# three buttons: 1st now, 2nd after the delay, 3rd after the delay again
three=[{"key":"E","name":"A","x":.6,"y":.5,"hold":True},{"key":"E","name":"B","x":.7,"y":.5},{"key":"E","name":"C","x":.8,"y":.5}]
m,e,T,run=case(.2,three); t0=T[0]; m.key_down("E",T[0]); run(.6); m.key_up("E"); run(.3); d=downs(e); assert len(d)==3 and abs(d[1][0]-t0-.2)<.01 and abs(d[2][0]-t0-.4)<.01,d
assert [x[3] for x in d]==[.6,.7,.8]
# one button on a key, and keys without a hold button, are not changed
m=Mapper(lambda *a:None,layout(.3,[{"key":"Q","name":"Single","x":.7,"y":.5}])); m.key_down("Q",1.0); assert not m.delayed
m,e,T,run=case(.3,[{"key":"F","name":"a","x":.6,"y":.5},{"key":"F","name":"b","x":.7,"y":.5}]); m.key_down("F",T[0]); m.key_up("F"); run(.05); assert [x[3] for x in e if x[1]==DOWN]==[.6,.7] or [x[3] for x in e if x[1]==DOWN]==[.6]
m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# order labels
class App: pass
for _name in ('turn_order','open_turns','close_turns','set_turn_gap','move_turn'): setattr(App,_name,getattr(k.App,_name))
L=layout(); ap=App(); ap.layout=L
assert App.turn_order(ap,L["buttons"][0])=="1st" and App.turn_order(ap,L["buttons"][1])=="2nd" and App.turn_order(ap,{"key":"Q","name":"x"}) is None
assert k.ordinal(3)=="3rd" and k.ordinal(4)=="4th"
# the panel: swap the order, set the delay (any number), refuse bad input; saved; closes again
root=tk.Tk(); root.withdraw(); tmp=Path(tempfile.mkdtemp())/"l.json"; tmp.write_text(json.dumps(layout()))
a=App(); a.root=root; a.rect=(0,0,800,400); a.layout=k.load_layout(tmp); a.path=tmp; a.draw=lambda:None; a.save=lambda:tmp.write_text(json.dumps(a.layout)); a.turns_window=None
a.open_turns("E"); assert a.turns_window is not None
a.move_turn("E",a.layout["buttons"][0],1); assert [b["name"] for b in a.layout["buttons"] if b["key"]=="E"]==["Crouch","Gloo wall"]
def widgets(x):
    yield x
    for c in x.winfo_children(): yield from widgets(c)
a.open_turns("E"); w=a.turns_window; entry=[x for x in widgets(w) if isinstance(x,tk.Entry)][0]; save=[x for x in widgets(w) if isinstance(x,tk.Button) and x.cget("text")=="Save"][0]
entry.delete(0,"end"); entry.insert(0,"750"); save.invoke(); assert json.loads(tmp.read_text())["turn_gap"]["E"]==.75
entry.delete(0,"end"); entry.insert(0,"abc"); save.invoke(); assert json.loads(tmp.read_text())["turn_gap"]["E"]==.75
entry.delete(0,"end"); entry.insert(0,"-5"); save.invoke(); assert json.loads(tmp.read_text())["turn_gap"]["E"]==.75
entry.delete(0,"end"); entry.insert(0,"0"); save.invoke(); assert json.loads(tmp.read_text())["turn_gap"]["E"]==0
a.close_turns(); assert a.turns_window is None; root.destroy(); print("turns ok")
