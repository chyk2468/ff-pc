"""usage: pan_test.py <keymapper dir> <label> <handover 0/1> : pans right at a steady speed, records the phone, measures stops"""
import sys,time,subprocess,statistics as st; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from pathlib import Path
import ctypes,cv2,numpy as np
from touch import *
ctypes.WinDLL("winmm").timeBeginPeriod(1)
label=sys.argv[2]; out=f"{Path(__file__).parent}/pan_{label}.mkv"
if hasattr(Mapper,"HANDOVER"): Mapper.HANDOVER=sys.argv[3]=="1"
p=Phone(); w,h=p.refresh_size()
top=p._run("-s",p.serial,"shell","dumpsys activity activities 2>/dev/null | grep topResumedActivity")
if w<h or "garena" not in top: p.close(); sys.exit("game not in front")
lay=dict(aspect=w/h,speed_x=.4,speed_y=.25,fire_x=.5,fire_y=.7,fire_drag=True,glide=.06,stick=dict(x=.2,y=.7,radius=.05,keys=list("WASD")),look=dict(x=.71,y=.60),buttons=[])
rec=subprocess.Popen([str(find_scrcpy_dir()/"scrcpy.exe"),"-s",p.serial,"--no-window","--no-audio","--no-control","--video-codec=h264","--max-size=960","--video-bit-rate=8M",f"--record={out}","--time-limit=8"],env={**__import__("os").environ,"ADB":p.adb_path},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=NO_WINDOW)
time.sleep(2.5); m=Mapper(p.touch,lay); last=t0=time.perf_counter()
try:
    while (now:=time.perf_counter())-t0<3.5:
        m.mouse_move(3000*(now-last)/1920,0); last=now; m.tick(now); time.sleep(.003)
finally: m.release_all(); p.close()
rec.wait(timeout=15); c=cv2.VideoCapture(out); prev=None; d=[]
while True:
    ok,f=c.read()
    if not ok: break
    t=c.get(cv2.CAP_PROP_POS_MSEC); g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); H,W=g.shape
    g=np.float32(g[int(H*.06):int(H*.36),int(W*.30):int(W*.62)])
    if prev is not None: (dx,_),r=cv2.phaseCorrelate(prev,g,cv2.createHanningWindow(g.shape[::-1],cv2.CV_32F)); d.append((t,abs(dx)))
    prev=g
mv=[i for i,(t,x) in enumerate(d) if x>1]; d=d[mv[0]:mv[-1]+1] if mv else []
v=[x for _,x in d]; med=st.median(v) if v else 0
print(f"{label:14} {len(v)} frames, usual step {med:.1f}px, stopped frames {sum(x<med*.25 for x in v)}, jumpy frames (over 1.8x) {sum(x>med*1.8 for x in v)}, unevenness {st.pstdev(v)/med if med else 0:.2f}")
