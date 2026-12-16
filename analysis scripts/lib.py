import pickle,re,os,numpy as np
from pathlib import Path
S=os.path.dirname(os.path.abspath(__file__)); HZ=100
def load(f):
    out=[]
    for n,R in pickle.load(open(S+"/"+f,"rb")).items():
        log=(Path("Test logs")/n/"log.txt").read_text(encoding="utf-8"); beg=float(re.search(r"log time - ([\d.]+)",log)[1]); E=[(float(l[:9]),l[11:20].strip(),l[20:].strip()) for l in log.splitlines() if re.match(r"\s*[\d.]+  \w",l)]
        N=int(E[-1][0]*HZ)+200; g=np.arange(N)/HZ; m=np.zeros(N); prev=None
        for a,k,x in E:
            if k=="mouse" and "finger" in x:
                dx=int(re.findall(r"[+-]\d+",x)[0]); b=prev if prev and a-prev<.16 else a-.1; prev=a; i,j=int(b*HZ),int(a*HZ); m[i:j]+=dx/max(1,j-i)
        t=np.array([a for a,_ in R])+beg; y=np.array([b[0] if b else 0. for _,b in R]); C=-np.cumsum(y); best=(0,0)
        for off in np.arange(-.6,.6,.02):
            v=np.gradient(np.interp(g,t+off,C)); c=np.corrcoef(m,v)[0,1]
            if c>best[0]: best=(c,off)
        sp=float(re.search(r"speed_x ([\d.]+)",log)[1]); out.append(dict(name=n,E=E,m=m,yaw=np.interp(g,t+best[1],C),r=best[0],off=best[1],speed=sp)); print(n,f"match {best[0]:.2f} offset {best[1]*1000:+.0f} ms speed {sp}")
    return out
