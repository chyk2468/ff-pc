import sys,time,struct,socket,random,subprocess,statistics as st,re; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from touch import *
adb=find_adb(); R="/data/local/tmp/keymapper-server.jar"
def run(*a): return subprocess.run([adb,"-d",*a],capture_output=True,text=True,errors="replace",creationflags=NO_WINDOW).stdout
def clock():
    sh=subprocess.Popen([adb,"-d","shell"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1,creationflags=NO_WINDOW)
    tag="kmclk%d"%random.randrange(9999); m=[]
    for i in range(25):
        t0=time.perf_counter(); sh.stdin.write(f"log -t {tag} n{i}; echo ok\n"); sh.stdin.flush()
        while "ok" not in sh.stdout.readline(): pass
        m.append((time.perf_counter()-t0,(t0+time.perf_counter())/2)); time.sleep(.02)
    sh.stdin.close(); out=run("logcat","-d","-v","monotonic","-s",tag)
    ts={int(x[1]):float(x[0]) for x in re.findall(r"^\s*(\d+\.\d+).*: n(\d+)\s*$",out,re.M)}
    best=min((m[i][0],i) for i in ts); return m[best[1]][1]-ts[best[1]], best[0]
def recvn(s,n):
    b=bytearray()
    while len(b)<n:
        c=s.recv(n-len(b))
        if not c: raise EOFError
        b+=c
    return bytes(b)
def bench(opts,secs=4):
    scid=f"{random.getrandbits(31):08x}"; port=run("forward","tcp:0",f"localabstract:scrcpy_{scid}").strip()
    sv=subprocess.Popen([adb,"-d","shell",f"CLASSPATH={R}","app_process","/","com.genymobile.scrcpy.Server",SERVER_VERSION,f"scid={scid}","log_level=info","audio=false","control=false","tunnel_forward=true","cleanup=false","send_device_meta=false",*opts],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=NO_WINDOW)
    try:
        for _ in range(50):
            s=socket.create_connection(("127.0.0.1",int(port)),timeout=3)
            try:
                if s.recv(1): break
            except OSError: pass
            s.close(); time.sleep(.1)
        s.settimeout(5); codec=recvn(s,4); lat=[];sz=[];size=None;end=None
        while end is None or time.perf_counter()<end:
            h=recvn(s,12); pts,n=struct.unpack(">QI",h)
            if pts>>63: size=struct.unpack(">II",h[4:]); continue
            assert n<8_000_000,(codec,h); recvn(s,n); t=time.perf_counter()
            if pts>>62&1: continue
            if end is None: end=t+secs+.5; start=t
            if t-start>.5: lat.append(t-(pts&((1<<61)-1))/1e6); sz.append(n)
        return size,lat,sz
    except Exception as e:
        print("  failed:",repr(e)); sv.kill(); print("  ",sv.stdout.read().decode(errors="replace")[-400:]); return None
    finally:
        s.close(); sv.kill(); run("forward","--remove",f"tcp:{port}")
LL="video_codec_options=priority=0,latency=1,max-bframes=0,vendor.qti-ext-enc-low-latency.enable=1"
C={"now: h265 full 24M":["video_codec=h265","video_bit_rate=24000000","max_fps=120"],
"h265 1920 16M":["video_codec=h265","video_bit_rate=16000000","max_fps=120","max_size=1920"],
"h264 1920 16M":["video_codec=h264","video_bit_rate=16000000","max_fps=120","max_size=1920"],
"h265 1920 16M lowlat":["video_codec=h265","video_bit_rate=16000000","max_fps=120","max_size=1920",LL],
"h264 1920 16M lowlat":["video_codec=h264","video_bit_rate=16000000","max_fps=120","max_size=1920",LL],
"h264 1600 12M lowlat":["video_codec=h264","video_bit_rate=12000000","max_fps=120","max_size=1600",LL]}
if __name__=="__main__":
    off,err=clock(); print(f"clock matched to about +-{err*500:.1f} ms")
    res={n:[] for n in C}; meta={}
    for rnd in (list(C),list(C)[::-1]):
        for n in rnd:
            r=bench(C[n])
            if r and r[1]: res[n]+= [(x-off)*1000 for x in r[1]]; meta[n]=(r[0],len(r[1])/4,sum(r[2])*8/4/1e6)
    for n,v in res.items():
        if v: v.sort(); print(f"{n:24} median {st.median(v):5.1f} ms  p95 {v[int(len(v)*.95)]:5.1f}  {meta[n]}")
