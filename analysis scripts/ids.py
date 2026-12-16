import pickle,os,json,numpy as np
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/hold.pkl","rb")); btn={b["key"]:b["name"] for b in json.load(open("keymapper/layouts/free-fire.json",encoding="utf-8"))["buttons"]}
for name,ev,cam in data:
    ids={}; since={}; ct=np.array([a for a,_ in cam]); cv=np.array([b for _,b in cam])
    def down(n,t):
        if n not in ids: ids[n]=next(i for i in range(99) if i not in ids.values()); since[n]=t
    def up(n): ids.pop(n,None)
    hold=None; trail=[]
    for i,(t,k,x) in enumerate(ev):
        key=x.split(" ->")[0].strip()
        if k=="joystick": up("stick") if x.startswith("centre") else down("stick",t)
        elif k=="camera": down("look",t) if " down " in x else up("look")
        elif k=="press" and key in btn:
            down(key,t)
            if key=="Left click": hold=t; order=sorted(ids,key=since.get); start=dict(ids); trail=[]
        elif k=="release" and key in btn:
            up(key)
            if key=="Left click" and hold is not None:
                w=(ct>hold+.12)&(ct<t); 
                if t-hold>.4: print(f"{name[11:]} {hold:6.2f} {t-hold:4.2f}s still {100*(cv[w]<.6).mean():3.0f}% median change {np.median(cv[w]):5.1f}  order {'>'.join(o.replace('Left click','FIRE') for o in order):28} ids {({a.replace('Left click','FIRE'):b for a,b in start.items()})}  then {' '.join(trail)[:150]}")
                hold=None
        if hold is not None and k in("joystick","camera") : trail.append(("stick " if k=="joystick" else "look ")+("up" if (x.startswith("centre") or " up " in x) else f"down#{ids.get('stick' if k=='joystick' else 'look')}"))
