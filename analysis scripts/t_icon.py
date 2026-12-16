import sys,pickle,json,time,numpy as np,cv2
S=sys.argv[1]; sys.path.insert(0,S+"/v13"); import runicon
L=json.load(open(S+"/v13/layouts/free-fire.json",encoding="utf8")); b=[x for x in L["buttons"] if x["name"]=="Run"][0]
I=pickle.load(open(S+"/icon2.pkl","rb")); out={}
for n in I:
    c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); o=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        f=cv2.cvtColor(f,cv2.COLOR_BGR2BGRA); o.append(runicon.is_on((0,0,1280,574),b,lambda x,y,w,h:f[y:y+h,x:x+w].tobytes()))
    o=np.array(o); out[n]=o; sure=(I[n]<15)|(I[n]>35); print(n[11:],"frames",len(o),"agrees",round((o[sure]==(I[n][sure]>28)).mean(),4),"on share",o.mean().round(2),"switches",int(abs(np.diff(o.astype(int))).sum()))
pickle.dump(out,open(S+"/on.pkl","wb"))
from PIL import ImageGrab
import ctypes; ctypes.windll.user32.SetProcessDPIAware()
t=time.perf_counter(); [runicon.grab(10,10,12,30) for _ in range(50)]; print("grab ms",(time.perf_counter()-t)*20)
d=np.frombuffer(runicon.grab(10,10,12,30),np.uint8).reshape(30,12,4)[...,:3]; p=np.array(ImageGrab.grab((10,10,22,40)))[...,::-1]; print("same as a second screen reader:",np.abs(d.astype(int)-p[...,:3]).max())
