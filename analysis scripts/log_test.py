import sys,time,ctypes,tkinter as tk,subprocess,re; sys.path.insert(0,sys.argv[1]); from testlog import TestLog; from pathlib import Path
ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
r=tk.Tk(); r.overrideredirect(True); r.attributes("-topmost",True); r.geometry("320x180+20+60"); r.configure(bg="black"); r.update()
L=TestLog(Path(sys.argv[2])/"logtest"); t=time.perf_counter(); L.start((20,60,320,180),(1920,1080)); print("start took ms",round((time.perf_counter()-t)*1000))
def pump(s):
    e=time.time()+s
    while time.time()<e: r.update(); time.sleep(.003)
pump(2); r.configure(bg="white"); r.update(); L.write("press","FLASH"); L.held(["W","A"]); pump(1); L.held([]); pump(.5); L.stop(); L.finishing.join(); r.destroy()
s=L.session; log=(s/"log.txt").read_text(); print(log); print((s/"video.srt").read_text()); print([f.name for f in s.iterdir()])
began=float(re.search(r"log time - ([\d.]+)",log)[1]); flash=float(re.search(r"([\d.]+)  press",log)[1])
o=subprocess.run(["ffprobe","-v","error","-f","lavfi","-i",f"movie='{str(s/'video.mp4').replace(chr(92),'/').replace(':',chr(92)+':')}',signalstats","-show_entries","frame=pts_time:frame_tags=lavfi.signalstats.YAVG","-of","csv=p=0"],capture_output=True,text=True)
rows=[l.split(",") for l in o.stdout.split()]; seen=next(float(a) for a,b in rows if float(b)>150); print(f"flash in video at {seen:.2f}, predicted {flash-began:.2f}, frames {len(rows)}")
