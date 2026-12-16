import sys; sys.path.insert(0, sys.argv[1])
from touch import *
T=[0.0]
def make(**o):
    ev=[]; T[0]=1.0
    lay=dict(aspect=2.0,speed_x=1.0,speed_y=0.5,fire_x=1.0,fire_y=2.0,fire_drag=True,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.6,y=.5),
      buttons=[dict(key="Space",x=.9,y=.7),dict(key="L",x=.8,y=.7,drag=True)]); lay.update(o)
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
m,e=make(); m.key_down("L"); m.mouse_move(.3,0); run(m,.1); assert max(x[3] for x in e if x[2]==e[0][2])==.985
look=[x for x in e if x[2] in (2,3)]; assert abs(look[-1][3]-(.6+.115))<1e-6 and not any(x[1]==UP and x[2]==e[0][2] for x in e)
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
print("all logic ok")
