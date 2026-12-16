"""Running speed: how fast the minimap slides past, with W held against the game's auto-run. Straight running only, by weapon in hand."""
import pickle,sys,numpy as np,cv2
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); AM=pickle.load(open(S+"/ammo17.pkl","rb")); out=[]
yy,xx=np.mgrid[0:110,0:110]; win=np.exp(-((xx-55)**2+(yy-55)**2)/(2*26**2)).astype(np.float32); hole=((xx-55)**2+(yy-55)**2>13**2)
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); on=ON[n]; am=AM[n]; h=set(); H=[(-9,frozenset())]; act=[]
    for a,w,x in d["keys"]:
        if x in "WASD": (h.add if w=="press" else h.discard)(x); H.append((a,frozenset(h)))
        if x in("Space","C","Z","Left click","Shift","Right click"): act.append(a)
    ha=[a for a,_ in H]; act=np.array(act or [-9]); c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); P=[]; i=0
    while 1:
        ok,f=c.read()
        if not ok:break
        g=cv2.cvtColor(f[22:132,74:184],cv2.COLOR_BGR2GRAY).astype(np.float32); P.append((g-g.mean())); 
        if len(P)>6: P.pop(0)
        if i>=len(ft)-1 or i>=len(on): break
        t=ft[i]-L
        if len(P)==6 and i%3==0:
            j=np.searchsorted(ha,t)-1; keys=H[j][1]; since=t-H[j][0]; j2=np.searchsorted(ha,t-.17)-1; same=H[j2][1]==keys; turn=np.nansum(np.abs(fv[i-4:i+1])); quiet=t-act[act<=t].max()>.9 if (act<=t).any() else True
            auto=bool(np.all(on[max(0,i-18):i+1])); noauto=not np.any(on[max(0,i-18):i+1])
            st="auto-run" if auto and not keys else "W held" if noauto and keys==frozenset("W") and since>.6 else "side or back" if noauto and keys and "W" not in keys and since>.6 else "W + side" if noauto and len(keys)==2 and "W" in keys and since>.6 else "standing" if noauto and not keys and since>.6 else None
            if st and turn<2.5 and quiet:
                (sx,sy),r=cv2.phaseCorrelate(P[0]*hole,P[5]*hole,win); v=np.hypot(sx,sy)*6
                if r>.12: out.append((n[11:16],st,"fists/knife" if np.median(am[max(0,i-3):i+1,0])>.75 else "gun",v,sy*6,r))
        i+=1
import collections; G=collections.defaultdict(list)
for o in out: G[(o[0],o[2],o[1])].append(o[3])
for k in sorted(G):
    if len(G[k])>=5: print(k,f"n={len(G[k])} minimap px per second: median {np.median(G[k]):.1f}, middle half {np.percentile(G[k],25):.1f}..{np.percentile(G[k],75):.1f}")
A=collections.defaultdict(list)
for o in out: A[(o[2],o[1])].append(o[3])
print(); [print("ALL",k,len(v),"median %.1f, middle half %.1f..%.1f"%(np.median(v),*np.percentile(v,[25,75]))) for k,v in sorted(A.items())]
pickle.dump(out,open(S+"/runspeed.pkl","wb"))
