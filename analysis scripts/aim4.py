import cv2,numpy as np,sys,csv
S=sys.argv[1]; c=cv2.VideoCapture("video.mp4"); F=[]
while 1:
    ok,f=c.read()
    if not ok:break
    F.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
R=[(float(a[0]),a[1],*map(float,a[2:])) for a in list(csv.reader(open("movement.csv")))[1:]]
mask=np.zeros_like(F[0]); mask[150:270,215:505]=255; mask[165:250,610:780]=255
pos=[(0.,0.)]
for p,g in zip(F,F[1:]):
    q=cv2.goodFeaturesToTrack(p,200,.005,5,mask=mask); d=(0,0)
    if q is not None and len(q)>8:
        r,s,_=cv2.calcOpticalFlowPyrLK(p,g,q,None,winSize=(31,31),maxLevel=4); b=(r-q)[s[:,0]==1][:,0]
        if len(b)>6: d=np.median(b,0)
    pos.append((pos[-1][0]+d[0],pos[-1][1]+d[1]))
pos=np.array(pos); R2=[r for r in R if r[1] in("move","down") and r[2]==4]
W,H=1500,900; im=np.full((H,W,3),255,np.uint8); X=lambda t:int(t/12*W)
my=np.cumsum([r[3]*.29 for r in R if r[1]=="mouse"]); mt=[r[0] for r in R if r[1]=="mouse"]
for a,b in zip(R2,R2[1:]): cv2.line(im,(X(a[0]),int(a[4]*400)),(X(b[0]),int(b[4]*400)),(200,120,0) if b[1]=="move" else (0,0,255),2)
for i in range(1,len(pos)): cv2.line(im,(X((i-1)/30),int(650-pos[i-1,1])),(X(i/30),int(650-pos[i,1])),(0,130,0),2)
for s in range(13): cv2.putText(im,str(s),(X(s),890),0,.6,(0,0,0),1); cv2.line(im,(X(s),0),(X(s),870),(220,220,220),1)
cv2.putText(im,"blue: fire finger height (red = restart)   green: where the view points up/down",(20,440),0,.7,(0,0,0),1); cv2.imwrite(S+"/aim4.png",im)
for a,b in((.8,2.3),(3.7,5.9),(6.6,7.9),(8.5,10.5)):
    print("burst",a); 
    for t in np.arange(a,b,.1):
        i,j=int(t*30),min(len(pos)-1,int((t+.1)*30)); fi=[r for r in R2 if t<=r[0]<t+.1]; m=sum(r[3] for r in R if r[1]=="mouse" and t<=r[0]<t+.1); mx=sum(r[2] for r in R if r[1]=="mouse" and t<=r[0]<t+.1)
        print(f"{t:.1f}: mouse {mx:+.0f},{m:+.0f} view {pos[j,0]-pos[i,0]:+.0f},{pos[j,1]-pos[i,1]:+.0f}",end=" | ")
    print()
print("\n\nframe by frame")
ups=[a for a,b in zip([r for r in R if r[2]==4 and r[1]=="up"],[0]*99)]
for u in [r[0] for r in R if r[2]==4 and r[1]=="up"]:
    i=int(u*30); print(f"fire finger up {u:.2f}: height of view from -5 to +9 frames",[round(float(-(pos[k,1]-pos[i-5,1])),1) for k in range(i-5,min(len(pos),i+10))])
firing=[(1.0,1.2),(1.45,2.05),(3.9,4.1),(4.4,5.2),(8.8,8.95),(9.2,9.55)]
d=np.concatenate([np.abs(np.diff(pos[int(a*30):int(b*30),1])) for a,b in firing]); print("normal shake per frame while firing: median %.1f, 90%% %.1f, max %.1f"%(np.median(d),np.percentile(d,90),d.max()))
