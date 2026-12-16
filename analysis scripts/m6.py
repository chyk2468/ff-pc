import pickle,os,numpy as np
S=os.path.dirname(os.path.abspath(__file__)); HZ=250; A=pickle.load(open(S+"/m5.pkl","rb")); K={"2026-12-16 03-05-15":246,"2026-12-16 03-22-05":263,"2026-12-16 03-23-20":208,"2026-12-16 03-24-22":189}
print("turn received in 40 ms steps after the button tap ends (n, % received, % almost none)")
for want in ("Jump","Weapon 1","Melee","Reload","Run","look restart"):
    B={}
    for n,ev,sent,yaw,seg,log in A:
        for i,e in enumerate(ev):
            if e[1]!="up" or (e[3]!=want if want!="look restart" else e[2]!=2): continue
            if want=="look restart" and any(q[2]>3 and abs(q[0]-e[0])<.15 for q in ev[max(0,i-12):i+12]): continue
            if any(q[2]==4 and q[1]=="down" and e[0]-.1<q[0]<e[0]+.4 for q in ev[i-3 if i>3 else 0:i+14]): continue
            for b in range(-2,9):
                a0,b0=int((e[0]+b*.04)*HZ),int((e[0]+(b+1)*.04)*HZ)
                if a0<0 or b0>=len(yaw): continue
                s=sent[a0:b0].sum(); y=yaw[b0]-yaw[a0]
                r=B.setdefault(b,[0,0,0,0]); r[0]+=1; r[1]+=abs(s); 
                if abs(s)>.004: r[2]+=1; r[3]+=y*np.sign(s)/K[n]
    print(f"{want:13}"," ".join(f"{b*40:+4d}: {100*r[3]/max(r[1],1e-9):4.0f}% ({r[2]})" for b,r in sorted(B.items())))
print("\nclean moments with almost no turn: when?")
for n,ev,sent,yaw,seg,log in A:
    z=[s for s in seg if s[0]=="clean" and s[2]<.2*K[n]*s[1]]; c=[s for s in seg if s[0]=="clean"]; h=np.histogram([s[3] for s in z],bins=np.arange(0,480,20))[0]; h2=np.histogram([s[3] for s in c],bins=np.arange(0,480,20))[0]; print(" ",n[11:],"per 20 s (none/all):"," ".join(f"{int(a)}/{int(b)}" for a,b in zip(h,h2) if b)," | small moves <0.02:",sum(s[1]<.02 for s in z),"of",len(z))
