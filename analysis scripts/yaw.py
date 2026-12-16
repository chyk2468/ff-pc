import sys,re,cv2,numpy as np,pickle,os
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); orb=cv2.ORB_create(500,fastThreshold=10); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True); out=[]
for d in sys.argv[1:]:
    d=Path(d); log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    ev=[(float(l[:9]),l[11:20].strip(),l[20:]) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    c=cv2.VideoCapture(str(d/"video.mp4")); p=None; res=[]; n=0
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); H,W=g.shape; g=g[int(H*.05):int(H*.55),int(W*.20):int(W*.80)]
        mask=np.full(g.shape,255,np.uint8); h,w=g.shape; mask[:int(h*.45),int(w*.20):int(w*.62)]=0; mask[int(h*.3):,int(w*.20):int(w*.52)]=0  # damage board, character
        k,e=orb.detectAndCompute(g,mask); q=(np.array([a.pt for a in k]) if k else None,e)
        if p is not None and p[1] is not None and e is not None:
            m=bf.match(p[1],e); m=[x for x in m if x.distance<45]
            if len(m)>=8:
                v=np.array([q[0][x.trainIdx]-p[0][x.queryIdx] for x in m]); med=np.median(v,0); good=(np.abs(v-med).max(1)<14)
                moving=v[np.abs(v).max(1)>1.5]   # labels on the overlay never move; ignore them when the world does
                if len(moving)>=8: med=np.median(moving,0); good=(np.abs(moving-med).max(1)<14)
                if good.mean()>.35 and good.sum()>=6: res.append((n/30+beg,*med))
        p=q; n+=1
    out.append((d.name,ev,res)); print(d.name,n,len(res),flush=True)
pickle.dump(out,open(S+"/yaw.pkl","wb"))
