import sys,re,cv2,numpy as np,pickle,os
from pathlib import Path
from collections import defaultdict
S=os.path.dirname(os.path.abspath(__file__)); P=S+"/cam.pkl"
data=[]
for d in sys.argv[1:]:
    d=Path(d); log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    ev=[(float(l[:9]),l[11:20].strip(),l[20:]) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    c=cv2.VideoCapture(str(d/"video.mp4")); prev=None; cam=[]; n=0
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); H,W=g.shape; g=g[int(H*.12):int(H*.40),int(W*.22):int(W*.62)]
        if prev is not None: cam.append((n/30+beg,float(np.abs(g.astype(int)-prev.astype(int)).mean())))   # change between frames: robust on fast turns
        prev=g; n+=1
    data.append((d.name,ev,cam))
pickle.dump(data,open(P,"wb"))
