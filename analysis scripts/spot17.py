"""Turn received per landing spot: early part of the finger and settled part, each against the game's curve and each recording's own speed."""
import pickle,sys,numpy as np,cv2,collections
S=sys.argv[1]; A=pickle.load(open(S+"/fin.pkl","rb"))[1]; B=pickle.load(open(S+"/n16/fin.pkl","rb"))[1]; C=pickle.load(open(S+"/n17/fin.pkl","rb"))[1]; fr={**A,**B,**C}
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); rows=[]
F=lambda z:172*z+1025*z*z
for k,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    sp=[a for a,w,x in d["keys"] if w=="press" and x=="Space"]; h=set(); ch=[(-9,False)]
    for t,w,x in d["keys"]:
        if x in"WASD": (h.add if w=="press" else h.discard)(x); ch.append((t,bool(h)))
    ct=[c[0] for c in ch]; R=d["R"]; cur=None; py=None
    for r in R+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4:
                q=np.array([(z[0],z[3]-cur[0][3]) for z in cur]); X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]; t0=q[1,0]
                for a,b,ph in((t0-.005,t0+.08,0),(t0+.08,t0+.16,1),(t0+.16,t0+.3,2),(t0+.3,t0+.5,2),(t0+.5,t0+.8,2),(t0+.8,t0+1.2,2)):
                    if b>q[-1,0]+.02: break
                    m=(a+b)/2; kd=ch[np.searchsorted(ct,m)-1][1]; air=any(.1<m-s<.9 for s in sp); slow=st(m) and not kd and not air; s=.44 if slow else 1
                    xa,xb=X(a),X(b); dead=.024; f=lambda x: np.sign(x)*max(0,F(abs(x))-F(dead)) if abs(x)>dead else 0
                    e=s*(f(xb)-f(xa)); rows.append((k,round(cur[0][3],2),round(cur[0][4],2),ph,e,cu(b+.01)-cu(a+.01),np.sign(xb-xa)))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
Q=np.array(rows,float); Q=Q[(abs(Q[:,4])>2)&(abs(Q[:,5])<150)]
sc={k:(Q[(Q[:,0]==k)&(Q[:,3]==2)][:,4]*Q[(Q[:,0]==k)&(Q[:,3]==2)][:,5]).sum()/(Q[(Q[:,0]==k)&(Q[:,3]==2)][:,4]**2).sum() for k in set(Q[:,0])}; print({list(fr)[int(k)][11:]:round(v,2) for k,v in sc.items()})
e=Q[:,4]*np.array([sc[k] for k in Q[:,0]]); y=Q[:,5]
spots=collections.Counter((a,b) for a,b in zip(Q[:,1],Q[:,2])).most_common(14)
for (a,b),c in spots:
    if c<12: continue
    z=(Q[:,1]==a)&(Q[:,2]==b); out=[]
    for ph,nm in((0,"0-80 ms"),(1,"80-160"),(2,"later")):
        for way,w in(("left",-1),("right",1)):
            m=z&(Q[:,3]==ph)&(Q[:,6]==w)
            if m.sum()>4: out.append(f"{nm} {way} {(e*y)[m].sum()/(e**2)[m].sum():.2f} ({m.sum()})")
    print(f"landing {a:.2f},{b:.2f}:","  ".join(out))
new=Q[:,0]==len(fr)-1
for (a,b) in((.95,.62),(.54,.5),(.74,.5)): 
    z=new&(Q[:,1]==a)&(Q[:,2]==b); print("newest only",a,b,[f"phase {ph}: {(e*y)[z&(Q[:,3]==ph)].sum()/(e**2)[z&(Q[:,3]==ph)].sum():.2f} ({(z&(Q[:,3]==ph)).sum()})" for ph in(0,1,2) if (z&(Q[:,3]==ph)).sum()])
