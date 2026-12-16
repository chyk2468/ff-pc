import sys,time,subprocess,threading; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from pathlib import Path
from touch import *
import keymapper as k
S=sys.argv[2]; p=Phone(); lay=k.load_layout(Path(sys.argv[1])/"layouts/free-fire.json")
def shot(n):
    open(f"{S}/{n}.png","wb").write(subprocess.run([p.adb_path,"-s",p.serial,"exec-out","screencap","-p"],capture_output=True,creationflags=NO_WINDOW).stdout)
try:
    w,h=p.refresh_size(); lay["aspect"]=w/h; print("size",p.size)
    top=p._run("-s",p.serial,"shell","dumpsys activity activities 2>/dev/null | grep topResumedActivity")
    if w<h or "garena" not in top: sys.exit("game not in front, stopped")
    m=Mapper(p.touch,lay)
    def run(sec,dy=0):
        end=time.perf_counter()+sec
        while time.perf_counter()<end:
            if dy: m.mouse_move(0,dy)
            m.tick(time.perf_counter()); time.sleep(.004)
    m.key_down("W"); t=threading.Thread(target=shot,args=("live_move",)); run(.25,.0012); t.start()
    while t.is_alive(): run(.02,.0012)
    m.release_all(); time.sleep(.5)
    t=threading.Thread(target=shot,args=("live_punch",)); m.key_down("Left click"); t.start(); time.sleep(.12); m.key_up("Left click"); t.join()
    time.sleep(.4); shot("live_after")
finally:
    p.close()
