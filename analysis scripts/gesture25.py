"""Whole mouse movements (from still to still): turn asked against turn received. A delay evens out here; what is left is really lost or too much."""
import pickle,sys,re,numpy as np
S,n=sys.argv[1:3]; show=float(sys.argv[3]) if len(sys.argv)>3 else 12; d=pickle.load(open(S+"/fin.pkl","rb"))[1][n]; on=pickle.load(open(S+"/on_"+n+".pkl","rb")); ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); R=d["R"]; sx=float(re.search(r"speed_x ([\d.]+)",d["log"])[1]); K=d["keys"]
mt=np.array([r[0] for r in R if r[1]=="mouse"]); md=np.array([r[2]*sx/1920 for r in R if r[1]=="mouse"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); F=lambda z:np.sign(z)*(172*abs(z)+1025*z*z)
g=np.arange(0,ft[-1],.01); sp=np.zeros(len(g)); np.add.at(sp,np.clip((mt/.01).astype(int),0,len(g)-1),np.abs(md)); still=np.convolve(sp,np.ones(9),"same")<.0008
fires=[];a=None
for r in R:
    if r[2]==4 and r[1]=="down": a=r[0]
    if r[2]==4 and r[1]=="up" and a: fires.append((a,r[0])); a=None
G=[];i=0
while i<len(g):
    if still[i]: i+=1; continue
    j=i
    while j<len(g) and not still[j]: j+=1
    G.append((g[i]-.03,g[min(j,len(g)-1)])); i=j+1
runlog=[(float(l[:9]),"on" in l) for l in d["log"].splitlines() if "  run  " in l]; out=[]
for a,b in G:
    if any(x<b+.12 and y>a-.05 for x,y in fires): continue
    m=(mt>=a)&(mt<=b); ask=md[m].sum()*330; tot=np.abs(md[m]).sum()*330
    if tot<10: continue
    got=cu(b+.17)-cu(a); worth=0; cur=None; blind=0; lands=0
    for r in R:
        if r[0]>b+.15: break
        if r[2]==2 and r[1]=="down": cur=[r[3],r[3]]; lands+=a<=r[0]<=b
        elif r[2]==2 and r[1]=="up": cur=None
        elif r[2]==2 and r[1]=="move" and cur:
            if r[0]>=a: worth+=F(r[3]-cur[0])-F(cur[1]-cur[0])
            cur[1]=r[3]
    s=(ft>=a+L)&(ft<=b+L); ic=on[:len(ft)][s[:len(on)]].mean() if s.any() else 0; h=set(); keyed=[]
    for t,w,x in K:
        if t>b: break
        if t>=a-.35 and w=="press": keyed.append(f"{t-a:+.2f}{x}")
        (h.add if w=="press" else h.discard)(x)
    out.append(dict(a=a,b=b,ask=ask,got=got,tot=tot,worth=worth*330/310,icon=ic,keys=" ".join(keyed),held="".join(sorted(x[0] for x in h)),lands=lands))
sc=np.median([o["got"]/o["ask"] for o in out if abs(o["ask"])>.8*o["tot"] and o["tot"]>15]); print(f"{len(out)} movements, speed of this recording {330*sc:.0f}; median 1.00 by definition")
r=np.array([o["got"]/sc/o["ask"] for o in out if abs(o["ask"])>.7*o["tot"] and o["tot"]>12]); print("received / asked: 10/25/50/75/90%",np.percentile(r,[10,25,50,75,90]).round(2)); tt=sum(o["tot"] for o in out); err=[abs(o["got"]/sc-o["ask"]) for o in out]; print(f"wrong in total: {100*sum(err)/tt:.1f}% of all turning; movements off by more than {show:.0f} deg: {sum(e>show for e in err)}")
for o in out:
    e=o["got"]/sc-o["ask"]
    if abs(e)>show: print(f"{o['a']:6.2f}-{o['b']:6.2f} asked {o['ask']:+5.0f} (total {o['tot']:4.0f}) got {o['got']/sc:+5.0f} off {e:+4.0f} | finger worth {o['worth']:+5.0f} | icon yellow {100*o['icon']:3.0f}% landings {o['lands']} held {o['held']:3} keys {o['keys']}")
pickle.dump((sc,out),open(S+"/gest.pkl","wb"))
