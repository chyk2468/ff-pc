import sys,time,subprocess,re; sys.path.insert(0, sys.argv[1])
from touch import *
t=time.time(); p=Phone(); print("connected in %.1fs"%(time.time()-t), "size", p.refresh_size())
if p.size[0]<p.size[1]: p.close(); sys.exit("portrait, not testing")
top=p._run("-s",p.serial,"shell","dumpsys activity activities 2>/dev/null | grep topResumedActivity"); print(top.strip())
if "ffi" not in top: p.close(); sys.exit("game not in front, not testing")
A=(650/2576,830/1182); B=(1850/2576,700/1182)
p.touch(DOWN,101,*A); p.touch(DOWN,102,*B); time.sleep(.08); p.touch(UP,102,*B); p.touch(UP,101,*A); time.sleep(.3)
out=p._run("-s",p.serial,"shell","dumpsys input 2>/dev/null")
for l in [l for l in out.splitlines() if "MotionEvent(deviceId=-1" in l][-5:]:
    print(re.search(r"action=\w+(\(\d\))?",l)[0], re.search(r"source=\w+",l)[0], re.findall(r"pointers=\[.*?\]",l))
print("server alive", p.server.poll() is None); p.close()
