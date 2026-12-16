import pickle,os,re,numpy as np
from collections import defaultdict
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/cam.pkl","rb"))
allc=np.array([b for _,_,c in data for _,b in c]); print("frame change percentiles",np.percentile(allc,[5,10,25,50,75,90]).round(2))
TH=.6
st=defaultdict(lambda:[0,0]); off=defaultdict(lambda:defaultdict(lambda:[0,0]))
for name,ev,cam in data:
    mouse=[(t,*map(int,re.findall(r"[+-]\d+",x)[:2])) for t,k,x in ev if k=="mouse"]
    mt=np.array([m[0] for m in mouse]); ms=np.array([abs(m[1])+abs(m[2]) for m in mouse]); mh=np.array([abs(m[1]) for m in mouse])
    trig=defaultdict(list); held=set(); spans=[]; prev=0
    for t,k,x in ev:
        key=x.split(" ->")[0].strip()
        if k in("press","release"):
            spans.append((prev,t,frozenset(held))); prev=t; (held.add if k=="press" else held.discard)(key)
            g="move" if key in "WASD" else key
            if g in("Space","move","Left click"): trig[k+" "+g].append(t)
        if k=="camera" and "starting again" in x: trig["restart"].append(t)
    spans.append((prev,1e9,frozenset(held)))
    rs=np.array(trig["restart"]+[-99]); 
    for t,c in cam:
        i=np.searchsorted(mt,t)
        if i>=len(mt) or mt[i]-t>.11 or mh[i]<60: continue   # mouse was clearly moving sideways at this frame
        h=next(s[2] for s in spans if s[0]<=t<s[1]); s="fire" if "Left click" in h else "Space held" if "Space" in h else "move" if h&set("WASD") else "nothing held"
        near=((t-rs>=0)&(t-rs<.1)).any()
        for q in (s,s+(" | just after restart" if near else " | no restart")): st[q][0]+=1; st[q][1]+=c<TH
        for kind,ts in trig.items():
            for u in ts:
                if -.15<=t-u<.45: b=int((t-u)//.05); off[kind][b][0]+=1; off[kind][b][1]+=c<TH
for s,(n,f) in sorted(st.items()): print(f"{s:38} {n:5} frames, frozen {100*f/n:4.1f}%")
for k,b in off.items(): print(f"{k:20}"," ".join(f"{i*50:+4d}:{100*b[i][1]/max(1,b[i][0]):3.0f}%" for i in range(-3,9)))
