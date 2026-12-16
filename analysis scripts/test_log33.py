"""The text log is always written; the video only when asked.  python test_log33.py <app folder>"""
import sys,tempfile,subprocess; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); import testlog
for video in (False,True):
    started=[]; real,real_run=testlog.subprocess.Popen,testlog.subprocess.run
    def no_probe(*a,**k): raise OSError
    class Fake:
        def __init__(s,*a,**k): started.append(a)
        def communicate(s,*a,**k): pass
    tmp=Path(tempfile.mkdtemp()); t=testlog.TestLog(tmp); t.end_with_us=lambda p:None; testlog.subprocess.Popen,testlog.subprocess.run=Fake,no_probe
    try: t.start((0,0,100,50),(1920,1080),video); t.write("press","E -> Gloo wall"); t.step("mouse",3,0); t.held(["E"]); t.stop()
    finally:
        if t.finishing: t.finishing.join()
        testlog.subprocess.Popen,testlog.subprocess.run=real,real_run
    s=next(tmp.iterdir()); log=(s/"log.txt").read_text(encoding="utf8")
    assert "E -> Gloo wall" in log and "Play stopped" in log and "mouse,3,0" in (s/"movement.csv").read_text(); assert bool(started)==video and ("Debug is off" in log)!=video
    if not video: assert sorted(f.name for f in s.iterdir())==["log.txt","movement.csv"]
src=(Path(sys.argv[1])/"keymapper.py").read_text(encoding="utf8"); assert 'screenheight()), self.layout["test_log"])' in src
print("log ok")
