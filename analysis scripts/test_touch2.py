import sys; sys.path.insert(0, sys.argv[1])
from touch import *
T=[0.0]
def make(**o):
    ev=[]; T[0]=1.0
    lay=dict(aspect=2.0,speed_x=1.0,speed_y=0.5,fire_x=1.0,fire_y=2.0,fire_drag=True,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.6,y=.5),
      buttons=[dict(key="Space",name="Jump",x=.9,y=.7),dict(key="L",name="Fire",x=.8,y=.7,drag=True)]); lay.update(o)
    m=Mapper(lambda *a: ev.append((round(T[0],4),)+a),lay,lambda:T[0]); return m,ev
def run(m,sec):
    for _ in range(round(sec/.004)): T[0]+=.004; m.tick(T[0])
def stick(e): x,y=e[3],e[4]; return round((x-.2)/.05,3),round((y-.7)/.1,3)
# all 8 directions, always starting still at the centre, same distance out
r=round(.5**.5,3)
for keys,want in {"W":(0,-1),"WD":(r,-r),"D":(1,0),"SD":(r,r),"S":(0,1),"AS":(-r,r),"A":(-1,0),"WA":(-r,-r)}.items():
    m,e=make(); [m.key_down(k) for k in keys]; run(m,.3); s=[x for x in e if x[2]==1]
    assert s[0][1]==DOWN and stick(s[0])==(0,0); assert s[1][0]-s[0][0]>=.0249,(s[0],s[1]); assert stick(s[-1])==want,(keys,stick(s[-1]))
    assert s[-1][0]-s[0][0]<.11
m,e=make(); m.key_down("W"); run(m,.2); n=len(e); m.key_down("A"); run(m,.2); path=[stick(x) for x in e[n:]]; assert len(path)>4 and path[-1]==(-r,-r); print("W to W+A glides through",path[::3])
assert sum(x[1]==DOWN for x in e)==1; m.key_up("W"); m.key_up("A"); run(m,.01); assert e[-1][1]==UP
m,e=make(glide=0.0); m.key_down("D"); run(m,.05); assert stick(e[-1])==(1,0)
# fire drag: the fire finger itself moves, starts still, releases where it ended
m,e=make(); m.key_down("L"); m.mouse_move(0,-.02); run(m,.1); f=e[0][2]; assert all(x[2]==f for x in e),e
assert e[1][0]-e[0][0]>=.0249 and abs(e[-1][4]-(.7-.02*2*2))<1e-9; m.key_up("L"); assert e[-1][1]==UP and abs(e[-1][4]-.62)<1e-9
# past the screen edge the look finger takes over and fire stays down
m,e=make(); m.key_down("L"); m.mouse_move(.3,0); run(m,.1); assert max(x[3] for x in e if x[2]==e[0][2])==.97
look=[x for x in e if x[2] in (2,3)]; assert abs(look[-1][3]-look[0][3]-.13)<1e-6,look and not any(x[1]==UP and x[2]==e[0][2] for x in e)
# the look finger lifts when fire starts; switch off gives the old way
m,e=make(); m.mouse_move(.01,0); run(m,.1); m.key_down("L"); assert [x[1] for x in e[-2:]]==[UP,DOWN]
m,e=make(fire_drag=False); m.key_down("L"); m.mouse_move(.01,0); run(m,.1); assert {x[2] for x in e}=={e[0][2],2}
# a big look movement loses nothing
m,e=make(); m.mouse_move(.5,0); run(m,.6); moved=0;last={}
for _,a,p,x,y in e:
    if a==MOVE: moved+=x-last[p]
    last[p]=x
assert abs(moved-.5)<1e-6
m,e=make(); [m.key_down(k) for k in("W","Space","L")]; run(m,.1); m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)==3
p=Phone.__new__(Phone); p.serial="x"
V="  Display: mDisplayId=55\n cur=1920x880 app=1920x880\n"; R="  Display: mDisplayId=0 (organized)\n cur=2772x1272 app=2772x1272\n"
for text in (V+R,R+V):
    p._run=lambda *a: text
    assert p.refresh_size()==(2772,1272)

# no aiming finger ever enters the left half, whatever the mouse does, and nothing stays pressed
import random
rnd=random.Random(5)
for trial in range(60):
    m,e=make(aspect=2.18,speed_x=.4,speed_y=.25,fire_x=.4,fire_y=.4,look=dict(x=.845,y=.5)); fed=0
    for _ in range(400):
        if rnd.random()<.02: m.key_down("L") if "L" not in m.held else m.key_up("L")
        if rnd.random()<.03: k=rnd.choice("WASD"); m.key_down(k) if k not in m.held else m.key_up(k)
        if rnd.random()<.8: m.mouse_move(rnd.gauss(.004 if trial%2 else -.004,.01),rnd.gauss(0,.006))
        T[0]+=.004; m.tick(T[0])
    m.release_all(); assert min(x[3] for x in e if x[2]!=1)>=.52,min(x[3] for x in e if x[2]!=1)
    assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# turning right starts on the left side of the area, turning left at the Look point; not on top of a button
m,e=make(look=dict(x=.845,y=.5)); m.mouse_move(.01,0); run(m,.05); assert abs(e[0][3]-.54)<1e-9
m,e=make(look=dict(x=.845,y=.5)); m.mouse_move(-.01,0); run(m,.05); assert e[0][3]==.845
m,e=make(look=dict(x=.845,y=.5),buttons=[dict(key="F",name="F",x=.58,y=.45)]); m.mouse_move(.01,0); run(m,.05); assert e[0][3]==.845
# small careful aiming with pauses keeps one finger down, in both directions
for d in (.002,-.002):
    m,e=make(look=dict(x=.845,y=.5))
    for _ in range(20): m.mouse_move(d,0); run(m,.3)
    assert sum(x[1]==DOWN for x in e)==1,(d,e)
m,e=make(look=dict(x=.845,y=.5)); m.mouse_move(.4,0); run(m,.05); run(m,.1); assert e[-1][1]==UP  # after a big turn it resets in the pause
# one key on several buttons presses and releases all of them; a key can also be a movement key
m,e=make(buttons=[dict(key="F",name="a",x=.6,y=.5),dict(key="F",name="b",x=.7,y=.5),dict(key="W",name="c",x=.9,y=.5)])
m.key_down("F"); m.key_up("F"); assert [x[1] for x in e]==[0,0,1,1] and len({x[2] for x in e})==2
m.key_down("W"); run(m,.1); m.key_up("W"); run(m,.1); assert sum(x[1]==0 for x in e)==sum(x[1]==1 for x in e)==4
print("all logic ok")
