"""When does auto-run start and stop, seen from the keys?  Icon in the video (all recordings) and the app's own log (newest)."""
import pickle,sys,re,numpy as np,collections
S=sys.argv[1]; fr={}
for p in("","/n16","/n17"): fr.update(pickle.load(open(S+p+"/fin.pkl","rb"))[1])
ON=pickle.load(open(S+"/on.pkl","rb")); ON["2026-12-16 14-07-08"]=pickle.load(open(S+"/n17/on_2026-12-16 14-07-08.pkl","rb"))
for l in fr["2026-12-16 14-07-08"]["log"].splitlines():
    if re.search(r"  run  |Shift|(press|release) +[WASD]\b|joystick +centre|Space ->|Left click",l) and 5<float(l[:9])<40: print(l[:80])
def show(nm,v): v=np.array(v)*1000; print(f"{nm:60} n={len(v):4} 10/25/50/75/90%:",np.percentile(v,[10,25,50,75,90]).round() if len(v) else "")
on_p=[];on_r=[];toggle=collections.Counter(); offs=collections.defaultdict(list); offn=collections.Counter(); state=collections.Counter()
for n,d in fr.items():
    ft=d["ft"]; L=np.median(d["lag"]); t=ft[:len(ON[n])]-L; y=ON[n][:len(ft)].astype(bool); y=np.array([np.median(y[max(0,i-1):i+2])>.5 for i in range(len(y))]); at=lambda u:y[min(len(y)-1,max(0,np.searchsorted(t,u)))]
    K=d["keys"]; P=[(a,x) for a,w,x in K if w=="press"]; rel=lambda a,x:next((u for u,w,z in K if u>a and w=="release" and z==x),a)
    h=set(); H=[(-9,"")]
    for a,w,x in K:
        if x in "WASD": (h.add if w=="press" else h.discard)(x)
        if x=="Left click": (h.add if w=="press" else h.discard)("F")
        H.append((a,"".join(sorted(h))))
    ha=[a for a,_ in H]; held=lambda u:H[np.searchsorted(ha,u)-1][1]
    for a,x in P:
        if x!="Shift": continue
        before=at(a-.01); r=rel(a,"Shift"); after=at(r+.35); other=any(a<b<r+.35 and z!="Shift" for b,z in P); toggle[("was on" if before else "was off",("keys " if held(a).strip("F") else "no keys "),"then on" if after else "then off","other key too" if other else "")]+=1
        if not before and after:
            i=np.searchsorted(t,a); j=next((j for j in range(i,min(len(y),i+25)) if y[j]),None)
            if j: on_p.append(t[j]-a); on_r.append(t[j]-r)
    for i in np.flatnonzero(np.diff(y.astype(int))==-1):
        u=t[i+1]; c=[(u-a,w[0]+":"+("WASD" if x in "WASD" else x)) for a,w,x in K if -.05<u-a<.4]; k=min(c)[1] if c else "nothing"; offn[k]+=1
        for q,w in c: offs[w].append(q)
show("icon turns yellow after Shift is pressed",on_p); show("icon turns yellow after Shift is released",on_r); print("Shift:",toggle.most_common(12)); print("icon turns white near:",offn.most_common(12))
for k in("p:WASD","p:Left click","p:Shift","p:C","p:E"): show("icon turns white after "+k,offs[k])
