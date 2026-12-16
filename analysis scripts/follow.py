# per fire hold: does the background really shift with the mouse (not just change)?
import cv2,re,numpy as np,os
from pathlib import Path
orb=cv2.ORB_create(700,fastThreshold=8); bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
def feats(f):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); H,W=g.shape; g=g[int(H*.04):int(H*.60),int(W*.19):int(W*.80)]; m=np.full(g.shape,255,np.uint8); h,w=g.shape
    m[int(h*.45):,int(w*.16):int(w*.50)]=0   # the character
    for cx,cy in ((.65,.466),(.582,.614),(.657,.36),(.71,.36),(.735,.15),(.745,.5)): cv2.circle(m,(int((cx-.19)*W),int((cy-.04)*H)),int(W*.022),0,-1)
    k,e=orb.detectAndCompute(g,m); return (np.array([i.pt for i in k]) if k else None),e
def shift(a,b):
    if a is None or a[1] is None or b[1] is None: return None
    m=[i for i in bf.match(a[1],b[1]) if i.distance<45]
    if len(m)<10: return None
    v=np.array([b[0][i.trainIdx]-a[0][i.queryIdx] for i in m]); best=max(v[::max(1,len(v)//60)],key=lambda c:(np.abs(v-c).max(1)<6).sum()); ok=np.abs(v-best).max(1)<6
    return np.median(v[ok],0) if ok.sum()>=8 and ok.mean()>.25 else None
for d in sorted(Path("Test logs").iterdir()):
    if d.name<"2026-12-16 02-08-38": continue
    log=(d/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1]); ev=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
    c=cv2.VideoCapture(str(d/"video.mp4")); prev=None; sh=[]; n=0
    while True:
        ok,f=c.read()
        if not ok: break
        q=feats(f); v=shift(prev,q); sh.append((n/30+beg,v)); prev=q; n+=1
    mouse=[(t,*map(int,re.findall(r"[+-]\d+",x)[:2])) for t,k,x in ev if k=="mouse" and "finger" in x]; held={}
    for i,(t,k,x) in enumerate(ev):
        key=x.split(" ->")[0].strip()
        if k=="press":
            held[key]=t
            if key=="Left click":
                e=next((a for a,b,y in ev[i:] if b=="release" and y=="Left click"),t)
                if e-t<.4: continue
                a0,b0=t+.12,e
                dx=sum(m[1] for m in mouse if a0<m[0]<=b0); tr=sum(abs(m[1])+abs(m[2]) for m in mouse if a0<m[0]<=b0)
                v=[s for tt,s in sh if a0<tt<=b0]; g=[s for s in v if s is not None]
                # time with movement keys or jump during the hold
                mv=0; jp=0; H=set(held)
                tt=t
                for a,b,y in ev[i:]:
                    if a>e: break
                    if H&set("WASD"): mv+=a-tt
                    tt=a; z=y.split(" ->")[0]
                    if b=="press": H.add(z)
                    if b=="release": H.discard(z)
                if H&set("WASD"): mv+=e-tt
                jp=any(b=="press" and y.startswith("Space") and t-.7<a<e for a,b,y in ev)
                moved=sum(abs(s[0])+abs(s[1]) for s in g); print(f"{d.name[11:]} {t:6.2f} {e-t:4.2f}s  mouse {tr:6}px  picture {moved:6.0f}px  ratio {moved/max(tr,1):.3f}  net mouse {dx:+6} net picture {-sum(s[0] for s in g):+6.0f}  running {100*mv/(e-t):3.0f}%  jump {'yes' if jp else 'no '}  read {len(g)}/{len(v)}")
        elif k=="release": held.pop(key,None)
