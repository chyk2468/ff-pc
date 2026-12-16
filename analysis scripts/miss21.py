"""Lists every moment where the camera did not do what the mouse asked while only the look finger was used, with what happened just before."""
import pickle,sys,re,numpy as np
S=sys.argv[1]; n=sys.argv[2]; P=pickle.load(open(S+"/P17.pkl","rb")); d=pickle.load(open(S+"/fin.pkl","rb"))[1][n]; R,K=d["R"],d["keys"]; ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); sx=float(re.search(r"speed_x ([\d.]+)",d["log"])[1])
cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); mt=np.array([r[0] for r in R if r[1]=="mouse"]); mx=np.cumsum([r[2]*sx/1920 for r in R if r[1]=="mouse"]); mc=lambda t:np.interp(t,mt,mx); G=float(sys.argv[3]) if len(sys.argv)>3 else 330
ev=[(r[0],r[1],r[2],r[3],r[4]) for r in R if r[1] in("down","up")]; fire=[]; a=None
for e in ev:
    if e[2]==4: 
        if e[1]=="down": a=e[0]
        elif a: fire.append((a,e[0])); a=None
isfire=lambda t:any(x-.02<=t<=y+.02 for x,y in fire)
# slide a 0.3 s window; a miss = at least 12 degrees asked or got, and more than 45% (and 9 degrees) off, also after allowing 0.12 s of catching up
W=.3; T=np.arange(.3,ft[-1]-.6,.05); bad=[]
for t in T:
    if isfire(t) or isfire(t+W) or isfire(t+W/2): continue
    ask=G*(mc(t+W)-mc(t)); opts=[cu(t+W+s)-cu(t+e) for e in(0,.06,.12) for s in(0,.06,.12)]; best=min(opts,key=lambda g:abs(g-ask)); 
    if max(abs(ask),abs(best))>12 and abs(best-ask)>max(9,.45*abs(ask)): bad.append((t,ask,best))
ev2=[]; 
for b in bad:
    if ev2 and b[0]-ev2[-1][-1][0]<.2: ev2[-1].append(b)
    else: ev2.append([b])
tot=sum(1 for t in T if not isfire(t+W/2) and abs(G*(mc(t+W)-mc(t)))>12); print(f"windows with real turning: {tot}, missed: {len(bad)} in {len(ev2)} moments")
for g in ev2:
    w=max(g,key=lambda b:abs(b[1]-b[2])); t=w[0]; near=[f"{x[0]-t:+.2f}{'+' if x[1]=='press' else '-'}{x[2].replace('Left click','FIRE')}" for x in K if t-.5<x[0]<t+W]; fin=[f"{x[0]-t:+.2f}{'DN' if x[1]=='down' else 'UP'}{'look' if x[2]==2 else 'fire' if x[2]==4 else 'stick' if x[2]==1 else 'btn'}@{x[3]:.2f},{x[4]:.2f}" for x in ev if t-.25<x[0]<t+W and x[2]!=1]
    print(f"{t:6.2f} for {g[-1][0]-g[0][0]+W:.2f}s asked {w[1]:+5.0f} got {w[2]:+5.0f} | keys {' '.join(near)[:110]} | {' '.join(fin)[:200]}")
pickle.dump([max(g,key=lambda b:abs(b[1]-b[2])) for g in ev2],open(S+"/miss.pkl","wb"))
