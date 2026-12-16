import sys; sys.path.insert(0,sys.argv[2])
import bench as b, statistics as st
H=lambda size,br,ll:["video_codec=h265",f"video_bit_rate={br}","max_fps=120",f"max_size={size}",ll]
C={"h265 1920 16M lowlat":H(1920,16000000,b.LL),
"  + operating-rate 240":H(1920,16000000,b.LL+",operating-rate=240"),
"h265 1920 30M lowlat":H(1920,30000000,b.LL),
"h265 1600 12M lowlat":H(1600,12000000,b.LL),
"h265 1280 10M lowlat":H(1280,10000000,b.LL)}
off,err=b.clock(); print(f"clock +-{err*500:.1f} ms"); res={n:[] for n in C}
for rnd in (list(C),list(C)[::-1]):
    for n in rnd:
        r=b.bench(C[n]); 
        if r and r[1]: res[n]+=[(x-off)*1000 for x in r[1]]
for n,v in res.items():
    if v: v.sort(); print(f"{n:24} median {st.median(v):5.1f}  p95 {v[int(len(v)*.95)]:5.1f}  frames {len(v)}")
