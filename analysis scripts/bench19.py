"""Picture delay, phone to PC, from packet timestamps only: packets are counted and thrown away, never decoded or saved.
python bench19.py <keymapper folder>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench as b, statistics as st
H=lambda c,size,br,extra="",fps=120:[f"video_codec={c}",f"video_bit_rate={br}",f"max_fps={fps}",f"max_size={size}",b.LL+extra]
C={"now: h265 1920 16M":H("h265",1920,16000000),"h264 1920 16M":H("h264",1920,16000000),"h265 1600 12M":H("h265",1600,12000000),"h264 1600 12M":H("h264",1600,12000000),"h265 1280 8M":H("h265",1280,8000000),"h264 1280 8M":H("h264",1280,8000000)}
off,err=b.clock(); print(f"clock matched to about +-{err*500:.1f} ms",flush=True); res={n:[] for n in C}; fps={}
for rnd in (list(C),list(C)[::-1]):
    for n in rnd:
        r=b.bench(C[n],3)
        if r and r[1]: res[n]+=[(x-off)*1000 for x in r[1]]; fps.setdefault(n,[]).append(len(r[1])/3)
for n,v in res.items():
    if v: v.sort(); print(f"{n:20} median {st.median(v):5.1f} ms  fastest 10% {v[len(v)//10]:5.1f}  slowest 5% {v[int(len(v)*.95)]:5.1f}  pictures per second {[round(x) for x in fps[n]]}")
