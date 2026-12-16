import cv2,numpy as np,os,re,pickle
S=os.path.dirname(os.path.abspath(__file__)); data={n:(e,c) for n,e,c in pickle.load(open(S+"/hold.pkl","rb"))}
def ring(f):
    H,W=f.shape[:2]; x0,y0=int(W*.765),int(H*.575); r=f[y0:int(H*.80),x0:int(W*.865)]; hsv=cv2.cvtColor(r,cv2.COLOR_BGR2HSV); m=cv2.inRange(hsv,(15,90,110),(32,255,255))
    ys,xs=np.nonzero(m)
    if len(xs)<25: return None
    c=cv2.HoughCircles(cv2.GaussianBlur(m,(5,5),0),cv2.HOUGH_GRADIENT,2,200,param1=80,param2=12,minRadius=int(W*.016),maxRadius=int(W*.034))
    if c is None: return None
    x,y,q=c[0][0]; return ((x+x0)/W-.8141)*2772,((y+y0)/H-.6904)*1272,q/W*2772
for sess in ("2026-12-16 02-08-38","2026-12-16 02-10-21"):
    ev,cam=data[sess]; ct=np.array([a for a,_ in cam]); cv_=np.array([b for _,b in cam]); log=open(f"Test logs/{sess}/log.txt",encoding="utf-8").read(); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    c=cv2.VideoCapture(f"Test logs/{sess}/video.mp4"); R=[]; n=0
    while True:
        ok,f=c.read()
        if not ok: break
        v=ring(f); R.append((n/30+beg,v)); n+=1
    print(sess); a=None
    for t,k,x in ev:
        if k=="press" and x.startswith("Left"): a=t
        elif k=="release" and x=="Left click" and a and t-a>.35:
            p=[(tt-a,v) for tt,v in R if a+.05<tt<t]; g=[(u,v) for u,v in p if v]; s="  ".join(f"{u:.2f}:{v[0]:+.0f},{v[1]:+.0f}" for u,v in g[::max(1,len(g)//7)]); run=[]
            w=(ct>a+.1)&(ct<t); print(f"  {a:6.2f} still {100*(cv_[w]<.6).mean():3.0f}%  ring offset (phone px) {s}")
