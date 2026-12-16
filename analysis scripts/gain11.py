import pickle,sys,numpy as np,bisect
S=sys.argv[1]; fin,fr=pickle.load(open(S+"/fin.pkl","rb")); W=2408; rows=[]
for n,d in fr.items():
    ft,fv,lag=d["ft"],d["fv"],d["lag"]; 
    ev=d["keys"]; sh=[t for t,k,x in ev if k=="press" and x=="Shift"]; sp=[t for t,k,x in ev if k=="press" and x=="Space"]
    held=[];h=set()
    for t,k,x in ev: (h.add if k=="press" else h.discard)(x); held.append((t,frozenset(h)))
    ht=[t for t,_ in held]
    # running sprint: from Shift press until W/A/S/D all up
    sprint=[];on=False
    for t,hs in held:
        if any(abs(t-s)<1e-6 for s in sh) : on=True
        if not hs&set("WASD") and not any(0<=t-s<.5 for s in sh): on=False
        sprint.append(on)
    tv=np.concatenate([[0],np.cumsum(np.nan_to_num(fv))]); bad=np.concatenate([[0],np.cumsum(np.isnan(fv))])
    L=np.median(lag); cumt=lambda t: np.interp(t+L,ft,tv[1:]); badt=lambda t: np.interp(t+L,ft,bad[1:])
    for f in d["F"]:
        s=f["st"]
        if "t1" not in f or len(s)<3: continue
        t=np.array([x[0] for x in s]); c=np.cumsum([x[1] for x in s]); t0=t[0]
        a=t0-.001
        while a+.1<=f["t1"]:
            b=a+.1; i0,i1=np.searchsorted(t,[a,b]); ca=c[i0-1] if i0 else 0; cb=c[i1-1] if i1 else 0
            dx=cb-ca; 
            if abs(dx)>25 and badt(b)-badt(a)<.5:
                j=bisect.bisect(ht,a)-1; hs=held[j][1] if j>=0 else frozenset(); mv=bool(hs&set("WASD"))
                js=min([a-x for x in sp if x<=a+.05] or [9])
                rows.append((n,f["id"],dx,cumt(b)-cumt(a),a-t0,abs(ca),abs(cb),"jump" if js<.8 else "sprint" if j>=0 and sprint[j] and mv else "walk" if mv else "stand",np.sign(ca)==np.sign(dx) or ca==0))
            a=b
pickle.dump(rows,open(S+"/rows.pkl","wb"))
def show(t,q):
    if len(q)<8: return
    dx=np.array([r[2] for r in q]); y=np.array([r[3] for r in q]); g=y/dx*W; k=(dx*y).sum()/(dx**2).sum()*W
    print(f"   {t:26} n={len(q):4}  fit {k:4.0f}  median {np.median(g):4.0f}  middle half {np.percentile(g,25):4.0f}..{np.percentile(g,75):4.0f}")
for tag,sel in (("13h recordings",lambda r:r[0]>"2026-12-16 13"),("older",lambda r:r[0]<"2026-12-16 13")):
    A=[r for r in rows if sel(r)]
    for who,i in(("LOOK",2),("FIRE",4)):
        B=[r for r in A if r[1]==i]; print(tag,who); show("all",B)
        for lo,hi in((0,.05),(.05,.15),(.15,.3),(.3,.6),(.6,9)): show(f"age {lo}-{hi}s",[r for r in B if lo<=r[4]<hi])
        M=[r for r in B if r[4]>=.09]
        for lo,hi in((25,50),(50,100),(100,200),(200,400),(400,700),(700,3000)): show(f"speed {lo*10}-{hi*10} px/s",[r for r in M if lo<=abs(r[2])<hi])
        for lo,hi in((0,100),(100,200),(200,400),(400,700),(700,1200)): show(f"already moved {lo}-{hi}px",[r for r in M if lo<=r[5]<hi and 50<abs(r[2])<300])
        for m in("stand","walk","sprint","jump"): show(m,[r for r in M if r[7]==m and 25<abs(r[2])<400])
        show("same way as before",[r for r in M if r[8]]); show("turned back",[r for r in M if not r[8]])
