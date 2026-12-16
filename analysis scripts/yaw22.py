"""Camera angle from the minimap, robust for very fast turns: each picture is matched with up to 8 earlier ones, and the surest one counts.
Writes the same file as mini_np.py, so the other scripts can use it."""
import cv2,numpy as np,sys,os,pickle
from pathlib import Path
S=sys.argv[1]; out={}; NA=720; a=np.linspace(0,2*np.pi,NA,endpoint=False)
CX,CY=127.0,77.0
def pol(f,r0,r1):  # colour rings outside everything that never turns: the "M" label, the arrow and the white view cone
    r=np.arange(r0,r1,1.5); p=cv2.remap(f,(CX+np.outer(r,np.cos(a))).astype(np.float32),(CY+np.outer(r,np.sin(a))).astype(np.float32),cv2.INTER_LINEAR); p=p.transpose(2,0,1).reshape(-1,NA).astype(np.float32)
    p=p-cv2.blur(p,(181,1)); p=p-p.mean(1,keepdims=True); p=np.clip(p,-2.5*p.std(),2.5*p.std()); return np.fft.rfft(p/(p.std()+1e-3),axis=1),p.size
def rot(A,B):
    c=np.fft.irfft((np.conj(A[0])*B[0]).sum(0),NA)/A[1]; i=int(c.argmax()); l,m,r=c[i-1],c[i],c[(i+1)%NA]; d=(l-r)/(2*(l-2*m+r)) if l-2*m+r else 0; s=np.delete(c,[(i+k)%NA for k in range(-24,25)]).max()
    return ((i+d+NA/2)%NA-NA/2)*360/NA,float(m),float(m-s)      # angle, match, how much better than the second best angle
for n in sys.argv[2:]:
    c=cv2.VideoCapture(str(Path("Test logs")/n/"video.mp4")); P=[]; Y=[0.]; Q=[1.]; R=[(0.,None)]; i=0; lost=0
    while 1:
        ok,f=c.read()
        if not ok:break
        P.append(pol(f[:165,:225].astype(np.float32),43,75))
        if i:
            best=None; guess=Y[-1]+(Y[-1]-Y[-2] if i>1 else 0)
            for j in range(1,min(9,i+1)):
                th,m,gap=rot(P[i-j],P[i]); sc=gap*Q[i-j]
                if best is None or sc>best[0]+.04*(j-1)**.5: best=(sc,Y[i-j]+th,m,gap,j)
            # an angle is only known up to a full turn: take the one nearest to where the last speed leads
            y=best[1]+360*round((guess-best[1])/360); good=best[3]>.06; lost+=not good; Y.append(y if good else Y[-1]); Q.append(min(1.,max(.2,best[3]*3)) if good else .05); R.append((i/30,(Y[-1]-Y[-2],best[2]) if good else None))
        i+=1; P=[p if k>=len(P)-9 else None for k,p in enumerate(P)]
    out[n]=R; print(n,len(R),"pictures, lost",lost)
pickle.dump(out,open(S+"/mini_np.pkl","wb"))
