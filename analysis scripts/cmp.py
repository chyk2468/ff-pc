"""cmp.py <keymapper dir> <label> <look x> <look y>: steady right, steady left, freestyle, through the real Mapper"""
import sys,time,math,subprocess,statistics as st,ctypes,os; sys.path.insert(0,sys.argv[1]); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode=True
from touch import *
from series import series
ctypes.WinDLL("winmm").timeBeginPeriod(1)
S=os.path.dirname(os.path.abspath(__file__)); label=sys.argv[2]; p=Phone(); w,h=p.refresh_size()
lay=dict(aspect=w/h,speed_x=.4,speed_y=.25,fire_x=.5,fire_y=.7,fire_drag=True,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=float(sys.argv[3]),y=float(sys.argv[4])),buttons=[])
V={"right":lambda t:(2000,0),"left":lambda t:(-2000,0),"free":lambda t:(3500*math.sin(2.2*t)+1200*math.sin(5.1*t),900*math.sin(3.1*t))}
try:
    for name,vel in V.items():
        top=p._run("-s",p.serial,"shell","dumpsys activity activities 2>/dev/null | grep topResumedActivity")
        if "garena" not in top or p.size[0]<p.size[1]: sys.exit("game not in front, stopped")
        out=f"{S}/cmp.mkv"
        r=subprocess.Popen([str(find_scrcpy_dir()/"scrcpy.exe"),"-s",p.serial,"--no-window","--no-audio","--no-control","--video-codec=h264","--max-size=960","--video-bit-rate=8M",f"--record={out}","--time-limit=6"],env={**os.environ,"ADB":p.adb_path},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=NO_WINDOW)
        time.sleep(2); downs=[0]
        def send(a,*k): downs[0]+=a==DOWN; p.touch(a,*k)
        m=Mapper(send,lay); t0=last=time.perf_counter()
        try:
            while (now:=time.perf_counter())-t0<3:
                x,y=vel(now-t0); m.mouse_move(x*(now-last)/1920,y*(now-last)/1920); last=now; m.tick(now); time.sleep(.003)
        finally: m.release_all()
        r.wait(timeout=15)
        if name=="free": print(f"{label:9} {name:6} restarts {downs[0]-1}",flush=True); continue
        s=[abs(x[1]) for x in series(out)]; i=[j for j,x in enumerate(s) if x>2]; v=s[i[0]+2:i[-1]-1] if i else []
        if len(v)<60: print(f"{label:9} {name:6} restarts {downs[0]-1}  recording too short ({len(v)})",flush=True); continue
        pair=[(a+b)/2 for a,b in zip(v,v[1:])]; b=st.median(pair); n=[x<b*.35 for x in pair]
        print(f"{label:9} {name:6} restarts {downs[0]-1}  stopped {100*sum(n)/len(n):4.1f}% of {len(v)} frames  typical step {b:.0f}px",flush=True)
finally: p.close()
