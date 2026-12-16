import pickle,os,re,numpy as np
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/hold.pkl","rb"))
want={"02-08-38":[1.70,10.04,12.38,15.34,17.49,34.05,36.73,40.56,46.28,58.14,59.26,61.20,62.85,65.89,68.73],"02-10-21":[21.38,23.63,11.59]}
for name,ev,cam in data:
    ct=np.array([a for a,_ in cam]); cv=np.array([b for _,b in cam])
    for h in want.get(name[11:],[]):
        s=next(t for t,k,x in ev if k=="press" and x.startswith("Left") and abs(t-h)<.02); e=next(t for t,k,x in ev if t>s and k=="release" and x=="Left click")
        print(f"\n== {name[11:]} fire {s:.2f}-{e:.2f}")
        for t,k,x in ev:
            if s-.35<t<min(e,s+1.5)+.25:
                if k=="mouse":
                    w=(ct>t-.1)&(ct<=t+.01); print(f"  {t-s:+.2f} {'FIRE' if s<=t<=e else '    '} {x.replace('look finger at','@').replace('right ','').replace('down ',''):34} picture {' '.join(f'{c:4.1f}' for c in cv[w])}")
                elif k in("press","release","joystick") and not x.startswith("Left"): print(f"  {t-s:+.2f}      {k} {x}")
