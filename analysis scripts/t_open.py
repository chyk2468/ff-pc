import sys,json,math,subprocess,pathlib,tempfile,time; sys.path.insert(0,sys.argv[1]); import keymapper as k; from touch import *
# the options reach the phone screen file unchanged; Free Fire opens it exactly as before
d=pathlib.Path(tempfile.mkdtemp())/"a b"; (d/"keymapper").mkdir(parents=True); (d/"Phone Screen.bat").write_text('@echo off\r\necho [%*]> "%~dp0out.txt"\r\n'); real=k.HERE; k.HERE=d/"keymapper"; n=[0]
k.user32=type("U",(),{"FindWindowW":staticmethod(lambda a,b:(n.__setitem__(0,n[0]+1) or n[0]>1))})
for name in("real-cricket","free-fire"):
    n[0]=0; k.wait_for_phone_window(k.load_layout(real/f"layouts/{name}.json").get("phone_screen",())); time.sleep(.5); print(name,"->",(d/"out.txt").read_text().strip())
# time from pressing a direction until it is fully set
for v in sys.argv[2:]:
    L=json.load(open(v+"/layouts/real-cricket.json")); w=[]
    for start in range(4):
        T=[1.0]; e=[]; m=Mapper(lambda *a:e.append((T[0],)+a),dict(L)); m.tick(1.0); T[0]=1+start*.001; m.key_down("W",T[0]); t0=T[0]; T[0]=1.0
        for _ in range(60): T[0]+=.004; m.tick(T[0])
        w.append(next(x[0] for x in e if x[2]==1 and abs(x[4]-L["stick"]["y"])>L["stick"]["radius"]*2.2296*.99)-t0)
    print(v[-3:],"direction fully set after %.0f ms"%(1000*sum(w)/4))
