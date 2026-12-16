import pickle,os,re,numpy as np
data=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/hold.pkl","rb"))
print("frozen% | look finger already down at fire? how long | last release/down within 0.5 s before | other keys held | first restart after fire")
for name,ev,cam in data:
    ct=np.array([a for a,_ in cam]); cv=np.array([b for _,b in cam]); held={}; look=None
    for i,(t,k,x) in enumerate(ev):
        key=x.split(" ->")[0].strip()
        if k=="camera": look=t if " down " in x else None
        if k=="press":
            if key=="Left click":
                end=next((tt for tt,kk,xx in ev[i:] if kk=="release" and xx=="Left click"),t); w=(ct>t+.05)&(ct<end)
                if end-t>.25 and w.any():
                    before=[f"{kk[0]}:{xx.split(' ->')[0]}" for tt,kk,xx in ev[max(0,i-25):i] if t-tt<.5 and kk in("press","release")]
                    cams=[f"{tt-t:+.2f} {'down' if ' down ' in xx else 'up'}" for tt,kk,xx in ev[max(0,i-30):i+60] if kk=="camera" and -.3<tt-t<.6]
                    print(f"{100*(cv[w]<.6).mean():4.0f}%  {name[11:]} {t:6.2f}  look {'down for %.2f'%(t-look) if look else 'UP'}  held {list(held)}  before {before}  cam {cams[:6]}")
            held[key]=t
        elif k=="release": held.pop(key,None)
