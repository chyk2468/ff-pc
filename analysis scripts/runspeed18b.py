import pickle,sys,numpy as np,cv2,collections
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); AM=pickle.load(open(S+"/ammo17.pkl","rb")); out=[]; U=3; R=58; K=12
yy,xx=np.mgrid[-R*U:R*U,-R*U:R*U]; rad=np.hypot(xx,yy)/U; mask=((rad>13)&(rad<50)).astype(np.uint8)*255
def patch(f): return cv2.warpAffine(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),np.float32([[U,0,(R-129.5)*U],[0,U,(R-77)*U]]),(2*R*U,2*R*U),flags=cv2.INTER_CUBIC)
for n,d in fr.items():
    ft,fv=d["ft"],np.nan_to_num(d["fv"]); L=np.median(d["lag"]); on=ON[n]; am=AM[n]; h=set(); H=[(-9,frozenset())]; jump=[];oth=[]
    for a,w,x in d["keys"]:
        if x in "WASD": (h.add if w=="press" else h.discard)(x); H.append((a,frozenset(h)))
        if x=="Space": jump.append(a)
        if x in("C","Z","Left click","Right click","E","H"): oth.append(a)
    ha=[a for a,_ in H]; jump=np.array(jump or [-9.]); oth=np.array(oth or [-9.]); c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); P=[]; i=-1
    while 1:
        ok,f=c.read(); i+=1
        if not ok or i>=min(len(ft),len(on))-1:break
        P.append(patch(f)); P=P[-K-1:]
        if len(P)<=K or i%4: continue
        t=ft[i]-L; t0=ft[i-K]-L; j=np.searchsorted(ha,t)-1; keys=H[j][1]
        if t-H[j][0]<K/30+.25 and keys: continue
        if np.any((jump>t0-1)&(jump<t)) or np.any((oth>t0-.6)&(oth<t)): continue
        auto=on[i-K-6:i+1].all(); no=not on[max(0,i-K-6):i+1].any(); th=fv[i-K+1:i+1].sum()
        if np.abs(fv[i-K+1:i+1]).sum()>60: continue
        st="auto-run" if auto and not keys else "W" if no and keys==frozenset("W") else "W+side" if no and len(keys)==2 and "W" in keys else "side/back" if no and keys and "W" not in keys else "standing" if no and not keys and t-H[j][0]>K/30+.4 else None
        if not st: continue
        best=None
        for s in (-1,1):  # the minimap picture turns against the camera; try both signs, the right one matches better
            M=cv2.getRotationMatrix2D((R*U,R*U),s*th,1); a=cv2.warpAffine(P[0],M,(2*R*U,2*R*U)); q=cv2.goodFeaturesToTrack(a,80,.02,9,mask=mask)
            if q is None or len(q)<12: continue
            r,ss,_=cv2.calcOpticalFlowPyrLK(a,P[-1],q,None,winSize=(41,41),maxLevel=3); v=(r-q)[ss[:,0]==1][:,0]/U
            if len(v)<10: continue
            m=np.median(v,0); good=(np.hypot(*(v-m).T)<.7).mean()
            if best is None or good>best[0]: best=(good,m)
        if best and best[0]>.6: out.append((n[11:16],st,"fists/knife" if np.median(am[i-5:i+1,0])>.75 else "gun",float(np.hypot(*best[1]))*30/K))
G=collections.defaultdict(list); A=collections.defaultdict(list)
for a,st,w,v in out: G[(a,w,st)].append(v); A[(w,st)].append(v)
for k in sorted(G):
    if len(G[k])>3 and k[2]!="standing": print(k,f"n={len(G[k]):3} px/s median {np.median(G[k]):.2f}, middle half {np.percentile(G[k],25):.2f}..{np.percentile(G[k],75):.2f}")
