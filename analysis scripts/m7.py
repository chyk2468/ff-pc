import pickle,os,numpy as np
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; A=pickle.load(open(S+"/m5.pkl","rb")); K={"2026-12-16 03-05-15":246,"2026-12-16 03-22-05":263,"2026-12-16 03-23-20":208,"2026-12-16 03-24-22":189}
R=[]
for n,ev,sent,yaw,seg,log in A:
    cs=np.concatenate([[0],np.cumsum(np.abs(sent))]); net=np.concatenate([[0],np.cumsum(sent)])
    for j,e in enumerate(ev):
        if e[2]!=2 or e[1]!="down": continue
        up=next((q[0] for q in ev[j:] if q[2]==2 and q[1]=="up"),None)
        if up is None: continue
        others=[q[0] for q in ev[max(0,j-8):j+30] if q[2]>2]
        t=e[0]
        while t+.1<up-.02:
            a,b=int(t*HZ),int((t+.1)*HZ); s=net[b]-net[a]; tot=cs[b]-cs[a]
            if b+5<len(yaw) and tot>.0008 and abs(s)>.75*tot and not any(t-.1<o<t+.1 for o in others):
                R.append((abs(s),(yaw[b]-yaw[a])*np.sign(s)/K[n],(cs[a]-cs[int(e[0]*HZ)])*2772,t-e[0],n))
            t+=.1
r=np.array([x[:4] for x in R]); print("moments",len(r))
def show(title,v,edges,u,m=slice(None)):
    print(title)
    for lo,hi in zip(edges,edges[1:]):
        q=(v>=lo)&(v<hi)
        if isinstance(m,np.ndarray): q&=m
        if q.sum()>7: print(f"   {lo:6.0f}-{hi:6.0f} {u}: n={q.sum():4}  turn received {100*r[q,1].sum()/r[q,0].sum():4.0f}%   almost none {100*(r[q,1]<.2*r[q,0]).mean():3.0f}%")
px=r[:,0]*2772
show("by finger movement in 0.1 s (phone pixels):",px,[0,5,10,20,40,80,160,320,640,2000],"px")
show("by how far this finger had already moved since touching down:",r[:,2],[0,1,5,15,30,60,120,300,3000],"px")
show("small moves (<40 px) only, by distance moved before:",r[:,2],[0,1,5,15,30,60,120,300,3000],"px",px<40)
show("small moves (<40 px), finger already moved >60 px, by age of the finger (ms):",r[:,3]*1000,[0,200,500,1000,2000,9000],"ms",(px<40)&(r[:,2]>60))
