import pickle,sys,numpy as np,cv2,os
S=sys.argv[1]; PT=[(165,285),(170,295),(168,307),(165,313),(172,300)]
fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/new/fin.pkl","rb"))[1]}; I={}
for n in fr:
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); o=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        v=[f[y-1:y+2,x-1:x+2].reshape(-1,3).mean(0) for x,y in PT]; o.append(np.median([min(a[1],a[2])-a[0] for a in v]))
    I[n]=np.array(o); print(n[11:],"min(R,G)-B:",np.histogram(I[n],[-99,-20,-10,0,10,20,30,40,50,60,80,100,200])[0])
pickle.dump(I,open(S+"/icon2.pkl","wb"))
N,P=pickle.load(open(S+"/P13.pkl","rb")); W=2408; d=abs(P[:,3])/W; r=P[:,2]/np.where(P[:,1]==0,1,P[:,1])*W/(223+1650*d); r=np.where(P[:,0]==6,r/1.4,r)
Y=[];sp=[]
for p in P:
    n=N[int(p[0])]; D=fr[n]; L=np.median(D["lag"]); i=np.searchsorted(D["ft"],p[6]+.033+L); Y.append(np.median(I[n][max(0,i-1):i+2])); sp.append(min([p[6]+.033-a for a,w,x in D["keys"] if w=="press" and x=="Space" and a<=p[6]+.033] or [99]))
Y=np.array(Y); sp=np.array(sp); g=(abs(P[:,1])>15)&(abs(P[:,2])<90)&(d>.025)&((sp<.1)|(sp>.95))
for nm,m in(("keys up",P[:,4]==0),("WASD",P[:,4]==1)): print(nm,[f"{a}..{b}: {np.median(r[q]):.2f} ({q.sum()})" for a,b in((-99,0),(0,15),(15,30),(30,45),(45,60),(60,200)) for q in[g&m&(Y>=a)&(Y<b)] if q.sum()>5])
pickle.dump((Y,sp),open(S+"/Y.pkl","wb"))
