"""Is the game's turn curve right? Real turn / curve, by distance from the landing point, for settled fingers only."""
import pickle,sys,re,numpy as np,cv2,json
S=sys.argv[1]; sys.path.insert(0,"keymapper"); import runicon
A=pickle.load(open(S+"/fin.pkl","rb"))[1]; B=pickle.load(open(S+"/n16/fin.pkl","rb"))[1]; ON=pickle.load(open(S+"/on.pkl","rb"))
b=[x for x in json.load(open("keymapper/layouts/free-fire.json",encoding="utf8"))["buttons"] if x["name"]=="Run"][0]
n="2026-12-16 13-53-48"
if n not in ON:
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); o=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        f=cv2.cvtColor(f,cv2.COLOR_BGR2BGRA); o.append(runicon.is_on((0,0,1280,574),b,lambda x,y,w,h:f[y:y+h,x:x+w].tobytes()))
    ON[n]=np.array(o); pickle.dump(ON,open(S+"/on.pkl","wb"))
fr={**A,**B}; W=2408; Q=[]
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,np.searchsorted(ft,t+L))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4:
                q=np.array([(z[0],z[3]-cur[0][3]) for z in cur]); X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]; a=q[1,0]+.07
                while a+.05<=q[-1,0]:
                    e=a+.05; m=(a+e)/2; kd=ch[np.searchsorted(ct,m)-1][1]; air=any(.1<m-s<.9 for s in sp); slow=st(m) and not kd and not air
                    Q.append((k,X(e)-X(a),cu(e)-cu(a),abs(X(m)),slow,m-q[0,0])); a=e
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
Q=np.array(Q,float); Q=Q[(abs(Q[:,1])>.004)&(abs(Q[:,2])<70)]; pickle.dump((list(fr),Q),open(S+"/Q16.pkl","wb"))
g=np.where(Q[:,4]==1,.42,1)*(223+1650*Q[:,3]); e=Q[:,1]*g; y=Q[:,2]
scale={k:(e*y)[Q[:,0]==k].sum()/(e*e)[Q[:,0]==k].sum() for k in set(Q[:,0])}; print("recording scale",{list(fr)[int(k)][11:]:round(v,2) for k,v in scale.items()})
sc=np.array([scale[k] for k in Q[:,0]])
for nm,m in(("old six",Q[:,0]<6),("13-32 + 13-53",Q[:,0]>=6)):
    for s in(0,1):
        print(nm,"auto-run" if s else "normal",[f"{int(lo*W)}-{int(hi*W)}px {(e*sc*y)[z].sum()/((e*sc)**2)[z].sum():.2f}({z.sum()})" for lo,hi in((.02,.05),(.05,.08),(.08,.12),(.12,.17),(.17,.23),(.23,.3),(.3,.37),(.37,.47)) for z in[m&(Q[:,4]==s)&(Q[:,3]>=lo)&(Q[:,3]<hi)] if z.sum()>7])
# refit: a + b*d and with a power, each recording its own scale (repeated)
for trial in("a+b*d","a+b*d^1.5","a+b*d^2"):
    p={"a+b*d":1,"a+b*d^1.5":1.5,"a+b*d^2":2}[trial]; sc2=sc.copy()
    for _ in range(12):
        F=np.column_stack([Q[:,1],Q[:,1]*Q[:,3]**p])*(np.where(Q[:,4]==1,.42,1)*sc2)[:,None]; co,*_=np.linalg.lstsq(F,y,rcond=None); f=F@co/sc2
        for k in scale: z=Q[:,0]==k; sc2[z]=(f*y)[z].sum()/(f*f)[z].sum()
    r=y-f*sc2; print(trial,co.round(),"unexplained %.4f"%((r**2).sum()/(y**2).sum()))
r=y-e*sc; print("now in the app: unexplained %.4f"%((r**2).sum()/(y**2).sum()))
