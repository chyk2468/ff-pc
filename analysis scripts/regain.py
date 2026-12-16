from lib import *
D=load("mini_new.pkl")+load("mini_old.pkl"); T={}
for d in D:
    G=.075*d["speed"]/.5; ev=d["E"]; down=set(); rel=None; look=None; i=0; kind=None; presslook=False
    for t in np.arange(0,len(d["m"])/HZ-.1,.03):
        while i<len(ev) and ev[i][0]<=t:
            a,k,x=ev[i]; key=x.split(" ->")[0].strip()
            if key in("Space","1","3","R","Left click","2","C","Z"):
                if k=="press": down.add(key); kind="gun/melee" if key in "123" or kind=="gun/melee" and len(down)>1 else "jump" if key=="Space" else "other"
                elif k=="release": down.discard(key); rel=a if not down else rel
            elif k=="camera": look=a if " down " in x else None
            i+=1
        if i<len(ev) and ev[i][0]<t+.03 and ev[i][1] in("press","release","camera"): continue
        if down or rel is None or look is None: continue
        a,b=int(t*HZ),int((t+.03)*HZ); e=d["m"][a:b].sum()*G; y=d["yaw"][b]-d["yaw"][a]
        if abs(e)<2: continue
        for lo,hi in((.02,.1),(.1,.2),(.2,.4),(.4,.8)):
            if lo<=t-rel<hi: r=T.setdefault((kind,"camera finger touched down again" if look>rel else "same finger still down",f"{lo*1000:.0f}-{hi*1000:.0f} ms"),[0,0,0,0]); r[0]+=y*np.sign(e); r[1]+=abs(e); r[2]+=1; r[3]+=abs(y)<.2*abs(e)
for q,r in sorted(T.items()):
    if r[2]>7 and q[0]!="other": print(f"{q[0]:10} {q[1]:34} {q[2]:11} after release  n={r[2]:4} received {100*r[0]/r[1]:4.0f}%  almost none {100*r[3]/r[2]:3.0f}%")
