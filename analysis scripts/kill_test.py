import sys,subprocess,time,os
if len(sys.argv)>3:
    sys.path.insert(0,sys.argv[1]); from testlog import TestLog
    L=TestLog(sys.argv[2]+"/killtest"); L.start((20,60,320,180),(1920,1080)); print(L.video.pid,flush=True); time.sleep(60)
p=subprocess.Popen([sys.executable,__file__,sys.argv[1],sys.argv[2],"child"],stdout=subprocess.PIPE,text=True); pid=int(p.stdout.readline()); time.sleep(2)
alive=lambda: str(pid) in subprocess.run(["tasklist","/FI",f"PID eq {pid}"],capture_output=True,text=True).stdout
a=alive(); p.kill(); p.wait(); time.sleep(1); b=alive(); print("recorder running before the kill:",a," after the app was killed:",b); assert a and not b
