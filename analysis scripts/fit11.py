import pickle,sys,numpy as np,cv2,os
S=sys.argv[1]; fin,fr=pickle.load(open(S+"/fin.pkl","rb")); W,H=2408,1080
ff=S+"/flow.pkl"
if not os.path.exists(ff):
    FL={}
    for n in fr:
        c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); p=None; o=[]
        while 1:
            ok,f=c.read()
            if not ok:break
            g=cv2.cvtColor(f[110:380,330:900],cv2.COLOR_BGR2GRAY); g=cv2.resize(g,None,fx=.5,fy=.5); v=np.nan
            if p is not None:
                q=cv2.goodFeaturesToTrack(p,150,.02,5)
                if q is not None and len(q)>25:
                    r,s,_=cv2.calcOpticalFlowPyrLK(p,g,q,None,winSize=(25,25),maxLevel=4); b=(r-q)[s[:,0]==1][:,0]
                    if len(b)>20: v=np.median(b[:,1])*2
            o.append(v); p=g
        FL[n]=np.array(o); print(n,len(o),flush=True)
    pickle.dump(FL,open(ff,"wb"))
FL=pickle.load(open(ff,"rb")); P=[]
for rn,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cum=lambda v:np.concatenate([[0],np.cumsum(np.nan_to_num(v))])[1:]
    tx,ty=cum(fv),cum(FL[n][:len(ft)]); cx=lambda t:np.interp(t+L,ft,tx); cy=lambda t:np.interp(t+L,ft,ty)
    h=set(); ch=[(-99,False)]
    for t,w,x in d["keys"]:
        was=bool(h)
        if x in"WASD": (h.add if w=="press" else h.discard)(x)
        if bool(h)!=was: ch.append((t,bool(h)))
    ct=np.array([c[0] for c in ch])
    cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>3:
                q=np.array([(z[0],(z[3]-cur[0][3])*W,(z[4]-cur[0][4])*H) for z in cur]); a=q[1,0]+.03
                while a+1/15<=q[-1,0]+.03:
                    b=a+1/15; X=lambda t,k:q[max(0,np.searchsorted(q[:,0],t)-1),k]; j=np.searchsorted(ct,a)-1
                    P.append((rn,X(b,1)-X(a,1),X(b,2)-X(a,2),cx(b)-cx(a),cy(b)-cy(a),X((a+b)/2,1),X((a+b)/2,2),ch[j][1],(a+b)/2-ct[j])); a=b
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
P=np.array(P,float); pickle.dump(P,open(S+"/P.pkl","wb"))
k=lambda m,i,o:(P[m,i]*P[m,o]).sum()/(P[m,i]**2).sum()
good=(abs(P[:,1])>12)&(abs(P[:,3])<90)
print("which distance counts for left/right: |x| or x and y together")
for nm,D in(("|x|",abs(P[:,5])),("hypot",np.hypot(P[:,5],P[:,6]))):
    A=np.column_stack([P[:,1],P[:,1]*D,P[:,1]*P[:,7],P[:,1]*D*P[:,7]])[good]; y=P[good,3]; c,res,*_=np.linalg.lstsq(A,y,rcond=None); print(nm,"r2",1-((y-A@c)**2).sum()/(y**2).sum(),"still %.0f + %.3f*d, moving %.0f + %.3f*d deg/width"%(c[0]*W,c[1]*W,(c[0]+c[2])*W,(c[1]+c[3])*W))
v=(abs(P[:,2])>12)&(abs(P[:,2])>abs(P[:,1])*.7)&(abs(P[:,4])<150)
print("up/down, view px per 100 finger px:")
for mv in(0,1): print("moving" if mv else "still",[f"{lo}:{-100*k(m,2,4):.0f}({m.sum()})" for lo,hi in((0,50),(50,100),(100,200),(200,350),(350,600)) for m in[v&(P[:,7]==mv)&(abs(P[:,6])>=lo)&(abs(P[:,6])<hi)] if m.sum()>7])
print("doubling after a key change: gain / still curve"); D=abs(P[:,5]); base=(c[0]+c[1]*np.hypot(P[:,5],P[:,6])); 
for mv in(1,0): print("pressed" if mv else "released",[f"{int(lo*1000)}ms:{(P[m,3]*P[m,1]*base[m]).sum()/((P[m,1]*base[m])**2).sum():.2f}({m.sum()})" for lo,hi in((-.0,.05),(.05,.1),(.1,.15),(.15,.2),(.2,.3),(.3,.5),(.5,1),(1,5)) for m in[good&(P[:,7]==mv)&(P[:,8]>=lo)&(P[:,8]<hi)] if m.sum()>5])
