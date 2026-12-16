import sys,math; sys.path.insert(0,sys.argv[1])
from touch import *
for lab,look in (("look .55,.40",(.55,.40)),("look .845,.50",(.845,.50)),("look .71,.60",(.71,.60))):
    for name,v in (("right",lambda t:(2000,0)),("left",lambda t:(-2000,0)),("free",lambda t:(3500*math.sin(2.2*t)+1200*math.sin(5.1*t),900*math.sin(3.1*t)))):
        T=[1.0]; ev=[]; lay=dict(aspect=2.18,speed_x=.4,speed_y=.25,fire_x=.5,fire_y=.7,fire_drag=True,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=look[0],y=look[1]),buttons=[])
        m=Mapper(lambda *a: ev.append(a),lay,lambda:T[0]); left=0
        for i in range(3000): T[0]+=.004; x,y=v(i*.004); m.mouse_move(x*.004/1920,y*.004/1920); m.tick(T[0]); left+=bool(m.look and m.look["x"]<.5)
        print(f"  {lab} {name:6} restarts per 3 s {(sum(e[0]==DOWN for e in ev)-1)/4:.1f}   time in the left half {left/30:.0f}%")
