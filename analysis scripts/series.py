import sys,cv2,numpy as np
def series(f):
    c=cv2.VideoCapture(f); prev=None; out=[]
    while True:
        ok,x=c.read()
        if not ok: return out
        t=c.get(cv2.CAP_PROP_POS_MSEC); g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY); H,W=g.shape
        g=np.float32(g[int(H*.06):int(H*.36),int(W*.30):int(W*.62)])
        if prev is not None: (dx,_),r=cv2.phaseCorrelate(prev,g,cv2.createHanningWindow(g.shape[::-1],cv2.CV_32F)); out.append((t,dx,r))
        prev=g
if __name__=="__main__":
    for f in sys.argv[1:]:
        s=series(f); i=next(i for i,x in enumerate(s) if abs(x[1])>3); print(f.split("/")[-1], "dt", np.round(np.diff([x[0] for x in s[i:i+60]])).astype(int).tolist()); print(" dx",[round(x[1]) for x in s[i:i+110]]); print(" conf",[round(x[2],1) for x in s[i:i+40]])
