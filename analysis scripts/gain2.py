# the same, pooled by how fast the flick is and by what happened to the aiming finger
import pickle,os,numpy as np
G=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/gain.pkl","rb")); dx=np.array([r[0][3] for r in G],float); y=np.array([r[1] for r in G]); rs=np.array([r[0][8] for r in G]); st=np.array([r[0][5] for r in G]); dt=np.array([r[0][2]-r[0][1] for r in G])
for lo,hi in ((30,100),(100,250),(250,500),(500,900),(900,1500),(1500,5000)):
    m=(abs(dx)>=lo)&(abs(dx)<hi)
    print(f"{lo:5}-{hi:5}px/0.1s n={m.sum():4} restart in {100*(rs[m]>0).mean():3.0f}%  turn per 1000px: "+"  ".join(f"{lab} {1000*(y[q]*np.sign(dx[q])).sum()/abs(dx[q]).sum():+6.1f} (n{q.sum()})" for lab,q in (("clean",m&(rs==0)),("1 restart",m&(rs==1)),("2+",m&(rs>1))) if q.sum()>4))
