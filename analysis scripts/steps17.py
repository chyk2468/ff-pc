"""How evenly do mouse steps arrive and finger steps leave?"""
import csv,sys,numpy as np
for n in("2026-12-16 14-07-08","2026-12-16 13-53-48","2026-12-16 13-32-56"):
    R=[(float(a[0]),a[1],*map(float,a[2:])) for a in list(csv.reader(open(f"Test logs/{n}/movement.csv")))[1:]]
    m=np.array([(r[0],r[2],r[3]) for r in R if r[1]=="mouse"]); dt=np.diff(m[:,0])*1000; run=dt<30
    print(n[11:],"mouse reports: gap ms 5/25/50/75/95%",np.percentile(dt[run],[5,25,50,75,95]).round(1),"| raw counts per report (x/3): median",np.median(abs(m[:,1])[abs(m[:,1])>0])/3)
    h=np.histogram(dt[run],[0,3,5,7,9,11,13,17,30])[0]; print("    gaps 0-3,3-5,5-7,7-9,9-11,11-13,13-17,17-30 ms:",(100*h/h.sum()).round(),"%")
    mv=np.array([(r[0],r[3]*2408) for r in R if r[1]=="move" and r[2]==2]); g=np.diff(mv[:,0])*1000; g=g[g<30]; print("    finger steps: gap ms 5/25/50/75/95%",np.percentile(g,[5,25,50,75,95]).round(1))
    # how uneven is the movement per game picture when the mouse itself moves steadily? compare neighbouring 16.7 ms slots
    t=np.arange(m[0,0],m[-1,0],1/60); c=np.interp(t,m[:,0],np.cumsum(m[:,1])); st=np.cumsum(m[:,1]); stair=st[np.clip(np.searchsorted(m[:,0],t,"right")-1,0,None)]
    for nm,z in(("as it arrives",np.diff(stair)),("if evenly spread",np.diff(c))):
        a,b,d=z[:-2],z[1:-1],z[2:]; s=(abs(a+d)/2>6)&(np.sign(a)==np.sign(d)); print(f"    picture-to-picture jitter, {nm}: {100*np.median(abs(b-(a+d)/2)[s]/(abs(a+d)[s]/2)):.0f}% (n={s.sum()})")
