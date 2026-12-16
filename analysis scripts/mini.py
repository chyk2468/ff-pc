# true camera yaw from the minimap: rotation between consecutive frames
import cv2,numpy as np,re,sys,os,pickle
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); out={}
def prep(f):
    H,W=f.shape[:2]; g=cv2.cvtColor(f[int(H*.002):int(H*.262),int(W*.046):int(W*.172)],cv2.COLOR_BGR2GRAY); h,w=g.shape
    s=cv2.resize(g,(w*2,h*2),interpolation=cv2.INTER_CUBIC); return s
for n in sys.argv[1:]:
    d=Path("Test logs")/n; c=cv2.VideoCapture(str(d/"video.mp4")); p=None; R=[]; i=0; orb=cv2.ORB_create(400,fastThreshold=5); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
    while True:
        ok,f=c.read()
        if not ok: break
        g=prep(f); m=np.full(g.shape,255,np.uint8); h,w=g.shape; cv2.circle(m,(int((.1075-.046)/.126*w),int((.1337-.002)/.26*h)),int(w*.17),0,-1); m[int(h*.93):]=0
        k,e=orb.detectAndCompute(g,m); q=(np.array([a.pt for a in k],np.float32) if k else None,e)
        a=None
        if p is not None and p[1] is not None and e is not None:
            mm=[x for x in bf.match(p[1],e) if x.distance<60]
            if len(mm)>=8:
                A=p[0][[x.queryIdx for x in mm]]; B=q[0][[x.trainIdx for x in mm]]; M,inl=cv2.estimateAffinePartial2D(A,B,ransacReprojThreshold=3)
                if M is not None and inl.sum()>=7 and .9<np.hypot(M[0,0],M[1,0])<1.1: a=(float(np.degrees(np.arctan2(M[1,0],M[0,0]))),int(inl.sum()),len(mm))
        R.append((i/30,a)); p=q; i+=1
    out[n]=R; print(n,len(R),"frames, angle read in",sum(a is not None for _,a in R)); cv2.imwrite(S+"/mini.png",g)
pickle.dump(out,open(S+"/mini.pkl","wb"))
