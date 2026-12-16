import pickle,os,numpy as np
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; D=pickle.load(open(S+"/m2.pkl","rb")); K={"2026-12-16 02-40-20":355,"2026-12-16 02-42-23":295,"2026-12-16 02-49-06":378}
X=[];Y=[]; F=[]; H=[]
for n,ev,want,sent,yaw in D:
    k=K[n]; rows=[l.split(",") for l in (Path("Test logs")/n/"movement.csv").read_text().splitlines()[1:]]; pos={}; first={}; mv=[]; down={}
    for r in rows:
        t=float(r[0])
        if r[1]=="mouse": continue
        p,x=int(r[2]),float(r[3])
        if r[1]=="down": first[p]=t
        if r[1]=="move" and p in(2,4): mv.append([t,p,x-pos[p],t-first[p],None])
        if r[1]=="up" and p in(2,4):
            for q in reversed(mv):
                if q[1]!=p or q[0]<first[p]: break
                q[4]=t-q[0]
        pos[p]=x
    taps=[e[0] for e in ev if e[2]>10]; lifts=[e for e in ev if e[2]==2 and e[1]=="up"]
    for e in lifts:
        t=e[0]
        if any(abs(t-q)<.22 for q in taps) or any(q[2]==4 and abs(q[0]-t)<.22 for q in ev): continue
        a,b=t-.10,t+.16; w=[q for q in mv if a<=q[0]<b and q[1]==2]
        if not w or not(0<a and int(b*HZ)<len(yaw)): continue
        A=sum(q[2] for q in w if q[3]<.017); B=sum(q[2] for q in w if q[4] is not None and q[4]<.017 and q[3]>=.017); C=sum(q[2] for q in w)-A-B
        if abs(A+B+C)<.03: continue
        X.append((C,A,B)); Y.append((yaw[int(b*HZ)]-yaw[int(a*HZ)])/k)
    ups=[e for e in ev if e[2]==4 and e[1]=="up"]
    for e in ev:
        if e[2]==4 and e[1]=="down":
            u=next((q[0] for q in ups if q[0]>e[0]),None)
            if not u: continue
            w=[q for q in mv if q[1]==4 and e[0]<=q[0]<=u]; s=sum(q[2] for q in w); tr=sum(abs(q[2]) for q in w); y=(yaw[int(u*HZ)]-yaw[int(e[0]*HZ)])/k
            oth=[q for q in ev if q[2] not in(2,4) and e[0]-.3<q[0]<u and q[1]=="down"]
            H.append((n[11:],e[0],u-e[0],s,y,tr,sum(abs(np.diff(yaw[int(e[0]*HZ):int(u*HZ)]))) / k,["stick" if q[2]==1 else f"btn{q[3]:.2f}" for q in oth][:4]))
X=np.array(X);Y=np.array(Y); c,res,_,_=np.linalg.lstsq(X,Y,rcond=None); print(f"restarts n={len(Y)}: share of the turn that arrives: normal steps {c[0]:.2f}, steps within 17 ms after touching down {c[1]:.2f}, steps within 17 ms before lifting {c[2]:.2f};   fit r={np.corrcoef(X@c,Y)[0,1]:.2f}; mean |share| of motion in each: {np.abs(X).mean(0).round(3)}")
H=[h for h in H if h[2]>.15 and h[5]>.02]; print(f"fire holds with sideways aim: {len(H)}"); 
for h in H: print(f"  {h[0]} {h[1]:6.2f} {h[2]:4.2f}s  finger moved net {h[3]:+.3f} (path {h[5]:.3f})  camera net {h[4]:+.3f} (path {h[6]:.3f})  {h[7]}")
