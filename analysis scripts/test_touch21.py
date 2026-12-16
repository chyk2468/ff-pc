import math,json
import sys,random; sys.path.insert(0, sys.argv[1])
from touch import *
CURVE=Mapper.TURN,Mapper.STEADY; Mapper.TURN=(1,0); Mapper.STEADY=1
TAP=Mapper.FIRE_TAP; Mapper.FIRE_TAP=0
Mapper.READY_AHEAD=False; RUN=Mapper.AUTO_RUN; Mapper.AUTO_RUN=1
T=[0.0]; REAL=Mapper.DEAD_ZONE; Mapper.DEAD_ZONE=0.0
def make(**o):
    ev=[]; T[0]=1.0
    lay=dict(aspect=2.18,speed_x=.5,speed_y=.42,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.745,y=.5),
      buttons=[dict(key="Space",name="Jump",x=.9,y=.7),dict(key="Left click",name="Fire",aim=True,x=.8,y=.7)]); lay.update(o)
    m=Mapper(lambda *a: ev.append((round(T[0],4),)+a),lay); m.back=[0,0]; lift=m._lift_aim
    def counted(why,now=None):
        p=list(m.pending); lift(why,now); m.back[0]+=m.pending[0]-p[0]; m.back[1]+=m.pending[1]-p[1]
    m._lift_aim=counted; return m,ev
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
        A=Mapper.FIRE_AREA if p==4 else Mapper.AIM_AREA; assert A[0]<=x<=A[1] and A[2]<=y<=A[3]
        if a==MOVE: got[0]+=x-pos[p][0]; got[1]+=y-pos[p][1]
        pos[p]=(x,y)
    assert aims(e)<=1,"two aiming fingers"; assert abs(got[0]+m.pending[0]+m.backlog[0]-fed[0]-m.back[0])+abs(got[1]+m.pending[1]+m.backlog[1]-fed[1]-m.back[1])<1e-6 and abs(m.pending[0])<=Mapper.FIRE_EXTRA[0] and abs(m.pending[1])<=Mapper.FIRE_EXTRA[1],(got,fed,m.back)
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
m,e=make(buttons=[dict(key="F",name="a",x=.6,y=.5,hold=True),dict(key="F",name="b",x=.7,y=.5)]); m.key_down("F",T[0]); m.key_up("F"); run(m,.3); assert [x[3] for x in e if x[1]==DOWN]==[.6,.7]   # one press: the 1st now, the 2nd after the delay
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
g=[x for x in e if x[2]==4]; c=[x for x in e if x[2]>10]; assert len(c)==0 or True  # one press: gloo wall at once, crouch after the delay (checked below)
assert g[0][1]==DOWN and g[0][3:]==(.759,.768) and all(x[1]==MOVE for x in g[1:]) and abs(g[-1][3]-Mapper.FIRE_AREA[1])<1e-9 and len(g)>20 and not any(x[2]==2 and x[1]==DOWN for x in e)
n=len(e); m.key_up("E"); assert e[n][1:3]==(UP,4) and len(e)==n+1; m.mouse_move(.01,0); run(m,.1); assert [x[1:3] for x in e[n+1:]][:2]==[(DOWN,2),(MOVE,2)]
m.key_up("E"); run(m,.4); c=[x for x in e if x[2]>10]; assert [x[1] for x in c]==[DOWN,UP] and c[0][3]==.931 and .0399<=c[1][0]-c[0][0]<.0481,c   # the crouch tap comes after the gap, one press
m.key_up("E"); run(m,.05); g=[x for x in e if x[2]==4]
m,e=make(buttons=B2); m.key_down("E",T[0]); run(m,2); assert [x[1] for x in e if x[2]==4]==[DOWN]; m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
Mapper.DEAD_ZONE=REAL; SNAP=Mapper.SNAP; Mapper.SNAP=9
for dx,dy in ((.01,0),(-.01,0),(0,.01),(0,-.01),(.0003,0),(.01,.01)):
    m,e=make(); m.mouse_move(dx,dy); run(m,.06); a=[x for x in e if x[2]==2]; assert [x[1] for x in a]==[DOWN,MOVE,MOVE] and a[2][0]-a[1][0]<=.0041 and abs(math.hypot(a[1][3]-a[0][3],(a[1][4]-a[0][4])/2.18)-REAL)<1e-9
    ex,ey=(a[2][3]-a[0][3])-dx*.5,((a[2][4]-a[0][4])-dy*.42*2.18)/2.18; assert abs((ex*ex+ey*ey)**.5-REAL)<1e-9 and ex*dx>=0 and ey*dy>=0,(dx,dy,ex,ey)
    n=len(e); m.mouse_move(dx,dy); run(m,.05); assert abs(e[-1][3]-a[2][3]-dx*.5)<1e-9 and len(e)==n+1   # only once per finger
m,e=make(); m.key_down("Left click",T[0]); m.mouse_move(.01,0); run(m,.06); assert abs(e[-1][3]-.805)<1e-9   # not for fire
Mapper.SNAP=SNAP
rnd=random.Random(9)
for trial in range(60):
    m,e=make(buttons=B2)
    for _ in range(500):
        if rnd.random()<.05: k=rnd.choice(["Space","1","E","Left click","W"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        m.mouse_move(rnd.gauss(.002,.01),rnd.gauss(0,.005)); T[0]+=.004; m.tick(T[0])
    m.release_all(); assert all(.5<x[3]<=.995 for x in e if x[2] in(2,4)) and sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# jump keeps the camera finger down; nothing moves during the tap and the next frame; nothing is lost. A gun still lifts it
Mapper.DEAD_ZONE=0.0; B3=[{**b,"keeps_camera":b["name"]=="Jump"} for b in B2]
m,e=make(buttons=B3); m.mouse_move(.02,0); run(m,.1); e.clear(); at=T[0]; m.key_down("Space",T[0])
for _ in range(40): m.mouse_move(.001,0); run(m,.004)
assert not any(x[2]==2 and x[1]!=MOVE for x in e); mv=[x for x in e if x[2]==2]; assert mv[0][0]-at>=.0599 and abs(mv[-1][3]-(.54+.03))<1e-9,(mv[0][0]-at,mv[-1])
m.key_down("1",T[0]); assert any(x[2]==2 and x[1]==UP for x in e)

# after a jump the saved movement comes out smoothly, live movement passes at once, and all of it arrives
for speed in (.002,.006,.02):
    for keys in (("Space",),("Space","Left click")):
        m,e=make(buttons=B3,look=dict(x=.6,y=.5)); "Left click" in keys and m.key_down("Left click",T[0]); m.mouse_move(.01,0); run(m,.15); m.mouse_move(.001,0); run(m,.2); e.clear(); x0=m.aim["x"]; at=T[0]; m.key_down("Space",T[0]); fed=0
        for i in range(60):
            if i<15: m.mouse_move(speed,0); fed+=speed*.5
            run(m,.004)
        run(m,.2); mv=[x for x in e if x[2] in(2,4) and x[1]==MOVE]; steps=[b[3]-a for a,b in zip([x0]+[x[3] for x in mv],mv)]
        if fed<.15: assert abs(sum(steps)-fed)<1e-9 and max(steps)<max(Mapper.SNAP,fed*.16) and min(steps)>=0 and mv[-1][0]-at<.2,(speed,keys,max(steps),fed,mv[-1][0]-at)
m,e=make(); m.mouse_move(.01,0); run(m,.15); [(m.mouse_move(.001,0),run(m,.004)) for _ in range(9)]; assert m.pending==[0,0]==m.backlog   # nothing waits in normal aiming
m.mouse_move(.2,0); run(m,.004); assert m.backlog==[0,0]   # a flick without a pause is never slowed
m.waited=True; m.mouse_move(.05,0); run(m,.004); m.release_mouse(); assert m.pending==[0,0]==m.backlog and not m.waited
# your layout: Shift leaves the camera finger alone
L=json.load(open(sys.argv[1]+"/layouts/free-fire.json",encoding="utf-8")); m,e=make(**L); m.mouse_move(.02,0); run(m,.1); e.clear(); m.key_down("Shift",T[0])
for _ in range(30): m.mouse_move(.001,0); run(m,.004)
m.key_up("Shift"); run(m,.05); mv=[x for x in e if x[2]==2]; assert len(mv)>=30 and all(x[1]==MOVE for x in mv),mv

# a held fire restarts with two game frames between up and down, whatever else is pressed, and the gun's finger always comes back
rnd=random.Random(5)
for trial in range(60):
    m,e=make(buttons=B3); m.key_down("Left click",T[0]); restarts=0
    for i in range(400):
        if rnd.random()<.03: k=rnd.choice(["Space","W","1"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        m.mouse_move(rnd.gauss(.008,.01),rnd.gauss(-.004,.005)); T[0]+=.004; m.tick(T[0])
    f=[x for x in e if x[2]==4 and x[1]!=MOVE]
    for a,b in zip(f,f[1:]):
        if a[1]==UP: restarts+=1; assert b[1]==DOWN and .0355<=b[0]-a[0]<.1 and b[3:]==(.8,.7),(a,b)
    assert restarts and aims(e)<=1; run(m,.2); assert m.aim and m.aim["key"]=="Left click"
# constant speed: put the finger path into the game's own curve. Equal mouse steps turn equally, from the first to the last, both ways
Mapper.AUTO_RUN=RUN
Mapper.TURN,Mapper.STEADY=CURVE
SLOW=tuple(v*Mapper.AUTO_RUN for v in CURVE[0])
for keys,auto,c in (("",False,CURVE[0]),("W",False,CURVE[0]),("",True,SLOW),("W",True,CURVE[0])):
    for way in (1,-1):
        m,e=make(); m.auto_run=auto; [m.key_down(k,T[0]) for k in keys]; run(m,.1); m.mouse_move(.012*way,0); run(m,.3); x0=[x for x in e if x[2]==2 and x[1]==DOWN][0][3]
        turn=lambda x: math.copysign(c[0]*abs(x-x0)+c[1]*(x-x0)**2/2,x-x0); got=[]
        for i in range(60): u=m.aim["x"]; m.mouse_move(way*(.004 if i<40 else -.004),0); run(m,.008); got.append((turn(m.aim["x"])-turn(u))*way*(1 if i<40 else -1))
        assert sum(x[1]==DOWN for x in e if x[2]==2)==1 and max(got)-min(got)<1e-6 and abs(got[0]-.002*CURVE[1])<1e-6,(keys,way,got)
# W pressed in the middle of a drag: the finger itself never jumps
m,e=make(); m.mouse_move(.012,0); run(m,.1); [(m.mouse_move(.004,0),run(m,.004)) for _ in range(40)]; u=m.aim["x"]; m.key_down("W",T[0]); run(m,.1); assert m.aim["x"]==u
# nothing is lost with the curve on: turn asked for = turn given + what is still waiting
for trial in range(80):
    m,e=make(buttons=B3); fed=0; given=0; inner=None
    for _ in range(400): a=rnd.gauss(.002*(trial%3-1),.01); m.mouse_move(a,0); fed+=a*.5; T[0]+=.004; m.tick(T[0])
    run(m,.6); x0={}; pos={}; c=[v/CURVE[1] for v in CURVE[0]]; f=lambda p,x: math.copysign(c[0]*abs(x-x0[p])+c[1]*(x-x0[p])**2/2,x-x0[p]); nudge=0; first={}
    for _,a,p,x,y in e:
        if a==DOWN: x0[p]=pos[p]=x; first[p]=1
        elif a==MOVE:
            assert .52-1e-9<=x<=.985+1e-9
            given+=f(p,x)-f(p,pos[p])
            pos[p]=x
    assert abs(given-fed-m.back[0])<1e-6,(given,fed,m.back,nudge)
# auto-run: slow on the ground, full speed in the air after a jump, slow again after landing. The finger never jumps at a change
m,e=make(buttons=B3); m.auto_run=True; run(m,.1); share=lambda: m._curve()[0]*CURVE[1]/CURVE[0][0]; m.mouse_move(.012,0); run(m,.2); assert abs(share()-Mapper.AUTO_RUN)<1e-9
u=m.aim["x"]; m.key_down("Space",T[0]); run(m,.05); assert abs(share()-Mapper.AUTO_RUN)<1e-9; run(m,.3); assert abs(share()-Mapper.AIR)<1e-9; run(m,.7); assert abs(share()-Mapper.AUTO_RUN)<1e-9; m.auto_run=False; run(m,.1); assert share()==1 and m.aim["x"]==u
# at the edge the fire finger stays down for a little more movement, gives it back on the way back, and restarts for a lot more
Y=.42*2.18
m,e=make(); m.key_down("Left click",T[0]); run(m,.05); m.mouse_move(0,-(.69+.02)/Y); run(m,.3); assert [x[1] for x in e if x[1]!=MOVE]==[DOWN] and abs(m.aim["y"]-.01)<1e-9 and abs(m.pending[1]+.02)<1e-9
m.mouse_move(0,.05/Y); run(m,.1); assert abs(m.aim["y"]-.04)<1e-9 and m.pending==[0,0]
m.mouse_move(0,-.2/Y); run(m,.3); assert [x[1] for x in e if x[1]!=MOVE]==[DOWN,UP,DOWN] and abs(m.aim["y"]-(.69+.01-(.2-.03)))<.0101,m.aim
# short clicks from a mouse macro: the game gets a full click, then the weapon key, in the order they were pressed
Mapper.FIRE_TAP=TAP; K={.8:"F",.88:"1",.82:"1b",.9:"J"}
def seq(*steps,hold=.5,move=False):
    m,e=make(buttons=B3); m.mouse_move(.02,0); run(m,.3); e.clear(); t0=T[0]
    for wait,k,down in steps:
        run(m,wait); m.key_down(k,T[0]) if down else m.key_up(k)
        if move: m.mouse_move(.01,0)
    run(m,hold); return m,[(K[x[3]] if x[1]==DOWN else "up",round(x[0]-t0,3),x[2]) for x in e if x[1]==DOWN and x[3] in K and x[2]!=2 or x[1]==UP and x[2]!=2],e
C=((0,"Left click",1),(.004,"Left click",0))
for gap in (0,.004,.03):
    for move in (0,1):
        m,o,e=seq(*C,(gap,"1",1),(.01,"1",0),move=move); assert [x[0] for x in o]==["F","up","1","1b","up","up"],o; assert o[1][1]-o[0][1]>=.12 and .05<=o[2][1]-o[1][1]<.07 and not m.later and aims(e)<=1,o
m,o,e=seq(*C); assert [x[0] for x in o]==["F","up"] and abs(o[1][1]-o[0][1]-Mapper.FIRE_TAP)<.01,o
m,o,e=seq((0,"Left click",1),(.2,"Left click",0),(.004,"1",1),(.05,"1",0)); assert o[1][1]<=.209 and o[2][1]-o[1][1]<.009,o        # a normal click is not slowed
m,o,e=seq(*C,(.004,"1",1),(.004,"1",0),(.02,"Left click",1),(.004,"Left click",0),hold=.8); assert [x[0] for x in o]==["F","up","1","1b","up","up","F","up"],o   # click, 1, click
m,o,e=seq(*C,(.01,"Left click",1),(.6,"Left click",0)); assert [x[0] for x in o]==["F","up","F","up"] and o[2][1]-o[1][1]>=.0355 and o[3][1]-o[2][1]>.3,o    # click, then hold
m,o,e=seq((0,"Left click",1),(.2,"Left click",0),(.004,"Left click",1),(.2,"Left click",0)); assert [x[0] for x in o]==["F","up","F","up"] and o[2][1]-o[1][1]>=.0355,o
m,o,e=seq((0,"1",1),(.004,"1",0),*C,hold=.6); assert [x[0] for x in o if x[0]!="up"]==["1","1b","F"],o
rnd=random.Random(21)
for trial in range(300):
    m,e=make(buttons=B2 if trial%2 else B3)
    for _ in range(400):
        if rnd.random()<.12: k=rnd.choice(["Space","1","E","Left click","Left click","W"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        m.mouse_move(rnd.gauss(.002,.01),rnd.gauss(0,.005)); T[0]+=.004; m.tick(T[0])
    assert aims(e)<=1
    for k in list(m.held): m.key_up(k)
    run(m,1.5); assert not m.later and not (m.aim and m.aim["key"]) and not m.taps,(m.later,m.aim)
    m.release_all(); n=set()
    for x in e:
        if x[1]==DOWN: assert x[2] not in n; n.add(x[2])
        else: assert x[2] in n,x; x[1]==UP and n.discard(x[2])
    assert not n
# the look finger always lands on the far side of the turn, whatever buttons are on the screen, and never on a button
rnd=random.Random(3); worst=9; inner=0
for trial in range(4000):
    n=rnd.randint(1,32); b=[dict(key="F%d"%i,name="b",x=rnd.uniform(.5,.99),y=rnd.uniform(.05,.95)) for i in range(n)]; m,e=make(buttons=b)
    for way in (1,-1):
        s=m._far_start(.02*way)
        if s is None: inner+=1; continue
        gap=min(math.hypot((q["x"]-s["x"])*2.18,q["y"]-s["y"]) for q in b); worst=min(worst,gap); assert gap>=Mapper.LEAST_CLEAR and (s["x"]<=.585 if way>0 else s["x"]>=.91),(s,gap)
print("random layouts: no far place in",inner,"of 8000, least distance to a button",round(worst,3)); assert inner<40
# the look finger lands by itself after a shot, a weapon key or a pause at the edge, lies still, and the camera starts sooner
Mapper.READY_AHEAD=True; Mapper.DEAD_ZONE=REAL; Mapper.TURN,Mapper.STEADY=CURVE; Mapper.FIRE_TAP=TAP
look=lambda e:[(x[1],round(x[0],3)) for x in e if x[2]==2]
m,e=make(buttons=B3); run(m,1); assert not e                                                   # nothing before the mouse has moved
m.mouse_move(.02,0); run(m,.2); m.key_down("Left click",T[0]); run(m,.3); m.key_up("Left click"); e.clear(); run(m,.3); assert [x[0] for x in look(e)]==[DOWN],e   # after a shot, with a still mouse
t0=T[0]; m.mouse_move(.02,0); run(m,.1); q=look(e); assert q[1][0]==MOVE and q[1][1]-t0<=.0041 and .003<=q[2][1]-q[1][1]<=.0041,(t0,q)   # first step at once, the turn one game frame later
m.key_down("1",T[0]); m.key_up("1"); e.clear(); run(m,.3); assert [x[0] for x in look(e)]==[DOWN]
m.release_mouse(); e.clear(); run(m,1); assert not e                                           # unlocked: no finger of its own
m.mouse_move(.02,0); run(m,.2); m.key_down("E",T[0]); run(m,.2); assert m.aim["key"]=="E"; m.key_up("E"); run(m,.1); assert m.aim and not m.aim["key"]
m.key_down("Left click",T[0]); run(m,.2); m.key_down("G",T[0]); run(m,.1); m.key_up("Left click"); e.clear(); run(m,.3); assert not look(e),"a grenade is still held"; m.key_up("G"); run(m,.1); assert look(e)
m.release_all(); m,e=make(buttons=B3); m.mouse_move(.02,0); run(m,30); assert len([x for x in look(e) if x[0]==DOWN])<=2   # no endless landing while nobody plays
for trial in range(200):   # never two aiming fingers, nothing stuck, whatever is pressed
    m,e=make(buttons=B2 if trial%2 else B3)
    for _ in range(400):
        if rnd.random()<.1: k=rnd.choice(["Space","1","E","G","Left click","Left click","W","Shift"]); m.key_down(k,T[0]) if k not in m.held else m.key_up(k)
        if rnd.random()<.02: m.release_mouse()
        if rnd.random()<.5: m.mouse_move(rnd.gauss(.002,.01),rnd.gauss(0,.005))
        T[0]+=.004; m.tick(T[0])
    assert aims(e)<=1 and all(.5<x[3]<=.995 for x in e if x[2] in(2,4)); m.release_all(); assert sum(x[1]==DOWN for x in e)==sum(x[1]==UP for x in e)
# auto-run counts from the Run key itself, not from the late icon; a movement key ends it; the icon has the last word
m,e=make(buttons=B3); share=lambda: round(m._curve()[0]*CURVE[1]/CURVE[0][0],3); S=Mapper.AUTO_RUN
m.mouse_move(.02,0); run(m,.1); assert share()==1; m.key_down("Shift",T[0]); run(m,.004); assert share()==S; run(m,.1); m.auto_run=True; m.key_up("Shift"); run(m,.5); assert share()==S
m.key_down("W",T[0]); run(m,.02); assert share()==1; m.key_up("W"); run(m,.02); assert share()==1; m.auto_run=False; run(m,.5); assert share()==1
m.key_down("Shift",T[0]); run(m,.1); assert share()==S; run(m,.2); assert share()==1                 # the icon stayed white: no auto-run
m.key_up("Shift"); m.key_down("W",T[0]); m.key_down("Shift",T[0]); run(m,.05); assert share()==1     # running with W is not auto-run
m.key_up("W"); m.key_up("Shift"); m.auto_run=True; run(m,.3); m.key_down("Shift",T[0]); run(m,.05); assert share()==S   # already running: the icon decides
print("all logic ok")
