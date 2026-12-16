import sys; from lib import *
D=load("mini_new.pkl")+[d for d in load("mini_old.pkl") if d["name"]>"2026-12-16 02"]
def resp(trig,other=None,label="",cond=lambda d,t:True):
    B={}
    for d in D:
        G=.075*d["speed"]/.5
        for i,(t,k,x) in enumerate(d["E"]):
            if trig(k,x) and cond(d,t):
                for b in range(-2,8):
                    i0,i1=int((t+b*.05)*HZ),int((t+(b+1)*.05)*HZ)
                    if i0<0 or i1>=len(d["m"]): continue
                    e=d["m"][i0:i1].sum()*G; y=d["yaw"][i1]-d["yaw"][i0]
                    if abs(e)>3: q=B.setdefault(b,[0,0,0,0]); q[0]+=y*np.sign(e); q[1]+=abs(e); q[2]+=1; q[3]+=abs(y)<.2*abs(e)
    print(f"{label:34}"," ".join(f"{b*50:+4d}:{100*q[0]/q[1]:4.0f}%({100*q[3]/q[2]:2.0f})" for b,q in sorted(B.items())),"n",max(q[2] for q in B.values()))
print("turn received, % of intended, per 50 ms after the event (in brackets: share of moments with almost no turn)")
P=lambda key:(lambda k,x:k=="press" and x.split(" ->")[0]==key); U=lambda key:(lambda k,x:k=="release" and x==key)
for key in("Space","1","3","2","Shift","R","Left click","W","A","D"): resp(P(key),label="press "+key)
for key in("Space","1","3","Shift","Left click"): resp(U(key),label="release "+key)
resp(lambda k,x:k=="camera" and "no more" in x,label="restart (no room)"); resp(lambda k,x:k=="camera" and "down" in x,label="look finger down")
