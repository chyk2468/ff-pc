"""How constant is the real camera speed? Camera turn in the video against the raw mouse, and against the finger."""
import pickle,sys,re,numpy as np
S=sys.argv[1]; fin,fr=pickle.load(open(S+"/fin.pkl","rb")); W=2408
for n,d in fr.items():
    ft,fv,R=d["ft"],d["fv"],d["R"]; L=np.median(d["lag"]); sx=float(re.search(r"speed_x ([\d.]+)",d["log"])[1]); cum=np.cumsum(np.nan_to_num(fv)); cu=lambda t:np.interp(t+L,ft,cum)
    mt=np.array([r[0] for r in R if r[1]=="mouse"]); mx=np.cumsum([r[2]*sx/1920 for r in R if r[1]=="mouse"]); mc=lambda t:np.interp(t,mt,mx)
    print(n,"lag",L,"unread frames",np.isnan(fv).sum(),"range of mouse, widths/s:",np.percentile(abs(np.diff(mc(np.arange(0,ft[-1],.1))))*10,[50,75,90,99]).round(2))
    lift=[(r[0]) for r in R if r[1]=="up" and r[2]==2]
    for win in(.1,.2,.4,1.0):
        g=[];w=[];sp=[];cl=[]
        for a in np.arange(.3,ft[-1]-win,win):
            m=mc(a+win)-mc(a)
            if abs(m)*W<40*win/.1: continue
            # same direction inside the window, so that small timing errors cancel less
            g.append((cu(a+win+.01)-cu(a+.01))/m); w.append(abs(m)); sp.append(abs(m)/win); cl.append(any(a-.05<t<a+win for t in lift))
        g,w,sp,cl=map(np.array,(g,w,sp,cl)); 
        print(f"window {win}s n={len(g)} weighted {np.average(g,weights=w):.0f} 10/25/50/75/90%:",np.percentile(g,[10,25,50,75,90]).round())
        if win==.2:
            for lo,hi in((0,.3),(.3,.6),(.6,1),(1,1.5),(1.5,2.1),(2.1,9)):
                for c in(0,1):
                    q=(sp>=lo)&(sp<hi)&(cl==c)
                    if q.sum()>2: print(f"     mouse speed {lo}-{hi} widths/s, {'with restart' if c else 'no restart  '} n={q.sum()} median {np.median(g[q]):.0f} middle half {np.percentile(g[q],25):.0f}..{np.percentile(g[q],75):.0f}")
