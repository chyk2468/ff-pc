"""Reads the yellow Run icon (auto-run) from the videos, then the real turn curve for each true state."""
import pickle,sys,re,os,numpy as np,cv2
S=sys.argv[1]; fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/new/fin.pkl","rb"))[1]}; W=2408; f2=S+"/icon.pkl"
if not os.path.exists(f2):
    I={}
    for n in fr:
        c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); o=[]
        while 1:
            ok,f=c.read()
            if not ok:break
            q=f[278:324,160:206]; h=cv2.cvtColor(q,cv2.COLOR_BGR2HSV); o.append(float(((h[...,0]>18)&(h[...,0]<34)&(h[...,1]>110)&(h[...,2]>130)).mean()))
        I[n]=np.array(o)
    pickle.dump(I,open(f2,"wb"))
I=pickle.load(open(f2,"rb")); P=[]
for rn,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); ic=I[n][:len(ft)]
    print(n,"icon yellow share percentiles",np.percentile(ic,[5,25,50,75,95]).round(3))
    icm=lambda t: np.median(ic[max(0,np.searchsorted(ft,t+L)-3):np.searchsorted(ft,t+L)+4])
    h=set();ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=np.array([c[0] for c in ch]); cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>3:
                q=np.array([(z[0],(z[3]-cur[0][3])*W) for z in cur]); a=q[1,0]+.03; X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]
                while a+1/15<=q[-1,0]+.03:
                    b=a+1/15; P.append((rn,X(b)-X(a),cu(b)-cu(a),X((a+b)/2),ch[np.searchsorted(ct,a)-1][1],icm((a+b)/2),a)); a=b
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
P=np.array(P,float); pickle.dump((list(fr),P),open(S+"/P13.pkl","wb"))
g=(abs(P[:,1])>12)&(abs(P[:,2])<90)
for nm,s in(("icon off, keys up",(P[:,5]<.03)&(P[:,4]==0)),("icon off, WASD",(P[:,5]<.03)&(P[:,4]==1)),("icon YELLOW, keys up",(P[:,5]>.06)&(P[:,4]==0)),("icon YELLOW, WASD",(P[:,5]>.06)&(P[:,4]==1))):
    for who,k in(("old 6",P[:,0]<6),("new",P[:,0]==6)):
        m=g&s&k
        if m.sum()<8: continue
        print(f"{nm:22}{who:6}",[f"{lo}:{(P[q,1]*P[q,2]).sum()/(P[q,1]**2).sum()*W:.0f}({q.sum()})" for lo,hi in((0,50),(50,100),(100,200),(200,350),(350,550),(550,800),(800,1200)) for q in[m&(abs(P[:,3])>=lo)&(abs(P[:,3])<hi)] if q.sum()>5])
