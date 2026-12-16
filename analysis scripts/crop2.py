import cv2,numpy as np,os
S=os.path.dirname(os.path.abspath(__file__)); c=cv2.VideoCapture("Test logs/2026-12-16 02-40-20/video.mp4"); T=[]
for n,t in [("no turn",13.35),("no turn",16.4),("no turn",26.45),("no turn",36.85),("turns",11.6),("turns",14.98),("turns",34.95),("turns",46.12)]:
    c.set(cv2.CAP_PROP_POS_FRAMES,int((t+.06)*30)); _,f=c.read(); H,W=f.shape[:2]; x=f[int(H*.15):int(H*.80),int(W*.25):int(W*.85)]; x=cv2.resize(x,(640,int(640*x.shape[0]/x.shape[1]))); cv2.putText(x,f"{n} {t}",(8,28),0,.9,(0,0,255) if n[0]=="n" else (0,255,255),2); T.append(x)
cv2.imwrite(S+"/crop2.jpg",np.vstack([np.hstack(T[:4]),np.hstack(T[4:])]))
