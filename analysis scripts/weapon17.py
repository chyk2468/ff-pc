"""Does the camera speed depend on the weapon in hand? Ammo shown as the endless sign = fists or knife, digits = a gun."""
import pickle,sys,os,numpy as np,cv2
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); W=2408; ff=S+"/ammo17.pkl"
if not os.path.exists(ff):
    c=cv2.VideoCapture("Test logs/2026-12-16 13-32-56/video.mp4"); c.set(0,3000); _,f=c.read(); T=cv2.cvtColor(f[34:60,1058:1092],cv2.COLOR_BGR2GRAY); cv2.imwrite(S+"/inf.png",cv2.resize(T,None,fx=6,fy=6)); O={}
    for n in fr:
        c=cv2.VideoCapture(f"Test logs/{n}/video.mp4"); o=[]
        while 1:
            ok,f=c.read()
            if not ok:break
            g=cv2.cvtColor(f[26:68,1030:1125],cv2.COLOR_BGR2GRAY); inf=cv2.matchTemplate(g,T,cv2.TM_CCOEFF_NORMED).max(); w=(g[7:32,8:48]>200).mean(); o.append((inf,w))
        O[n]=np.array(o); print(n[11:],"endless sign share",round((O[n][:,0]>.75).mean(),2))
    pickle.dump(O,open(ff,"wb"))
O=pickle.load(open(ff,"rb")); Q=[]; F=lambda x:np.sign(x)*(172*abs(x)+1025*x*x)
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); ix=lambda t:min(len(ft)-1,max(0,np.searchsorted(ft,t+L))); on=ON[n]; am=O[n]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; rc=[a for a,w,x in d["keys"] if w=="press" and x=="Right click"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4:
                q=np.array([(z[0],z[3]-cur[0][3]) for z in cur]); X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]; a=q[1,0]+.08
                while a+.1<=q[-1,0]+.03:
                    b=a+.1; m=(a+b)/2; i=min(len(am)-1,ix(m)); w=am[max(0,i-2):i+3]; inf=np.median(w[:,0]); dig=np.median(w[:,1])
                    s=.44 if on[min(len(on)-1,i)] and not ch[np.searchsorted(ct,m)-1][1] and not any(.1<m-x<.9 for x in sp) else 1
                    Q.append((k,s*(F(X(b))-F(X(a))),cu(b+.01)-cu(a+.01),1 if inf>.75 else 0 if dig>.06 and inf<.6 else -1,s)); a=b
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
Q=np.array(Q); Q=Q[(abs(Q[:,1])>2.5)&(abs(Q[:,2])<80)]; rng=np.random.default_rng(0)
def g(z):
    if len(z)<8: return "too few"
    f=lambda z:np.median(z[:,2]/z[:,1]); b=[f(z[rng.choice(len(z),len(z))]) for _ in range(300)]; return f"{f(z):.2f} ({np.percentile(b,5):.2f}..{np.percentile(b,95):.2f}, n={len(z)})"
for k,n in enumerate(fr): print(n[11:],"| fists or knife",g(Q[(Q[:,0]==k)&(Q[:,3]==1)]),"| gun",g(Q[(Q[:,0]==k)&(Q[:,3]==0)]),"| not readable",g(Q[(Q[:,0]==k)&(Q[:,3]==-1)]))
print("all       | fists or knife",g(Q[Q[:,3]==1]),"| gun",g(Q[Q[:,3]==0]))
for s,nm in((1,"normal"),(.44,"auto-run")): print(nm,"| fists",g(Q[(Q[:,3]==1)&(Q[:,4]==s)]),"| gun",g(Q[(Q[:,3]==0)&(Q[:,4]==s)]))
