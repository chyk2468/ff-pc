import tkinter as tk,time,ctypes,statistics as s
ctypes.WinDLL("winmm").timeBeginPeriod(1); r=tk.Tk(); r.geometry("60x40+0+0"); t=[]
def f(): r.after(4,f); t.append(time.perf_counter())
f(); r.after(3000,r.destroy); r.mainloop(); d=sorted((b-a)*1000 for a,b in zip(t,t[1:])); print(f"app loop: median {s.median(d):.1f} ms, p99 {d[int(len(d)*.99)]:.1f}, worst {d[-1]:.1f}")
