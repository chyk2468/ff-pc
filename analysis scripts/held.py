from lib import *
import sys
D=load("mini_new.pkl")+load("mini_old.pkl"); A={}; SEQ={}; HOLD={}
def add(T,q,e,y):
    if abs(e)<2: return
    r=T.setdefault(q,[0,0,0,0]); r[0]+=y*np.sign(e); r[1]+=abs(e); r[2]+=1; r[3]+=abs(y)<.2*abs(e)
names={"Space":"jump","1":"gun 1","2":"gun 2","3":"melee","Shift":"sprint","R":"reload","Left click":"FIRE"}
for d in D:
    G=.075*d["speed"]/.5; down={}; look=None; last=0; ev=d["E"]; I=0; state=[]
    ts=np.arange(0,len(d["m"])/HZ-.1,.04); lookdown=None; i=0; fire=False
    for t in ts:
        while i<len(ev) and ev[i][0]<=t:
            a,k,x=ev[i]; key=x.split(" ->")[0].strip()
            if k=="press" and key in names: down[key]=a
            elif k=="press" and key in "WASD": down["move"]=a
            elif k=="release":
                if key in down: HOLD.setdefault(names[key],[]).append(a-down.pop(key))
                elif key in "WASD": down.pop("move",None)
            elif k=="camera": lookdown=a if " down " in x else None
            i+=1
        if i<len(ev) and ev[i][0]<t+.04 and ev[i][1] in("press","release","camera"): continue   # only clean 40 ms slices
        a,b=int(t*HZ),int((t+.04)*HZ); e=d["m"][a:b].sum()*G; y=d["yaw"][b]-d["yaw"][a]; s=sorted(down); ex=[k for k in s if k!="move"]
        if "Left click" in ex: continue
        add(A," + ".join(names.get(k,k) for k in s) or "nothing held",e,y)
        if len(ex)==1 and ex[0] in("Space","1","3","Shift") and lookdown: add(SEQ,(names[ex[0]],"look finger went down AFTER the button" if lookdown>down[ex[0]] else "look finger was down before"),e,y)
print("\nwhile held:")
for q,r in sorted(A.items(),key=lambda z:-z[1][2]):
    if r[2]>=12: print(f"  {q:28} n={r[2]:5} turn received {100*r[0]/r[1]:4.0f}%  almost none {100*r[3]/r[2]:3.0f}%")
print("\norder:"); [print(f"  {q[0]:7} {q[1]:40} n={r[2]:4} received {100*r[0]/r[1]:4.0f}%  almost none {100*r[3]/r[2]:3.0f}%") for q,r in sorted(SEQ.items())]
print("\nhow long keys are held (ms, median / 90%):",{k:(round(1000*np.median(v)),round(1000*np.percentile(v,90))) for k,v in HOLD.items()})
