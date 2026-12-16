import sys,time,subprocess,statistics as st,ctypes,os; sys.path.insert(0,sys.argv[1]); sys.path.insert(0,os.path.dirname(__file__)); sys.dont_write_bytecode=True
from touch import *
from series import series
ctypes.WinDLL("winmm").timeBeginPeriod(1)
S=os.path.dirname(os.path.abspath(__file__)); p=Phone(); w,h=p.refresh_size()
def front(): return "garena" in p._run("-s",p.serial,"shell","dumpsys activity activities 2>/dev/null | grep topResumedActivity") and p.size[0]>p.size[1]
def wait(t):
    while time.perf_counter()<t-.002: time.sleep(.001)
    while time.perf_counter()<t: pass
def pan(interval,v,secs,x0,xlim,gap,settle):
    "v: screen widths per second, signed"
    t=t0=time.perf_counter(); x=x0; lifts=0; p.touch(DOWN,50,x,.6); wait(t+settle); t=time.perf_counter(); owed=t
    while t-t0<secs:
        t+=interval; wait(t); x+=v*(t-owed); owed=t
        if (v<0 and x<xlim) or (v>0 and x>xlim):
            p.touch(MOVE,50,xlim,.6); p.touch(UP,50,xlim,.6); lifts+=1; over=x-xlim; u=time.perf_counter()
            wait(u+gap); x=x0; p.touch(DOWN,50,x,.6); wait(time.perf_counter()+settle); t=time.perf_counter(); continue
        p.touch(MOVE,50,x,.6)
    p.touch(UP,50,x,.6); return lifts
def run(name,**k):
    if not front(): p.close(); sys.exit("game not in front, stopped")
    out=f"{S}/exp.mkv"; r=subprocess.Popen([str(find_scrcpy_dir()/"scrcpy.exe"),"-s",p.serial,"--no-window","--no-audio","--no-control","--video-codec=h264","--max-size=960","--video-bit-rate=8M",f"--record={out}","--time-limit=5"],env={**os.environ,"ADB":p.adb_path},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=NO_WINDOW)
    time.sleep(2); n=pan(**k); r.wait(timeout=15); s=[abs(x[1]) for x in series(out)]
    i=[j for j,x in enumerate(s) if x>2]; v=s[i[0]+2:i[-1]-1] if i else []; med=st.median(v)
    runs=[];c=0
    for x in v+[99]:
        if x<med*.2: c+=1
        elif c: runs.append(c); c=0
    mv=[x for x in v if x>med*.2]; alt=st.mean(abs(a-b) for a,b in zip(v,v[1:]))/med
    print(f"{name:26} step {med:5.1f}px  frame-to-frame change {alt*100:4.0f}%  lifts {n}  stops(frames) {runs}",flush=True); return v
try:
    which=sys.argv[2]
    if which=="rate":
        for sgn in (1,):
            for ms in (2,4,8.333,16.667,4,8.333):
                v=run(f"every {ms} ms",interval=ms/1000,v=-.25,secs=2.2,x0=.71,xlim=.03,gap=.016,settle=.025); print("    ",[round(x) for x in v[10:40]])
    else:
        for gap,settle in ((.016,.025),(0,.0),(0,.017),(.016,0),(.008,.008),(.034,0)):
            run(f"gap {gap*1000:.0f} settle {settle*1000:.0f}",interval=.004,v=-.25,secs=2.4,x0=.71,xlim=.61,gap=gap,settle=settle)
finally: p.close()
