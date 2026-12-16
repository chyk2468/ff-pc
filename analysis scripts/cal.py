"""Slow, exact drags in Training; records the phone and the time of every touch."""
import sys,time,subprocess,json,ctypes
sys.dont_write_bytecode=True; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parent.parent/"keymapper"))
from touch import *
ctypes.WinDLL("winmm").timeBeginPeriod(1)
out,tests=sys.argv[1],json.load(open(sys.argv[2]))
p=Phone(); w,h=p.refresh_size()
top=p._run("-s",p.serial,"shell","dumpsys activity activities | grep -i resumed | head -3")
if w<h or "freefire" not in top: p.close(); sys.exit("game not in front: "+top)
import cv2,numpy as np
def in_match():  # the Jump button must be where the HUD has it, so nothing is ever touched in the lobby or a menu
    png=subprocess.run([p.adb_path,"-s",p.serial,"exec-out","screencap","-p"],capture_output=True,creationflags=NO_WINDOW).stdout
    g=cv2.imdecode(np.frombuffer(png,np.uint8),0); icon=cv2.imread(str(Path(__file__).with_name("jump_icon.png")),0)
    return g is not None and g.shape[1]>2650 and cv2.matchTemplate(g[780:1005,2440:2645],icon,cv2.TM_CCOEFF_NORMED).max()>.6
if not in_match(): p.close(); sys.exit("not in Training: no Jump button on the screen")
total=sum(t.get('settle',.2)+t.get('after',.1)+t.get('rest',.7)+.05+len(t.get('steps',[]))*(t.get('hold',.1)+.002) for t in tests)+5
rec=subprocess.Popen([str(find_scrcpy_dir()/"scrcpy.exe"),"-s",p.serial,"--no-window","--no-audio","--no-control","--video-codec=h264","--max-size=1848","--max-fps=60","--video-bit-rate=20M",f"--record={out}.mkv",f"--time-limit={int(total)}"],env={**os.environ,"ADB":p.adb_path},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=NO_WINDOW)
time.sleep(3); log=[]; t0=time.perf_counter()
try:
    for n,t in enumerate(tests):
        x,y=t["at"]; px,py=x*w,y*h; pid=20+n; log.append((time.perf_counter()-t0,n,"down",0,0)); p.touch(DOWN,pid,x,y)
        try:
            time.sleep(t.get("settle",.2)); ax=ay=0
            for sx,sy in t.get("steps",[]):
                ax+=sx; ay+=sy; p.touch(MOVE,pid,(px+ax)/w,(py+ay)/h); log.append((time.perf_counter()-t0,n,"move",ax,ay)); time.sleep(t.get("hold",.1))
            time.sleep(t.get("after",.1))
        finally: p.touch(UP,pid,(px+ax)/w,(py+ay)/h)
        log.append((time.perf_counter()-t0,n,"up",ax,ay)); time.sleep(t.get("rest",.7))
finally: p.close()
json.dump(log,open(out+".json","w")); rec.wait(timeout=30); print("done",len(log))

