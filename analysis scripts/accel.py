import json,numpy as np
z=np.load("c1_m.npz"); log=json.load(open("c1.json")); T,P=z["T"],z["P"]
at=lambda t:P[np.searchsorted(T,t).clip(0,len(T)-1)]
# the steps are 100 ms apart, so each step's turn is the movement in the 100 ms after it, with the video delay found per test
for k,ax in ((0,0),(1,0),(2,1),(3,1)):
    L=[l for l in log if l[1]==k and l[2]=="move"]
    best=max(np.arange(-.12,.12,.005),key=lambda o:-sum(abs(at(l[0]+o+.085)-at(l[0]+o+.05))[ax]+abs(at(l[0]+o-.005)-at(l[0]+o-.03))[ax] for l in L))
    v=[abs((at(l[0]+best+.09)-at(l[0]+best-.005))[ax]) for l in L]; p=[at(l[0]+best-.005)[ax] for l in L]
    print("test",k,"shift",round(best,3),"turn per 10px step:",np.round(v,1)); print("      view at each step:",np.round(p,0))
