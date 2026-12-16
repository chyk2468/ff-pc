import cv2,sys,numpy as np,re,collections
S=sys.argv[1]
for n in("2026-12-16 05-25-03","2026-12-16 05-28-49"):
    log=open(n+"/log.txt",encoding="utf-8").read(); L=log.splitlines(); beg=float(re.search(r"log time - ([\d.]+)",log)[1])
    rows=[l.split(",") for l in open(n+"/movement.csv").read().splitlines()[1:]]; down={}; mx=0; leak=[]
    for r in rows:
        if r[1]=="down":
            if r[2] in down: leak.append(r)
            down[r[2]]=r; mx=max(mx,len(down))
        elif r[1]=="up": down.pop(r[2],None) or leak.append(r)
    print(n,"fingers left down at end",down,"odd",leak[:3],"most at once",mx)
    P=[float(l[:9]) for l in L if "press    Left click" in l]; c=cv2.VideoCapture(n+"/video.mp4"); out=[]
    for p in P:
        t=[]
        for d in(-.05,.45):
            c.set(0,(p-beg+d)*1000); ok,f=c.read()
            if not ok: break
            t.append(cv2.resize(f[15:75,1030:1240],(315,90)))
        if len(t)==2: cv2.putText(t[0],f"{p:.1f}",(200,85),0,.6,(0,255,255),2); out.append(np.vstack(t))
    W=6; out+= [np.zeros_like(out[0])]*(-len(out)%W); cv2.imwrite(f"{S}/shots_{n[-8:]}.jpg",np.vstack([np.hstack(out[i:i+W]) for i in range(0,len(out),W)])); print(len(P),"clicks")
