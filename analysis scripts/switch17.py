"""Real camera speed (1 = full, 0.44 = auto-run) in small steps after Shift, after W/A/S/D, after Jump, for settled look fingers."""
import pickle,sys,numpy as np
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb")); F=lambda x:np.sign(x)*(172*abs(x)+1025*x*x); E=[]
sc={'13-10':1.0,'13-20':.96,'05-28':1.04,'05-25':1.05,'04-32':1.0,'04-21':1.0,'13-53':1.29,'13-32':1.25,'14-07':1.04}
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); on=ON[n]; st=lambda t:on[min(len(on)-1,max(0,np.searchsorted(ft,t+L)))]
    K=d["keys"]; sp=[a for a,w,x in K if w=="press" and x=="Space"]; h=set(); H=[(-9,frozenset())]
    for a,w,x in K: (h.add if w=="press" else h.discard)(x); H.append((a,frozenset(h)))
    ha=[a for a,_ in H]; held=lambda u:H[np.searchsorted(ha,u)-1][1]
    fing=[];cur=None
    for r in d["R"]+[(1e9,"down",2,0,0)]:
        if r[1]=="down" and r[2] in(2,4):
            if cur and cur[0][2]==2 and len(cur)>4: fing.append(np.array([(z[0],z[3]-cur[0][3]) for z in cur]))
            cur=[r]
        elif cur and r[1]=="move" and r[2]==cur[0][2]: cur.append(r)
    def piece(a,b):
        for q in fing:
            if q[1,0]+.06<=a and b<=q[-1,0]+.02:
                X=lambda t:q[max(0,np.searchsorted(q[:,0],t)-1),1]; return (F(X(b))-F(X(a)))*sc[n[11:16]],cu(b)-cu(a)
    for a,w,x in K:
        if w!="press": continue
        was=st(a-.02); ws=bool(held(a-.001)&set("WASD"))
        kind="Shift, no keys" if x=="Shift" and not ws else "W/A/S/D during auto-run" if x in"WASD" and not ws and was else "Jump during auto-run" if x=="Space" and not ws and was else None
        if not kind: continue
        for i in range(-3,12):
            p=piece(a+i*.04,a+i*.04+.04)
            if p and abs(p[0])>.6: 
                later=[y for t,y,z in K if a<t<=a+i*.04+.04 and y=="press" and z!=x]
                if not later: E.append((kind,i,p[0],p[1]))
for k in("Shift, no keys","W/A/S/D during auto-run","Jump during auto-run"):
    print(k); print("   "," ".join(f"{i*40}ms:{sum(a*b for a,b in q)/sum(a*a for a,_ in q):.2f}({len(q)})" for i in range(-3,12) for q in[[(e[2],e[3]) for e in E if e[0]==k and e[1]==i]] if len(q)>3))
