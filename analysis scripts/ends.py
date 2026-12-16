"""Turn of each single test: position before the finger and after it."""
import sys,json,numpy as np
o=sys.argv[1]; z=np.load(o+"_m.npz"); log=json.load(open(o+".json")); T,P=z["T"],z["P"]
N=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None
for k in sorted({l[1] for l in log}):
    L=[l for l in log if l[1]==k]; at=lambda t:P[np.searchsorted(T,t).clip(0,len(T)-1)]
    print(N[k] if N else k,"settle",round(L[1][0]-L[0][0],3) if len(L)>1 else "","moved",L[-1][3:],"turned",np.round(at(L[-1][0]+.2)-at(L[0][0]-.1),1))

