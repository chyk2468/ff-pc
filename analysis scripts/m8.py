import pickle,os,numpy as np
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; A=pickle.load(open(S+"/m5.pkl","rb")); K={"2026-12-16 03-05-15":246,"2026-12-16 03-22-05":263,"2026-12-16 03-23-20":208,"2026-12-16 03-24-22":189}
# for each touch: total finger path in one direction from touching down until it turns round or 0.35 s, against the real turn
R=[]
for n,ev,sent,yaw,seg,log in A:
    for j,e in enumerate(ev):
        if e[2]!=2 or e[1]!="down": continue
        up=next((q[0] for q in ev[j:] if q[2]==2 and q[1]=="up"),None)
        if up is None or up-e[0]<.12: continue
        a=int(e[0]*HZ); m=int(min(up-.015,e[0]+.6)*HZ); w=sent[a:m]; nz=np.nonzero(w)[0]
        if not len(nz): continue
        sg=np.sign(w[nz[0]]); back=np.nonzero(w*sg<0)[0]; b=a+(back[0] if len(back) else len(w)); s=abs(sent[a:b].sum()); b2=min(b+3,len(yaw)-1)
        if b-a<15 or any(q[2]>2 and e[0]-.02<q[0]<b/HZ+.03 for q in ev[j:j+12]): continue
        before=(yaw[a]-yaw[a-15])*sg/K[n]*2772 if a>15 else 0
        R.append((s*2772,(yaw[b2]-yaw[a])*sg/K[n]*2772,before,n))
x=np.array([r[0] for r in R]); y=np.array([r[1] for r in R]); ok=(x<700)&(abs(np.array([r[2] for r in R]))<40); x,y=x[ok],y[ok]; print("touches",len(x))
for lo,hi in((0,10),(10,20),(20,35),(35,60),(60,100),(100,180),(180,350),(350,700)):
    q=(x>=lo)&(x<hi)
    if q.sum()>3: print(f"  finger moved {lo:3}-{hi:3} px: n={q.sum():3}  median turn {np.median(y[q]):6.1f} px-worth of {np.median(x[q]):5.1f}   missing {np.median(x[q]-y[q]):5.1f}")
best=[]
for D in range(0,61,2):
    f=np.maximum(0,x-D); g=(f*y).sum()/(f*f).sum(); best.append((np.median(np.abs(y-g*f)),D,g))
print("best fit: the game swallows the first",min(best)[1],"px, after that factor",round(min(best)[2],2),"| error with 0 px:",round(best[0][0],1),"with best:",round(min(best)[0],1)); rng=np.random.default_rng(2); bs=[]
for _ in range(200):
    i=rng.integers(0,len(x),len(x)); bs.append(min((np.median(np.abs(y[i]-(lambda f:(f*y[i]).sum()/(f*f).sum()*f)(np.maximum(0,x[i]-D)))),D) for D in range(0,61,2))[1])
print("80% range:",np.percentile(bs,[10,90]))
