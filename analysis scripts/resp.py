# turn received per px of finger travel: normal / first moves of a finger / catch-up after jump tap, and freeze length seen in the video
import csv,pickle,sys,os,numpy as np
S=os.path.dirname(os.path.abspath(__file__)); n="2026-12-16 13-10-55"; p=f"Test logs/{n}/"; W=2408
M=pickle.load(open(S+"/mini_np.pkl","rb"))[n]; ft=np.array([t+.11 for t,_ in M]); fv=np.array([v[0] if v else np.nan for _,v in M])
R=[(float(a[0]),a[1],*map(float,a[2:])) for a in list(csv.reader(open(p+"movement.csv")))[1:]]
st=[];pos={};down={}
jumps=[r[0] for r in R if r[1]=="down" and r[2]>100 and abs(r[3]-.9177)<.003 and abs(r[4]-.703)<.003]
for r in R:
    if r[1]=="down" and r[2] in(2,4): pos[r[2]]=r[3];down[r[2]]=r[0]
    if r[1]=="move" and r[2] in(2,4): st.append((r[0],(r[3]-pos[r[2]])*W,r[2],r[0]-down[r[2]]));pos[r[2]]=r[3]
st=np.array(st); fd=lambda lag:np.array([st[(st[:,0]>t-1/30-lag)&(st[:,0]<=t-lag),1].sum() for t in ft])
ok=~np.isnan(fv)
best=max(np.arange(-.2,.2,.005),key=lambda l:abs(np.corrcoef(fd(l)[ok],fv[ok])[0,1])); x=fd(best); k=(x[ok]*fv[ok]).sum()/(x[ok]**2).sum()
print("lag",best,"corr",np.corrcoef(x[ok],fv[ok])[0,1],"deg/width",k*W)
def rate(sel,name):
    a=st[sel]
    if len(a)==0: return
    num=den=0;L=[]
    for t,d,_,_ in a:
        if abs(d)<8: continue
        w=(ft>t+best-.02)&(ft<t+best+.075); m=(st[:,0]>t-.03)&(st[:,0]<t+.065); e=st[m,1].sum()
        if abs(e)<15 or np.isnan(fv[w]).any(): continue
        L.append((e,fv[w].sum()))
    L=np.array(L); 
    if len(L): print(f"{name:34} n={len(L):4} deg/width {(L[:,0]*L[:,1]).sum()/(L[:,0]**2).sum()*W:6.0f}")
age=st[:,3]; big=np.abs(st[:,1])
rate((age>.15)&(big<40),"settled, small steps"); rate((age>.15)&(big>=40)&(big<90),"settled, 40-90 px steps"); rate((age>.15)&(big>=90),"settled, 90+ px steps")
rate((age<.06),"first 60 ms of a finger"); rate((age>=.06)&(age<.15),"60-150 ms")
near=np.array([min([t-j for j in jumps if t-j>=0] or [9]) for t in st[:,0]])
rate((near>.06)&(near<.12)&(age>.15),"right after jump tap"); rate((near>.12)&(near<.3)&(age>.15),"120-300 ms after jump")
for what,keys in(("jump",jumps),):
    print(what,"turn per video frame from -100 ms to +333 ms:")
    for j in keys: i=np.searchsorted(ft,j+best); print(f"{j:7.2f}",np.round(fv[i-3:i+10],1),"finger",np.round(x[i-3:i+10]))
