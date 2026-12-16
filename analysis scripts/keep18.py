"""An aiming finger that stays down while another button on the right half is tapped: does the camera still follow it afterwards?"""
import pickle,sys,json,numpy as np,collections
S=sys.argv[1]; fr={}
for p in("","/n16","/n17","/n18"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
B=[b for b in json.load(open("keymapper/layouts/free-fire.json",encoding="utf8"))["buttons"]]+[dict(name="Crouch",x=.9177,y=.9002),dict(name="Crouch with wall",x=.9307,y=.8978)]
G=collections.defaultdict(list); cnt=collections.Counter()
for n,d in fr.items():
    ft,fv=d["ft"],d["fv"]; L=np.median(d["lag"]); cu_=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cu_); R=d["R"]; path=[]; cur=None; taps=[]; dn={}
    for r in R:
        if r[2] in(2,4):
            if r[1]=="down": cur=[r]; path.append(cur)
            elif cur and r[2]==cur[0][2]: cur.append(r)
        elif r[2]>=10 and r[1]=="down": dn[r[2]]=r
        elif r[2]>=10 and r[1]=="up" and r[2] in dn: a=dn.pop(r[2]); taps.append((a[0],r[0],a[3],a[4]))
    for a,b,x,y in taps:
        if x<.5: continue
        nm=min(B,key=lambda q:np.hypot((q["x"]-x)*2.23,q["y"]-y))["name"]; nm={"Weapon 1":"weapon","Weapon 2":"weapon","Pistol":"weapon","Melee":"weapon","Crouch with wall":"Crouch"}.get(nm,nm)
        for q in path:
            if q[0][0]<a-.02 and q[-1][0]>b+.08:
                z=np.array([(p[0],p[3]) for p in q if p[1]!="up"]); X=lambda t:z[max(0,np.searchsorted(z[:,0],t)-1),1]
                who="look" if q[0][2]==2 else "fire" if abs(q[0][3]-.8141)<.01 else "wall"; cnt[(who,nm)]+=1
                for ph,s,e in(("before",a-.25,a),("after",b+.04,b+.35)):
                    s=max(s,q[0][0]+.04); e=min(e,q[-1][0]); 
                    if e-s>.08 and abs(X(e)-X(s))*2408>12: G[(who,nm,ph)].append(((cu(e+.01)-cu(s+.01)),(X(e)-X(s))))
print(cnt.most_common())
for k in sorted(G): v=np.array(G[k]); r=v[:,0]/v[:,1]; print(k,f"n={len(v):3} deg per width: fit {(v[:,0]*v[:,1]).sum()/(v[:,1]**2).sum():5.0f} median {np.median(r):5.0f}, nearly none (<60): {100*(r<60).mean():.0f}%")
