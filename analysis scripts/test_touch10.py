import math
import sys,random; sys.path.insert(0, sys.argv[1])
from touch import *
T=[0.0]; SKIP=[True]
def make(**o):
    ev=[]; T[0]=1.0
    lay=dict(aspect=2.18,speed_x=.5,speed_y=.42,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.745,y=.5),
      buttons=[dict(key="Space",name="Jump",x=.9,y=.7),dict(key="Left click",name="Fire",aim=True,x=.8,y=.7)]); lay.update(o)
    m=Mapper(lambda *a: ev.append((round(T[0],4),)+a),lay); m.back=[0,0]; lift=m._lift_aim
    def counted(why,now=None):
        p=list(m.pending); lift(why,now); m.back[0]+=m.pending[0]-p[0]; m.back[1]+=m.pending[1]-p[1]
    start=m._start_aim
    def started(*a):
        start(*a)
        if SKIP[0]: m.aim["primed"]=True
    m._start_aim=started; m._lift_aim=counted; return m,ev
def run(m,sec):
    for _ in range(round(sec/.004)): T[0]+=.004; m.tick(T[0])
def stick(e): x,y=e[3],e[4]; return round((x-.2)/.05,3),round((y-.7)/(.05*2.18),3)
r=round(.5**.5,3)
for keys,want in {"W":(0,-1),"WD":(r,-r),"D":(1,0),"SD":(r,r),"S":(0,1),"AS":(-r,r),"A":(-1,0),"WA":(-r,-r)}.items():
    m,e=make(); [m.key_down(k) for k in keys]; run(m,.3); s=[x for x in e if x[2]==1]
    assert s[0][1]==DOWN and stick(s[0])==(0,0) and s[1][0]-s[0][0]>=.0249 and stick(s[-1])==want,(keys,stick(s[-1]))
def aims(e):  # at every moment: how many aiming fingers are down
    n=set(); most=0
    for _,a,p,x,y in e:
        if p in(2,4): n.add(p) if a!=UP else n.discard(p); most=max(most,len(n))
    return most
# jumping and running never touch the camera finger
base=None
for keys in ((),("W","D"),("S",)):
    m,e=make(); m.mouse_move(.02,0); run(m,.1); [m.key_down(k) for k in keys]
    for _ in range(50): m.mouse_move(.002,-.001); run(m,.004)
    [m.key_up(k) for k in keys]; run(m,.05); look=[x[1:] for x in e if x[2]==2]; base=base or look; assert look==base,keys
# firing: the look finger lifts first, then the fire finger goes down still, then it aims at the same speed as the camera
for keys in ((),("W","D"),("Space",),("Space","W")):
    m,e=make(); m.mouse_move(.02,0); run(m,.1); [m.key_down(k,T[0]) for k in keys]; run(m,.1); e.clear(); m.key_down("Left click",T[0]); m.mouse_move(.04,-.05); run(m,.1)
    a=[x for x in e if x[2] in(2,4)]; a=a if "Space" not in keys else [(0,UP,2,0,0)]+a; assert [x[1:3] for x in a[:2]]==[(UP,2),(DOWN,4)] and a[1][3:]==(.8,.7),a
    assert a[2][1:3]==(MOVE,4) and a[2][0]-a[1][0]>=.0199 and abs(a[-1][3]-.82)<1e-9 and abs(a[-1][4]-(.7-.05*.42*2.18))<1e-9,a
    n=len(e); m.key_up("Left click"); assert e[n][1:3]==(UP,4); m.mouse_move(.01,0); run(m,.1); assert [x[1:3] for x in e[n+1:] if x[2] in(2,4)][:2]==[(DOWN,2),(MOVE,2)]
# fire without mouse movement: a plain still press; a long swing restarts on the button and fire resumes even if the mouse stops
m,e=make(); m.key_down("Left click",T[0]); run(m,3); assert len(e)==1; m.key_up("Left click"); assert [x[1:] for x in e]==[(DOWN,4,.8,.7),(UP,4,.8,.7)]
m,e=make(); m.key_down("Left click",T[0]); run(m,.05); m.mouse_move(.5,0); run(m,.004); m.pending=[0.0,0.0]; run(m,.1); assert [x[1] for x in e if x[2]==4][-1]==DOWN and m.aim
rnd=random.Random(7)
for trial in range(120):
    m,e=make(); fed=[0,0]
    for _ in range(500):
        if rnd.random()<.04: k=rnd.choice(["W","A","S","D","Space","Left click"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        if rnd.random()<.8: a,b=rnd.gauss(.003*(trial%3-1),.012),rnd.gauss(0,.006); m.mouse_move(a,b); fed[0]+=a*.5; fed[1]+=b*.42*2.18
        T[0]+=.004; m.tick(T[0])
    run(m,.8); pos={}; got=[0,0]
    for _,a,p,x,y in e:
        if p not in(2,4): continue
        assert .52<=x<=.985 and .05<=y<=.95
        if a==MOVE: got[0]+=x-pos[p][0]; got[1]+=y-pos[p][1]
        pos[p]=(x,y)
    assert aims(e)<=1,"two aiming fingers"; assert abs(got[0]-fed[0]-m.back[0])+abs(got[1]-fed[1]-m.back[1])<1e-6,(got,fed,m.back)
    m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# unlock lifts only what the mouse does; the free pointer is a finger
m,e=make(); [m.key_down(k,T[0]) for k in("W","Left click")]; m.mouse_move(.02,0); run(m,.1); e.clear(); m.release_mouse(); assert {x[1] for x in e}=={UP} and len(e)==1 and "W" in m.held and m.stick
m.pointer_down(.3,.3); m.pointer_move(.4,.4); m.pointer_up(); m.pointer_up(); assert [x[1] for x in e if x[2]==3]==[0,2,1]
m,e=make(); m.pointer_down(.3,.3); m.release_all(); assert [x[1] for x in e]==[0,1]
# slow careful aiming keeps one finger
m,e=make(); [(m.mouse_move(.002,0),run(m,.3)) for _ in range(20)]; assert sum(x[1]==DOWN for x in e)==1
# your combo: sprint, jump, gun (two buttons on one key), aim. never two fingers on the right half, taps of 40 ms, no turn lost
B=[dict(key="Space",name="Jump",x=.9,y=.7),dict(key="1",name="g1",x=.88,y=.1),dict(key="1",name="g2",x=.82,y=.2),dict(key="Shift",name="Run",x=.14,y=.5),dict(key="G",name="Grenade",hold=True,x=.64,y=.9),dict(key="Left click",name="Fire",aim=True,x=.8,y=.7)]
m,e=make(buttons=B); m.mouse_move(.02,0); run(m,.05); m.key_down("Shift",T[0]); run(m,.1); assert "Shift" in m.fingers and m.aim; m.key_up("Shift"); fed=.02*.5
for at in range(120):
    if at==5: m.key_down("Space",T[0])
    if at==22: m.key_down("1",T[0])
    if at==45: m.key_up("Space")
    if at==50: m.key_up("1")
    m.mouse_move(.001,0); fed+=.0005; T[0]+=.004; m.tick(T[0])
run(m,.2); down={}; pos={}; got=0
for t0,a,p,x,y in e:
    if a==DOWN:
        if x>=.5 and p==2: assert not [q for q in down if down[q][1]>=.5],"look finger next to another finger"
        down[p]=(t0,x)
    elif a==UP:
        s,x0=down.pop(p)
        if x0 in(.9,.88,.82): assert .0399<=t0-s<.0481,(x0,t0-s)
    if a==MOVE and p==2: got+=x-pos[p]
    pos[p]=x
assert abs(got-fed-m.back[0])<1e-6 and m.back[0]>0 and not any(q!=2 for q in down),(got,fed,down)
# a held button on the right: after it is released the camera finger touches again
m,e=make(buttons=B); m.mouse_move(.02,0); run(m,.1); m.key_down("G",T[0]); run(m,.3); assert m.aim["key"]=="G"; e.clear(); m.key_up("G"); assert [x[1:3] for x in e]==[(UP,4)]; m.mouse_move(.01,0); run(m,.1); assert (DOWN,2) in [x[1:3] for x in e]
# jumping while firing taps and never lifts fire
m,e=make(buttons=B); m.key_down("Left click",T[0]); run(m,.1); m.key_down("Space",T[0]); m.mouse_move(.05,0); run(m,.2); assert not any(x[1]==UP and x[2]==4 for x in e) and abs(m.aim["x"]-.825)<1e-9 and not m.taps
m,e=make(buttons=B); m.key_down("Space",T[0]); m.release_all(); assert [x[1] for x in e]==[0,1]
m,e=make(buttons=[dict(key="F",name="a",x=.6,y=.5),dict(key="F",name="b",x=.7,y=.5)]); m.key_down("F",T[0]); m.key_up("F"); run(m,.05); assert [x[1] for x in e]==[0,0,1,1]
p=Phone.__new__(Phone); p.serial="x"; V="  Display: mDisplayId=55\n cur=1920x880 app=1920x880\n"; R="  Display: mDisplayId=0 (organized)\n cur=2772x1272 app=2772x1272\n"
for text in (V+R,R+V): p._run=lambda *a: text; assert p.refresh_size()==(2772,1272)
# every new aiming finger stays still for a full game frame, and steps made just before a lift are made again
for trial in range(40):
    m,e=make(buttons=B); last={}
    for _ in range(600):
        if rnd.random()<.04: k=rnd.choice(["Space","1","G","Left click","W"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        m.mouse_move(rnd.gauss(.004,.01),rnd.gauss(0,.004)); T[0]+=.004; m.tick(T[0])
    for x in e:
        if x[1]==DOWN: last[x[2]]=x[0]
        if x[1]==MOVE and x[2] in(2,4): assert x[0]-last[x[2]]>=.0199,(x,last)
# gloo wall: E stays down while held, the mouse aims it, it never restarts, crouch gets a tap, and letting go lifts it where it is
B2=B+[dict(key="E",name="Gloo wall",hold=True,x=.759,y=.768),dict(key="E",name="Crouch",x=.931,y=.898)]
m,e=make(buttons=B2); m.mouse_move(.02,0); run(m,.1); e.clear(); m.key_down("E",T[0])
for _ in range(400): m.mouse_move(.004,-.001); run(m,.004)
g=[x for x in e if x[2]==4]; c=[x for x in e if x[2]>10]; assert [x[1] for x in c]==[DOWN,UP] and c[0][3]==.931 and .0399<=c[1][0]-c[0][0]<.0481,c
assert g[0][1]==DOWN and g[0][3:]==(.759,.768) and all(x[1]==MOVE for x in g[1:]) and abs(g[-1][3]-.985)<1e-9 and len(g)>20 and not any(x[2]==2 and x[1]==DOWN for x in e)
n=len(e); m.key_up("E"); assert e[n][1:3]==(UP,4) and len(e)==n+1; m.mouse_move(.01,0); run(m,.1); assert [x[1:3] for x in e[n+1:]][:2]==[(DOWN,2),(MOVE,2)]
m,e=make(buttons=B2); m.key_down("E",T[0]); run(m,2); assert [x[1] for x in e if x[2]==4]==[DOWN]; m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
SKIP[0]=False; PX,PY=Mapper.PRIME
for key in (None,"Left click"):
    for dx,dy in ((.01,0),(-.01,0),(0,.01),(0,-.01),(.0003,0),(.01,.01)):
        m,e=make(); key and m.key_down(key,T[0]); m.mouse_move(dx,dy); run(m,.07); a=[x for x in e if x[2] in(2,4)]; assert [x[1] for x in a]==[DOWN,MOVE,MOVE],a
        ux,uy=(a[1][3]-a[0][3])/PX,(a[1][4]-a[0][4])/PY; assert a[2][0]-a[1][0]>=.0179 and abs(math.hypot(ux,uy)-1)<1e-6 and ux*dx>=0 and uy*dy>=0
        assert abs(a[2][3]-a[1][3]-dx*.5)<1e-9 and abs(a[2][4]-a[1][4]-dy*.42*2.18)<1e-9   # then exactly the mouse movement
        n=len(e); m.mouse_move(dx,dy); run(m,.05); assert abs(e[-1][3]-a[2][3]-dx*.5)<1e-9 and len(e)==n+1   # only once per finger
m,e=make(); m.key_down("Left click",T[0]); run(m,1); assert len(e)==1   # a still click stays still
rnd=random.Random(9)
for trial in range(60):
    m,e=make(buttons=B2)
    for _ in range(500):
        if rnd.random()<.05: k=rnd.choice(["Space","1","E","Left click","W"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        m.mouse_move(rnd.gauss(.002,.01),rnd.gauss(0,.005)); T[0]+=.004; m.tick(T[0])
    m.release_all(); assert all(.5<x[3]<=.985 for x in e if x[2] in(2,4)) and sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# jump keeps the camera finger down; nothing moves during the tap and the next frame; nothing is lost. A gun still lifts it
SKIP[0]=True; B3=[{**b,"keeps_camera":b["name"]=="Jump"} for b in B2]
m,e=make(buttons=B3); m.mouse_move(.02,0); run(m,.1); e.clear(); at=T[0]; m.key_down("Space",T[0])
for _ in range(40): m.mouse_move(.001,0); run(m,.004)
assert not any(x[2]==2 and x[1]!=MOVE for x in e); mv=[x for x in e if x[2]==2]; assert mv[0][0]-at>=.0599 and abs(mv[-1][3]-(.54+.03))<1e-9,(mv[0][0]-at,mv[-1])
m.key_down("1",T[0]); assert any(x[2]==2 and x[1]==UP for x in e)
print("all logic ok")
