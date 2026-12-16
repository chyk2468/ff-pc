import sys,random; sys.path.insert(0, sys.argv[1])
from touch import *
T=[0.0]
def make(**o):
    ev=[]; T[0]=1.0
    lay=dict(aspect=2.18,speed_x=.5,speed_y=.42,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.745,y=.5),
      buttons=[dict(key="Space",name="Jump",x=.9,y=.7),dict(key="Left click",name="Fire",x=.8,y=.7)]); lay.update(o)
    m=Mapper(lambda *a: ev.append((round(T[0],4),)+a),lay); return m,ev
def run(m,sec):
    for _ in range(round(sec/.004)): T[0]+=.004; m.tick(T[0])
def stick(e): x,y=e[3],e[4]; return round((x-.2)/.05,3),round((y-.7)/(.05*2.18),3)
r=round(.5**.5,3)
for keys,want in {"W":(0,-1),"WD":(r,-r),"D":(1,0),"SD":(r,r),"S":(0,1),"AS":(-r,r),"A":(-1,0),"WA":(-r,-r)}.items():
    m,e=make(); [m.key_down(k) for k in keys]; run(m,.3); s=[x for x in e if x[2]==1]
    assert s[0][1]==DOWN and stick(s[0])==(0,0) and s[1][0]-s[0][0]>=.0249 and stick(s[-1])==want,(keys,stick(s[-1]))
# firing, jumping and running never touch the camera finger, and the fire finger never moves
base=None
for keys in ((),("Left click",),("Space",),("W","D"),("Left click","Space","W")):
    m,e=make(); m.mouse_move(.02,0); run(m,.1); [m.key_down(k) for k in keys]
    for _ in range(50): m.mouse_move(.002,-.001); run(m,.004)
    [m.key_up(k) for k in keys]; run(m,.05); look=[x[1:] for x in e if x[2]==2]; base=base or look; assert look==base,keys
    assert all(x[1]!=MOVE for x in e if x[2]>10); assert sum(x[1]==DOWN for x in e if x[2]==2)==1
# random play: never in the left half, no movement lost, nothing left pressed
rnd=random.Random(7)
for trial in range(80):
    m,e=make(); fed=[0,0]
    for _ in range(500):
        if rnd.random()<.03: k=rnd.choice(["W","A","S","D","Space","Left click"]); m.key_down(k) if k not in m.held else m.key_up(k)
        if rnd.random()<.8: a,b=rnd.gauss(.003*(trial%3-1),.012),rnd.gauss(0,.006); m.mouse_move(a,b); fed[0]+=a*.5; fed[1]+=b*.42*2.18
        T[0]+=.004; m.tick(T[0])
    run(m,.5); pos={}; got=[0,0]
    for _,a,p,x,y in e:
        if p!=2: continue
        assert .52<=x<=.97 and .05<=y<=.95
        if a==MOVE: got[0]+=x-pos[p][0]; got[1]+=y-pos[p][1]
        pos[p]=(x,y)
    assert abs(got[0]-fed[0])+abs(got[1]-fed[1])<1e-6
    m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# unlock lifts only what the mouse does; the free pointer is a finger
m,e=make(); [m.key_down(k) for k in("W","Left click")]; m.mouse_move(.02,0); run(m,.1); e.clear(); m.release_mouse(); assert {x[1] for x in e}=={UP} and len(e)==2 and "W" in m.held and m.stick
m.pointer_down(.3,.3); m.pointer_move(.4,.4); m.pointer_up(); m.pointer_up(); assert [x[1] for x in e if x[2]==3]==[0,2,1]
m,e=make(); m.pointer_down(.3,.3); m.release_all(); assert [x[1] for x in e]==[0,1]
# slow careful aiming keeps one finger
m,e=make(); [(m.mouse_move(.002,0),run(m,.3)) for _ in range(20)]; assert sum(x[1]==DOWN for x in e)==1
m,e=make(buttons=[dict(key="F",name="a",x=.6,y=.5),dict(key="F",name="b",x=.7,y=.5)]); m.key_down("F"); m.key_up("F"); assert [x[1] for x in e]==[0,0,1,1]
p=Phone.__new__(Phone); p.serial="x"; V="  Display: mDisplayId=55\n cur=1920x880 app=1920x880\n"; R="  Display: mDisplayId=0 (organized)\n cur=2772x1272 app=2772x1272\n"
for text in (V+R,R+V): p._run=lambda *a: text; assert p.refresh_size()==(2772,1272)
print("all logic ok")
