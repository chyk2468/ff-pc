"""Dead zone of a new look finger on the vivo, sideways and up/down, from every landing in all recordings."""
import pickle,sys,re,os,numpy as np,cv2
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); W,H=2408,1080
ff=S+"/vflow.pkl"
if not os.path.exists(ff):  # up/down view movement: only moving points count, so the HUD cannot hold it at zero
    V={}
    for n in fr:
        c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); p=None; o=[]; 
        while 1:
            ok,f=c.read()
            if not ok:break
            g=cv2.cvtColor(f[150:330,215:850],cv2.COLOR_BGR2GRAY); v=0.
            if p is not None:
                q=cv2.goodFeaturesToTrack(p,160,.01,7)
                if q is not None and len(q)>25:
                    r,s,_=cv2.calcOpticalFlowPyrLK(p,g,q,None,winSize=(25,25),maxLevel=4); b=(r-q)[s[:,0]==1][:,0]
                    mv=b[np.abs(b).max(1)>.35]; v=float(np.median(mv[:,1])) if len(mv)>max(12,.25*len(b)) else 0.
                else: v=np.nan
            o.append(v); p=g
        V[n]=np.array(o); print(n,flush=True)
    pickle.dump(V,open(ff,"wb"))
V=pickle.load(open(ff,"rb")); A=[]
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); ch_=np.cumsum(np.nan_to_num(fv)); cv_=np.cumsum(np.nan_to_num(V[n][:len(ft)])); hh=lambda t:np.interp(t+L,ft,ch_); vv=lambda t:np.interp(t+L,ft,cv_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>3:
                q=np.array([(z[0],(z[3]-cur[0][3])*W,(z[4]-cur[0][4])*H) for z in cur]); t0=q[0,0]; t1=min(q[-1,0],q[1,0]+.22); e=q[max(0,np.searchsorted(q[:,0],t1,"right")-1)]
                m=(q[1,0]+t1)/2; s=.44 if st(m) and not ch[np.searchsorted(ct,m)-1][1] and not any(.1<m-a<.9 for a in sp) else 1
                if t1-q[1,0]>.1: A.append((k,e[1],e[2],hh(t1+.03)-hh(t0),-(vv(t1+.03)-vv(t0)),s,q[1,1],q[1,2]))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
A=np.array(A); print(len(A),"landings"); F=lambda z:172*z/W+1025*(z/W)**2
rng=np.random.default_rng(1)
def fit(q,model,grid):
    best=None
    for D in grid:
        p=model(q,D); e=0; 
        for k in set(q[:,0]):
            z=q[:,0]==k; y=q[z,3] if model is hor else q[z,4]
            if z.sum()<4: continue
            c=(p[z]*y).sum()/max(1e-9,(p[z]**2).sum()); e+=np.minimum(abs(y-c*p[z]),12 if model is hor else 25).sum()
        if best is None or e<best[0]: best=(e,D)
    return best[1]
hor=lambda q,D: np.sign(q[:,1])*q[:,5]*np.maximum(0,F(abs(q[:,1]))-F(D)); ver=lambda q,D: -np.sign(q[:,2])*np.maximum(0,abs(q[:,2])-D)
for nm,q,mo in(("sideways",A[(abs(A[:,1])>2.5*abs(A[:,2]))&(abs(A[:,1])<260)&(abs(A[:,1])>30)],hor),("up/down",A[(abs(A[:,2])>2*abs(A[:,1]))&(abs(A[:,2])<300)&(abs(A[:,2])>25)],ver)):
    g=np.arange(0,100,2); b=[fit(q[rng.choice(len(q),len(q))],mo,g) for _ in range(60)]; print(nm,"landings",len(q),"dead zone",fit(q,mo,g),"px, 10-90%",np.percentile(b,[10,90]))
    c=1 if mo is hor else 2; o=3 if mo is hor else 4
    print("   finger px -> view:",[f"{lo}-{hi}: {np.median(np.sign(q[z,c])*q[z,o]*(1 if c==1 else -1)):.1f} ({z.sum()})" for lo,hi in((25,45),(45,55),(55,65),(65,80),(80,100),(100,130),(130,170),(170,220),(220,300)) for z in[(abs(q[:,c])>=lo)&(abs(q[:,c])<hi)] if z.sum()>3])
pickle.dump(A,open(S+"/dead.pkl","wb"))
