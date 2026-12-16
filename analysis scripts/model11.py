import pickle,sys,numpy as np,bisect
S=sys.argv[1]; fin,fr=pickle.load(open(S+"/fin.pkl","rb")); W=2408; R=[]
for rn,(n,d) in enumerate(fr.items()):
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); tv=np.concatenate([[0],np.cumsum(np.nan_to_num(fv))]); bad=np.concatenate([[0],np.cumsum(np.isnan(fv))]); cu=lambda t:np.interp(t+L,ft,tv[1:]); bd=lambda t:np.interp(t+L,ft,bad[1:])
    fires=[r[0] for r in d["R"] if r[1]=="down"]; down={}; xs={}
    for r in d["R"]:
        if r[1]=="down" and r[2] in(2,4): xs[r[0]]=(r[3],r[4])
    ymoves=[(r[0],r[4]) for r in d["R"] if r[2] in(2,4) and r[1] in("down","move")]; yt=[a for a,_ in ymoves]
    ht=[];h=set();hs=[]
    for t,k,x in d["keys"]: (h.add if k=="press" else h.discard)(x); ht.append(t);hs.append(bool(h&set("WASD")))
    for f in d["F"]:
        s=f["st"]
        if "t1" not in f or len(s)<3 or f["id"]!=2: continue
        t=np.array([x[0] for x in s]); v=np.array([x[1] for x in s]); c=np.cumsum(v); pa=np.cumsum(abs(v)); x0=xs.get(f["t0"],(.7,.5))[0]
        # path since last reversal (more than 10 px back) and since last pause (>80 ms)
        rev=np.zeros(len(v)); ext=0;base=0;sg=0;pz=np.zeros(len(v)); pb=0
        for i in range(len(v)):
            if i and t[i]-t[i-1]>.08: pb=pa[i-1]
            pz[i]=pa[i]-pb
            if sg==0: sg=np.sign(v[i])
            if sg*(c[i]-ext)>0: ext=c[i]
            elif sg*(ext-c[i])>10: base=ext; sg=-sg; ext=c[i]
            rev[i]=abs(c[i]-base)
        a=t[0]+.03
        while a+1/15<=f["t1"]:
            b=a+1/15; i0,i1=np.searchsorted(t,[a,b])
            if i1>i0:
                dx=c[i1-1]-(c[i0-1] if i0 else 0)
                if abs(dx)>12 and bd(b)-bd(a)<.5:
                    m=(i0+i1)//2; q=min([0]+[]) ; j=bisect.bisect(ht,a)-1
                    R.append((rn,dx,cu(b)-cu(a),abs(c[m]),pa[m],rev[m],pz[m],a-t[0],x0*W+c[m],abs(dx)*15,hs[j] if j>=0 else False))
            a=b
R=np.array(R,float); pickle.dump(R,open(S+"/model.pkl","wb")); print(len(R)); dx,y=R[:,1],R[:,2]; w=np.ones(len(R)); clip=abs(y)<90; R=R[clip];dx,y=R[:,1],R[:,2]
names=["distance from start","path","since reversal","since pause","age","x on screen","speed"]
def cv(cols):
    err=0;tot=0
    for r in range(6):
        tr=R[:,0]!=r; te=~tr
        B=np.column_stack([np.ones(len(R))]+cols)*dx[:,None]; k,*_=np.linalg.lstsq(B[tr],y[tr],rcond=None)
        s=(B[te]@k*y[te]).sum()/((B[te]@k)**2).sum()  # each recording its own overall speed
        err+=((y[te]-s*(B[te]@k))**2).sum(); s0=(dx[te]*y[te]).sum()/(dx[te]**2).sum(); tot+=((y[te]-s0*dx[te])**2).sum()
    return 1-err/tot
binned=lambda v:[((v>=a)&(v<b)).astype(float) for a,b in zip(Q(v)[:-1],Q(v)[1:])][1:]
Q=lambda v:np.append(np.percentile(v,[0,15,30,45,60,75,90]),1e9)
for i,nm in enumerate(names): print(f"{nm:22} explains {100*cv(binned(R[:,3+i])):5.1f}% of the unevenness")
print("moving (WASD)          explains %.1f%%"%(100*cv([R[:,10]])))
print("distance + moving      explains %.1f%%"%(100*cv(binned(R[:,3])+[R[:,10]]))); print("distance+speed %.1f"%(100*cv(binned(R[:,3])+binned(R[:,9]))),"distance+age %.1f"%(100*cv(binned(R[:,3])+binned(R[:,7]))),"distance+path %.1f"%(100*cv(binned(R[:,3])+binned(R[:,4]))),"distance+rev %.1f"%(100*cv(binned(R[:,3])+binned(R[:,5]))))
for r in (None,0,1,2,3,4,5):
    q=R if r is None else R[R[:,0]==r]; print("all" if r is None else list(fr)[r][11:],[f"{lo}:{(q[m,1]*q[m,2]).sum()/(q[m,1]**2).sum()*W:.0f}({m.sum()})" for lo,hi in((0,50),(50,100),(100,150),(150,250),(250,400),(400,600),(600,800),(800,1300)) for m in[(q[:,3]>=lo)&(q[:,3]<hi)] if m.sum()>7])
for mv in(0,1):
    q=R[R[:,10]==mv]; print("moving" if mv else "still",[f"{lo}:{(q[m,1]*q[m,2]).sum()/(q[m,1]**2).sum()*W:.0f}({m.sum()})" for lo,hi in((0,50),(50,100),(100,150),(150,250),(250,400),(400,600),(600,800),(800,1300)) for m in[(q[:,3]>=lo)&(q[:,3]<hi)] if m.sum()>7])
