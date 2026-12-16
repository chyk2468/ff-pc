import cv2,numpy as np,sys,os,pickle
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); out={}; NA=720
def pol(f,cx,cy,r0,r1):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32); a=np.linspace(0,2*np.pi,NA,endpoint=False); r=np.arange(r0,r1,1.5)
    mx=(cx+np.outer(r,np.cos(a))).astype(np.float32); my=(cy+np.outer(r,np.sin(a))).astype(np.float32); p=cv2.remap(g,mx,my,cv2.INTER_LINEAR); p=p-cv2.blur(p,(91,1)); return p/(p.std()+1e-3)
def rot(a,b):  # circular shift of b against a along the angle axis
    c=np.fft.irfft((np.conj(np.fft.rfft(a,axis=1))*np.fft.rfft(b,axis=1)).sum(0),NA)/a.size; i=int(c.argmax()); l,m,r=c[i-1],c[i],c[(i+1)%NA]; d=(l-r)/(2*(l-2*m+r)) if l-2*m+r else 0
    return ((i+d+NA/2)%NA-NA/2)*360/NA,float(c[i])
for n in sys.argv[1:]:
    c=cv2.VideoCapture(str(Path("Test logs")/n/"video.mp4")); p=None; R=[]; i=0; W=c.get(3); H=c.get(4)
    while True:
        ok,f=c.read()
        if not ok: break
        cx,cy=(123.8,139.4) if H>650 else (137.8,78.2); q=pol(f,cx,cy,28,74); R.append((i/30,rot(p,q) if p is not None else None)); p=q; i+=1
    out[n]=[(t,v if v and v[1]>.35 else None) for t,v in R]; v=[x for _,x in R if x]; print(n,len(R),"read",sum(x[1]>.35 for x in v),"median match",round(np.median([x[1] for x in v]),2),"turn/frame percentiles",np.percentile([abs(x[0]) for x in v],[50,80,90,97]).round(1))
pickle.dump(out,open(S+"/mini.pkl","wb"))
