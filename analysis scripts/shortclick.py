import cv2,re,sys,pickle,numpy as np
S=sys.argv[1]; fr={**pickle.load(open(S+"/fin.pkl","rb"))[1],**pickle.load(open(S+"/new/fin.pkl","rb"))[1]}; im=[]; first=[]
for n,d in fr.items():
    L=np.median(d["lag"]); beg=float(re.search(r"log time - ([\d.]+)",d["log"])[1]); K=d["keys"]
    C=[(t,next((u for u,w,x in K if u>t and w=="release" and x=="Left click"),t+9)) for t,w,x in K if w=="press" and x=="Left click"]
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4")
    def get(t): c.set(1,max(0,int(round((t+L-beg)*30)))); ok,f=c.read(); return f[26:60,1036:1120] if ok else np.zeros((34,84,3),np.uint8)
    for a,b in C:
        if b-a<.17:
            q=np.hstack([cv2.resize(get(a+x),(126,51)) for x in(-.1,.05,.1,.15,.2,.3,.4,.6)]); cv2.putText(q,f"{n[11:]} {a:.1f} held {1000*(b-a):.0f}ms",(200,48),0,.45,(0,255,255),1); im.append(q)
        elif b-a>.3 and len(first)<80:
            p=None
            for i in range(0,10):
                g=(cv2.cvtColor(get(a+i/30)[7:30,5:38],cv2.COLOR_BGR2GRAY)>190).astype(float)
                if p is not None and abs(g-p).mean()>.035: first.append(i/30); break
                p=g
print("held clicks: first ammo change after press, 10/25/50/75%:",np.percentile(first,[10,25,50,75]).round(3),len(first))
h=(len(im)+1)//2; im+= [im[0]*0]*(2*h-len(im)); cv2.imwrite(S+"/short.png",np.hstack([np.vstack(im[:h]),np.vstack(im[h:])])); print(len(im))
