import sys,time,subprocess,statistics as st,ctypes,os; sys.path.insert(0,sys.argv[1]); sys.path.insert(0,os.path.dirname(__file__)); sys.dont_write_bytecode=True
from touch import *
from series import series
ctypes.WinDLL("winmm").timeBeginPeriod(1)
S=os.path.dirname(os.path.abspath(__file__)); p=Phone(); w,h=p.refresh_size()
def front(): return "garena" in p._run("-s",p.serial,"shell","dumpsys activity activities 2>/dev/null | grep topResumedActivity") and p.size[0]>p.size[1]
def wait(t):
    while time.perf_counter()<t-.002: time.sleep(.001)
    while time.perf_counter()<t: pass
def pan(interval,v,secs,x0,xlim,gap,settle,y=.6):
    "v: screen widths per second, signed"
    t=t0=time.perf_counter(); x=x0; lifts=0; p.touch(DOWN,50,x,y); wait(t+settle); t=time.perf_counter(); owed=t
    while t-t0<secs:
        t+=interval; wait(t); x+=v*(t-owed); owed=t
        if (v<0 and x<xlim) or (v>0 and x>xlim):
            p.touch(MOVE,50,xlim,y); p.touch(UP,50,xlim,y); lifts+=1; over=x-xlim; u=time.perf_counter()
            wait(u+gap); x=x0; p.touch(DOWN,50,x,y); wait(time.perf_counter()+settle); t=time.perf_counter(); continue
        p.touch(MOVE,50,x,y)
    p.touch(UP,50,x,y); return lifts
def run(name,**k):
    if not front(): p.close(); sys.exit("game not in front, stopped")
    out=f"{S}/exp.mkv"; r=subprocess.Popen([str(find_scrcpy_dir()/"scrcpy.exe"),"-s",p.serial,"--no-window","--no-audio","--no-control","--video-codec=h264","--max-size=960","--video-bit-rate=8M",f"--record={out}","--time-limit=5"],env={**os.environ,"ADB":p.adb_path},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=NO_WINDOW)
    time.sleep(2); n=pan(**k); r.wait(timeout=15); s=[abs(x[1]) for x in series(out)]
    i=[j for j,x in enumerate(s) if x>2]; v=s[i[0]+2:i[-1]-1] if i else []; med=st.median(v)
    pair=[(a+b)/2 for a,b in zip(v,v[1:])]; base=st.median(pair); runs=[];c=0
    for x in pair+[99]:
        if x<base*.35: c+=1
        elif c: runs.append(c+1); c=0
    print(f"{name:34} lifts {n}  stop lengths in frames {runs}  moved {sum(v):5.0f}px in {len(v)} frames",flush=True); return runs
try:
    if not front(): sys.exit("game not in front")
    C=[(.016,.025),(0,.017),(0,.008),(.016,.008)]; tot={c:[] for c in C}
    for r in range(3):
        for c in (C if r%2==0 else C[::-1]): tot[c]+=run(f"gap {c[0]*1000:.0f} settle {c[1]*1000:.0f}",interval=.004,v=-.25,secs=2.4,x0=.71,xlim=.61,gap=c[0],settle=c[1])
    for c,r in tot.items(): print("TOTAL gap %.0f settle %.0f: stopped frames %d over 3 runs, longest %d"%(c[0]*1000,c[1]*1000,sum(r),max(r or [0])))
    run("start at .55,.40 going right",interval=.004,v=.15,secs=2.4,x0=.55,xlim=.97,gap=0,settle=.017,y=.40)
finally: p.close()
