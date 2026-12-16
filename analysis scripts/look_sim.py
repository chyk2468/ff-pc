import sys,math,random; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from touch import *
T=[1.0]
lay=dict(aspect=2.18,speed_x=.4,speed_y=.25,fire_x=.5,fire_y=.7,fire_drag=True,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.71,y=.60),buttons=[])
def sim(name,vel,secs=12):
    ev=[]; m=Mapper(lambda *a: ev.append((T[0],)+a),lay,lambda:T[0]); fed=[0,0]; stop=want=worst=cur=0
    for i in range(int(secs/.004)):
        T[0]+=.004; vx,vy=vel(i*.004); m.mouse_move(vx*.004/1920,vy*.004/1920); fed[0]+=vx*.004/1920*.4; fed[1]+=vy*.004/1920*.25*2.18
        n=len(ev); m.tick(T[0]); moving=abs(vx)+abs(vy)>50
        if moving:
            want+=1
            if not any(e[1]==MOVE for e in ev[n:]): stop+=1; cur+=1; worst=max(worst,cur)
            else: cur=0
    pos={}; got=[0,0]
    for _,a,p,x,y in ev:
        if a==MOVE: got[0]+=x-pos[p][0]; got[1]+=y-pos[p][1]
        if a!=UP: pos[p]=(x,y)
    assert all(abs(f-g-r)<1e-6 for f,g,r in zip(fed,got,m.pending)),(fed,got,m.pending)
    m.release_all(); assert sum(e[1]==DOWN for e in ev)==sum(e[1]==UP for e in ev)
    print(f"  {name:30} stopped {100*stop/want:4.1f}% of the time, longest stop {worst*4} ms")
sim("pan right, medium",lambda t:(2000,0)); sim("pan right, fast",lambda t:(5000,0)); sim("pan left, fast",lambda t:(-5000,0))
sim("freestyle swings",lambda t:(4500*math.sin(2.2*t)+1500*math.sin(5.1*t),1800*math.sin(3.1*t)))
Mapper.HANDOVER=False if len(sys.argv)>2 else getattr(Mapper,"HANDOVER",0)
sim("freestyle with short pauses",lambda t:(0,0) if t%0.9>0.8 else (4000*math.sin(1.7*t+1),1500*math.cos(2.9*t)))
