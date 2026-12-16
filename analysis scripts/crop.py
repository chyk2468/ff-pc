import cv2,numpy as np,os,sys
S=os.path.dirname(os.path.abspath(__file__)); P="Test logs/2026-12-16 02-08-38/video.mp4"; c=cv2.VideoCapture(P)
L=[("LOCK",1.95),("LOCK",34.3),("LOCK",46.5),("LOCK",58.4),("LOCK",59.8),("LOCK",61.6),("LOCK",63.2),("LOCK",66.2),("LOCK",69.6),("LOCK",71.2),("ok",12.6),("ok",15.8),("ok",17.6),("ok",18.6),("ok",37.3),("ok",41.0)]
T=[]
for n,t in L:
    c.set(cv2.CAP_PROP_POS_FRAMES,int((t-.14)*30)); _,f=c.read(); H,W=f.shape[:2]; x=f[int(H*.22):int(H*.78),int(W*.28):int(W*.88)]; x=cv2.resize(x,(760,int(760*x.shape[0]/x.shape[1]))); cv2.putText(x,f"{n} {t}",(8,30),0,1,(0,255,255) if n=="ok" else (0,0,255),2); T.append(x)
cv2.imwrite(S+"/crop.jpg",np.vstack([np.hstack(T[i:i+4]) for i in range(0,16,4)]))
