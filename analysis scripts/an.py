"""Background shift per frame near the screen centre (median of tracked points), plus minimap turn. usage: an.py out"""
import sys,json,cv2,numpy as np
out=sys.argv[1]; log=json.load(open(out+".json")); c=cv2.VideoCapture(out+".mkv"); T=[];D=[];prev=None
def mask(g):
    H,W=g.shape; m=np.zeros_like(g)
    for x0,x1,y0,y1 in ((.20,.37,.31,.80),(.52,.64,.33,.82),(.64,.73,.40,.60),(.37,.46,.31,.42),(.50,.58,.30,.5)): m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
    return m
def flow(a,b):
    q=cv2.goodFeaturesToTrack(a,400,.005,6,mask=mask(a))
    if q is None: return None
    r,st,_=cv2.calcOpticalFlowPyrLK(a,b,q,None,winSize=(31,31),maxLevel=4); back,st2,_=cv2.calcOpticalFlowPyrLK(b,a,r,None,winSize=(31,31),maxLevel=4)
    ok=(st[:,0]&st2[:,0]==1)&(np.abs(back-q).max((1,2))<.6); d=(r-q)[ok,0]
    return (*np.median(d,0),len(d)) if len(d)>12 else None
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); T.append(c.get(cv2.CAP_PROP_POS_MSEC)/1000)
    D.append(flow(prev,g) if prev is not None else (0,0,0)); prev=g
T=np.array(T); A=np.array([d[:2] if d else (np.nan,np.nan) for d in D]); print("frames",len(T),"unread",int(np.isnan(A[:,0]).sum()),"size",g.shape)
B=np.nan_to_num(A); P=np.cumsum(B,0)
# finger path over the video times, then the clock offset with the best match of speeds
tl=np.array([l[0] for l in log]); n=np.array([l[1] for l in log])
v=[(l[0],abs(l[3]-k[3])+abs(l[4]-k[4])) for k,l in zip(log,log[1:]) if l[1]==k[1] and l[2]=="move"]; vt=np.array([x[0] for x in v]); vs=np.array([x[1] for x in v])
S=np.abs(B).sum(1); best=max((sum(min(10,S[np.searchsorted(T,vt+o).clip(0,len(T)-1)]).real if 0 else np.minimum(S[(np.searchsorted(T,vt+o)).clip(0,len(T)-1)],10)),o) for o in np.arange(1.5,2.1,.01)); o=best[1]; print("offset",round(o,2))
np.savez(out+"_m.npz",T=T-o,P=P,A=A)
for k in sorted(set(n)):
    L=[l for l in log if l[1]==k]; at=lambda t: P[np.searchsorted(T-o,t).clip(0,len(T)-1)]
    base=at(L[0][0]-.05); row=[]
    for a,b in zip(L[1:],L[2:]+[None]):
        if a[2]!="move" or b is None: continue
        q=at(b[0]+.03)-base; row.append((a[3],a[4],round(float(q[0]),1),round(float(q[1]),1)))
    st=max(1,len(row)//16); print("test",k," ".join(f"({x},{y}):{u}/{v}" for x,y,u,v in row[::st]), "| end", np.round(at(L[-1][0]+.5)-base,1))

