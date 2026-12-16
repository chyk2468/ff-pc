import sys,ctypes,tkinter as tk
ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
from PIL import Image,ImageTk
r=tk.Tk(); r.title("KeyTest Screen"); r.overrideredirect(True); r.geometry("1920x1080+0+0"); r.attributes("-topmost",True); r.configure(bg="black")
im=ImageTk.PhotoImage(Image.open(sys.argv[1]).convert("RGB").resize((1920,881))); tk.Label(r,image=im,bd=0).place(x=0,y=99); r.after(40000,r.destroy); r.mainloop()
