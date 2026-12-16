import pickle,re,os,numpy as np
from pathlib import Path
D=pickle.load(open(os.path.dirname(os.path.abspath(__file__))+"/mini.pkl","rb"))
for n,R in D.items():
    log=(Path("Test logs")/n/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1]); N=int(R[-1][0]*50); g=np.arange(N)/50; m=np.zeros(N)
    prev=None
    for l in log.splitlines():
        if re.match(r"\s*[\d.]+  mouse",l) and "finger" in l:
            a=float(l[:9]); dx=int(re.findall(r"[+-]\d+",l)[0]); b=prev if prev and a-prev<.16 else a-.1; prev=a; i,j=int((b-beg)*50),int((a-beg)*50)
            if 0<=i<j<N: m[i:j]+=dx/(j-i)
    t=np.array([a for a,_ in R]); y=np.array([b[0] if b else 0. for _,b in R]); C=np.interp(g,t,np.cumsum(y)); v=np.gradient(C)
    print(n,"began",beg)
    for s in range(0,N,1500):
        A,B=m[s:s+1500],v[s:s+1500]
        if len(A)<700: continue
        c=[(np.corrcoef(A[max(0,-k):len(A)-max(0,k)],B[max(0,k):len(B)-max(0,-k)])[0,1],k/50) for k in range(-60,61)]; b=max(c,key=lambda q:abs(q[0])); print(f"  {s/50:5.0f}s best match {b[0]:+.2f} at offset {b[1]*1000:+.0f} ms")
