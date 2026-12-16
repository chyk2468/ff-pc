import pickle,sys,numpy as np,cv2
S=sys.argv[1]; fin,fr=pickle.load(open(S+"/fin.pkl","rb"))
for n in ("2026-12-16 13-10-55","2026-12-16 13-20-48","2026-12-16 05-28-49"):
    d=fr[n]; ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); h=set(); ch=[(-1,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=np.array([c[0] for c in ch]); cv_=[c[1] for c in ch]
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); p=None; G={0:[],1:[]}
    for i in range(min(len(ft),4000)):
        ok,f=c.read()
        if not ok:break
        g=cv2.cvtColor(f[120:290,420:860],cv2.COLOR_BGR2GRAY)
        if p is not None and fv[i]==fv[i] and 1.5<abs(fv[i])<8:
            q=cv2.goodFeaturesToTrack(p,120,.02,8)
            if q is not None and len(q)>20:
                r,s,_=cv2.calcOpticalFlowPyrLK(p,g,q,None,winSize=(31,31),maxLevel=4); v=(r-q)[s[:,0]==1][:,0,0] if s.any() else []
                mv=v[abs(v)>2] if len(v) else []
                if len(mv)>15:
                    t=ft[i]-L; a=cv_[np.searchsorted(ct,t)-1]; b=cv_[np.searchsorted(ct,t-.15)-1]
                    if a==b: G[int(a)].append(np.median(mv)/-fv[i])
        p=g
    print(n,{("moving" if k else "still"):(len(v),"view px per minimap degree",np.percentile(v,[25,50,75]).round(1)) for k,v in G.items() if v})
