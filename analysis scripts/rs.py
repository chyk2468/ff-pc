from lib import *
def run(D,label):
    rows=[]
    for d in D:
        G=.075*d["speed"]/.5; ev=d["E"]; down={}; R=[]; busy=[]
        for a,k,x in ev:
            key=x.split(" ->")[0].strip()
            if k=="press" and key not in "WASD" and key!="Shift": down[key]=a
            elif k=="release" and key in down: busy.append((down.pop(key)-.05,a+.05))
            elif k=="camera" and "no more" in x and "look" in x: R.append(a)
        R=np.array(R+[-9.]); t=0
        while t<len(d["m"])/HZ-.3:
            a,b=int(t*HZ),int((t+.15)*HZ); e=d["m"][a:b].sum()*G; tot=np.abs(d["m"][a:b]).sum()*G
            if tot>8 and abs(e)>.8*tot and not any(x<t+.15 and y>t for x,y in busy): rows.append((abs(e),(d["yaw"][b]-d["yaw"][a])*np.sign(e),((R>=t-.02)&(R<t+.13)).sum()))
            t+=.15
    r=np.array(rows); print(label)
    for lo,hi in((8,30),(30,60),(60,110),(110,300)):
        m=(r[:,0]>=lo)&(r[:,0]<hi); print(f"   flicks of {lo:3}-{hi:3} deg: "+"   ".join(f"{q} restarts: {100*r[m&z,1].sum()/r[m&z,0].sum():4.0f}% (n{(m&z).sum()})" for q,z in (("0",r[:,2]==0),("1",r[:,2]==1),("2+",r[:,2]>=2)) if (m&z).sum()>5))
O=load("mini_old.pkl"); N=load("mini_new.pkl")
run([d for d in O if d["name"]<"2026-12-16 02"],"old timing: up 16 ms, still 25 ms"); run(N+[d for d in O if d["name"]>"2026-12-16 02"],"new timing: up 8 ms, still 8 ms")
