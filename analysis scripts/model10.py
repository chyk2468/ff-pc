"""Replays a logged mouse path through a version of the app into a model of the game measured on 16 Dec 2026 (OnePlus)."""
import sys,math,json,random; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from touch import *
W,H=2772,1272; L=json.load(open(sys.argv[1]+"/layouts/free-fire.json")); L["aspect"]=W/H
def play(moves,fire=False,sx=None,sy=None):
    """moves: (dx,dy) in mouse px per 4 ms; returns the camera turn over time, with the game's 24-30 / 16-24 px threshold."""
    T=1.0; cur={}; st={}; cam=[0,0]; out=[]
    def send(a,p,x,y):
        if a==DOWN: cur[p]=[x*W,y*H]
        elif a==MOVE and p in cur: cur[p]=[x*W,y*H]
        elif a==UP: cur.pop(p,None); st.pop(p,None)
    m=Mapper(send,L); m.trial=False; fire and m.key_down("Left click",T); nf=T
    for dx,dy in moves:
        T+=.004; m.mouse_move(dx/1920,dy/1920); m.tick(T)
        if T>=nf:  # a 60 Hz game frame
            nf+=1/60
            for p,(x,y) in cur.items():
                if p not in(2,4): continue
                if p not in st: st[p]=dict(o=(x,y),l=(x,y),on=False); continue
                s=st[p]
                if not s["on"] and math.hypot((x-s["o"][0])/27,(y-s["o"][1])/20)<1: s["l"]=(x,y); continue
                s["on"]=True; cam[0]+=x-s["l"][0]; cam[1]+=y-s["l"][1]; s["l"]=(x,y)
        out.append(tuple(cam))
    return out
name=sys.argv[2]; n=100
for label,fire in (("look",False),("firing",True)):
    for what,u in (("sideways",(1,0)),("up",(0,-1))):
        row=[]
        for px in (6,15,30,60,150,400):  # a mouse move of this many pixels within 0.4 s
            o=play([(u[0]*px/n,u[1]*px/n)]*n+[(0,0)]*40,fire)[-1]; row.append(f"{px}->{abs(o[0])+abs(o[1]):.0f}")
        print(f"{name:7}{label:7}{what:9}","  ".join(row))
