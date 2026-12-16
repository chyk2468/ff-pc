"""Camera turn per finger travel: per finger and gap before it, per speed, per path length, per state."""
import csv,pickle,sys,os,re,numpy as np
S=sys.argv[1]; D=pickle.load(open(S+"/mini_np.pkl","rb")); W=2408
fin=[];fr={}
for n,M in D.items():
    p=f"Test logs/{n}/"; log=open(p+"log.txt",encoding="utf8").read(); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    ft=np.array([t+beg for t,_ in M]); fv=np.array([-v[0] if v else np.nan for _,v in M])
    R=[(float(a[0]),a[1],*map(float,a[2:])) for a in list(csv.reader(open(p+"movement.csv")))[1:]]
    held=set(); E=[]; keys=[(float(l[:9]),l.split()[1],l[20:].split(" ->")[0].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  (press|release) ",l)]
    st=[];F=[];cur=None;lastup=-9;pos=None
    for r in R:
        if r[1]=="down" and r[2] in(2,4): cur=dict(n=n,id=r[2],t0=r[0],gap=r[0]-lastup,st=[]); pos=r[3]; F.append(cur)
        elif r[1]=="move" and r[2] in(2,4) and cur: cur["st"].append((r[0],(r[3]-pos)*W)); st.append((r[0],(r[3]-pos)*W)); pos=r[3]
        elif r[1]=="up" and r[2] in(2,4) and cur: cur["t1"]=r[0]; lastup=r[0]
    st=np.array(st); C=np.concatenate([[0],np.cumsum(st[:,1])]); cum=lambda t:C[np.searchsorted(st[:,0],t)]
    tv=np.concatenate([[0],np.cumsum(np.nan_to_num(fv))]); ok=~np.isnan(fv); lags=np.arange(-1,1,.01); T=np.arange(5,ft[-1]-5,5.); LG=[]
    X=np.array([cum(ft-l)-cum(ft-l-1/30) for l in lags]); Y=np.clip(np.nan_to_num(fv),-30,30); X=np.clip(X,-250,250)
    for c in T:
        w=abs(ft-c)<15; LG.append([ (X[i][w]*Y[w]).sum()/np.sqrt((X[i][w]**2).sum()*(Y[w]**2).sum()+1e-9) for i in range(len(lags))])
    LG=np.array(LG); best=lags[LG.argmax(1)]; qual=LG.max(1); good=qual>.45; lagat=lambda t: np.interp(t,T[good],best[good])
    turn=lambda a,b: np.interp(b+lagat(b),ft,tv[1:])-np.interp(a+lagat(a),ft,tv[1:])
    print(n,"lag over time",best[::6].round(2),"match",qual[::6].round(2))
    for f in F:
        if "t1" not in f or not f["st"]: continue
        s=f["st"]; f["dx"]=sum(x[1] for x in s); f["turn"]=turn(s[0][0]-.01,f["t1"]+.015); f["abs"]=sum(abs(x[1]) for x in s); fin.append(f)
    fr[n]=dict(ft=ft,fv=fv,lag=lagat(ft),R=R,keys=keys,log=log,F=F)
for who,i in(("look",2),("fire",4)):
    for nm,lo,hi in(("gap <15 ms",0,.015),("gap 15-60 ms",.015,.06),("gap >60 ms",.06,99)):
        for new in (0,1):
            q=[f for f in fin if f["id"]==i and lo<=f["gap"]<hi and abs(f["dx"])>200 and abs(f["dx"])>.8*f["abs"] and (f["n"]>"2026-12-16 13")==bool(new)]
            if len(q)<4: continue
            g=np.array([f["turn"]/f["dx"]*W for f in q]); print(who,nm,"NEW" if new else "old",len(q),"deg/width median",round(np.median(g)),"quartiles",np.percentile(g,[10,25,75,90]).round(),f"dead(<100): {100*(g<100).mean():.0f}%  backwards {100*(g<-20).mean():.0f}%")
pickle.dump((fin,fr),open(S+"/fin.pkl","wb"))
