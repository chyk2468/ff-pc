import pickle,sys,re,numpy as np
S=sys.argv[1]; n=sys.argv[2]; d=pickle.load(open(S+"/fin.pkl","rb"))[1][n]; ft,fv,R=d["ft"],d["fv"],d["R"]; L=np.median(d["lag"]); sx=float(re.search(r"speed_x ([\d.]+)",d["log"])[1])
cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); mt=np.array([r[0] for r in R if r[1]=="mouse"]); mx=np.cumsum([r[2]*sx/1920 for r in R if r[1]=="mouse"]); mc=lambda t:np.interp(t,mt,mx)
log=d["log"].splitlines(); why={}
for l in log:
    if "look finger up" in l or "fire finger up" in l: last=(float(l[:9]),l.split(": ")[-1][:34])
    if "look finger down" in l: why[round(float(l[:9]),2)]=(last if 'last' in globals() else (0,"start"),l[-11:].strip())
land=[r for r in R if r[1]=="down" and r[2]==2]; end={}
for r in land: end[r[0]]=min([x[0] for x in R if x[1]=="up" and x[2]==2 and x[0]>r[0]] or [1e9])
print("landing | lifted before because | where | first move after ms | deg of turn asked / received in 0-0.1, 0.1-0.2, 0.2-0.4 s after landing (330 deg per width)")
tot={}
for r in land:
    t=r[0]; mv=[x for x in R if x[1]=="move" and x[2]==2 and t<x[0]<end[t]]; K=330
    w=why.get(round(t,2)) or why.get(round(t-.01,2)) or ((0,"?"),"?"); (tu,y),at=w
    seg=[(a,b) for a,b in((-.08,0),(0,.1),(.1,.2),(.2,.4))]; q=[(K*(mc(t+b)-mc(t+a)),cu(t+b)-cu(t+a)) for a,b in seg]
    if abs(K*(mc(t+.4)-mc(t-.08)))<6: continue
    e=sum(a for a,_ in q); g=sum(b for _,b in q); tot.setdefault(y,[]).append((e,g,r[3]))
    print(f"{t:6.2f} gap {1000*(t-tu):5.0f} {y:34} {at:11} first {1000*(mv[0][0]-t) if mv else -1:4.0f} second {1000*(mv[1][0]-t) if len(mv)>1 else -1:4.0f} life {end[t]-t:5.2f} |"," ".join(f"{a:+5.0f}/{b:+4.0f}" for a,b in q),f"| sum {e:+.0f} got {g:+.0f}")
for y,v in tot.items(): v=np.array(v); print(f"{y:36} n={len(v)} received {100*(v[:,0]*v[:,1]).sum()/(v[:,0]**2).sum():.0f}% of the turn asked around the landing")
