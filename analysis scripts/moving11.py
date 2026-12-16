import pickle,sys,numpy as np,re,bisect,cv2
S=sys.argv[1]; R=pickle.load(open(S+"/model.pkl","rb")); fin,fr=pickle.load(open(S+"/fin.pkl","rb")); W=2408
g=R[:,2]/R[:,1]*W
for lo,hi in((100,250),(250,400),(400,600)):
    for mv in(0,1):
        m=(R[:,10]==mv)&(R[:,3]>=lo)&(R[:,3]<hi)&(abs(R[:,1])>20); print(lo,hi,"moving" if mv else "still ",m.sum(),"histogram of deg/width, 0..1000 by 100:",np.histogram(g[m],np.arange(-100,1300,100))[0])
# within one finger: the same drag, before and after W/A/S/D is pressed. No other game state differs
a=[];
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); tv=np.concatenate([[0],np.cumsum(np.nan_to_num(fv))]); cu=lambda t:np.interp(t+L,ft,tv[1:])
    k=[x for x in d["keys"] if x[2] in"WASD"]; h=set(); ch=[]
    for t,w,x in k:
        was=bool(h); (h.add if w=="press" else h.discard)(x)
        if bool(h)!=was: ch.append((t,bool(h)))
    for f in d["F"]:
        s=f["st"]
        if f["id"]!=2 or len(s)<6 or "t1" not in f: continue
        t=np.array([x[0] for x in s]); c=np.cumsum([x[1] for x in s]); C=lambda u: np.interp(u,t,c)
        for tc,on in ch:
            if t[0]+.2<tc<f["t1"]-.25:
                d1=C(tc)-C(max(t[0],tc-.25)); d2=C(min(f["t1"],tc+.35))-C(tc+.1)
                if min(abs(d1),abs(d2))>40: a.append((on,abs(C(tc)),d1,(cu(tc)-cu(max(t[0],tc-.25)))/d1*W,(cu(min(f["t1"],tc+.35))-cu(tc+.1))/d2*W))
for on in(True,False):
    q=np.array([x[1:] for x in a if x[0]==on]); print("starts moving" if on else "stops moving",len(q),"before",np.median(q[:,2]).round(),"after",np.median(q[:,3]).round(),"ratio",np.median(q[:,3]/q[:,2]).round(2))
