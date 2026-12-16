"""How long is the camera blind after each key, and how much of the mouse movement falls into that time?  From movement.csv: no finger that can turn the camera."""
import csv,re,sys,collections,numpy as np
def load(n):
    R=[(float(a[0]),a[1],*map(float,a[2:])) for a in list(csv.reader(open(f"Test logs/{n}/movement.csv")))[1:]]; log=open(f"Test logs/{n}/log.txt",encoding="utf8").read().splitlines()
    return R,[(float(l[:9]),l.split()[1],l[20:].split(" ->")[0].strip()) for l in log if re.match(r"\s*[\d.]+  (press|release) ",l)]
for n in sys.argv[1:]:
    R,K=load(n); end=R[-1][0]; t=np.arange(0,end,.004); see=np.zeros(len(t),bool); cause=np.array([""]*len(t),object)
    # a finger can turn the camera from its 2nd step (look) or from 20 ms after landing (fire, wall) until it lifts; not during a tap on the right half and 20 ms after
    cur=None; taps=[]; down={}
    for r in R:
        if r[1]=="down":
            down[r[2]]=r
            if r[2] in(2,4): cur=[r[2],r[0],None,0]
        elif r[1]=="move" and cur and r[2]==cur[0]:
            cur[3]+=1
            if cur[2] is None and (cur[0]==4 or cur[3]==2): cur[2]=r[0]
        elif r[1]=="up":
            d=down.pop(r[2],None)
            if r[2] in(2,4) and cur and cur[0]==r[2]:
                if cur[2]: see[(t>=cur[2])&(t<r[0])]=True
                cur=None
            elif r[2]>=10 and d and d[3]>.5: taps.append((d[0],r[0]))
    for a,b in taps: see[(t>=a)&(t<b+.02)]=False
    mt=np.array([r[0] for r in R if r[1]=="mouse"]); mv=np.array([np.hypot(r[2],r[3]) for r in R if r[1]=="mouse"]); ix=np.clip((mt/.004).astype(int),0,len(t)-1); w=np.zeros(len(t)); np.add.at(w,ix,mv); moving=np.convolve(w,np.ones(13),"same")>6
    print(f"{n[11:]}: mouse moving {moving.sum()*.004:.1f} s of {end:.0f} s; camera blind during {100*(moving&~see).sum()/moving.sum():.0f}% of it, holding {100*w[~see].sum()/w.sum():.0f}% of all mouse movement")
    # each blind stretch: which key or event began it
    i=0; G=collections.defaultdict(list); press=[(a,x) for a,k,x in K if k=="press" and x not in "WASD"]; rel=[(a,"let go "+x) for a,k,x in K if k=="release" and x in("Left click","E","G")]
    while i<len(t):
        if see[i]: i+=1; continue
        j=i
        while j<len(t) and not see[j]: j+=1
        if moving[i:j].any():
            a=t[i]; b=t[min(j,len(t)-1)]; near=[x for u,x in press+rel if a-.03<u<b]; G[" + ".join(near) if len(near)>1 else near[0] if near else "finger restart"].append((1000*(j-i)*.004,w[i:j].sum()))
        i=j
    one=[k for k in G if "+" not in k]; 
    for k in sorted(one,key=lambda k:-len(G[k])): v=[a for a,_ in G[k] if a<600]; v and print(f"     {k:18} {len(v):3} times, blind {np.median(v):4.0f} ms (middle half {np.percentile(v,25):.0f}..{np.percentile(v,75):.0f})")
    many=[(k,a) for k in G if "+" in k for a,_ in G[k] if a<1500]; 
    if many: v=[a for _,a in many]; print(f"     SEVERAL KEYS AT ONCE {len(v):3} times, blind {np.median(v):4.0f} ms, longest {max(v):.0f} ms:",sorted(many,key=lambda z:-z[1])[:5])
