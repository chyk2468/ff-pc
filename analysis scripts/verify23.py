"""Is the minimap angle right? Compare with the sideways movement of the main picture, for both trackers."""
import sys,pickle,cv2,numpy as np
S=sys.argv[1]; n=sys.argv[2]; ff=S+"/hflow.pkl"
try: H=pickle.load(open(ff,"rb"))
except OSError:
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); H=[np.nan]; p=None
    while 1:
        ok,f=c.read()
        if not ok:break
        g=cv2.cvtColor(f[125:280,215:850],cv2.COLOR_BGR2GRAY)
        if p is not None:
            (sx,sy),r=cv2.phaseCorrelate(np.float32(p),np.float32(g),cv2.createHanningWindow(g.shape[::-1],cv2.CV_32F)); H.append(sx if r>.15 else np.nan)
        p=g
    H=np.array(H); pickle.dump(H,open(ff,"wb"))
for d in sys.argv[3:]:
    M=pickle.load(open(f"{S}/../{d}/mini_np.pkl","rb"))[n]; y=np.array([-v[0] if v else np.nan for _,v in M]); m=min(len(y),len(H)); y,h=y[:m],H[:m]; ok=~np.isnan(y)&~np.isnan(h)&(abs(h)>3)&(abs(h)<120); k=np.median(h[ok&(abs(y)>1)]/y[ok&(abs(y)>1)]); miss=ok&(abs(y)<.15*abs(h/k))&(abs(h/k)>1.5); print(d,"agreement",round(np.corrcoef(y[ok],h[ok])[0,1],3),"pictures where the view moved but the minimap angle did not:",miss.sum(),"of",ok.sum(),"px per degree",round(k,1))
