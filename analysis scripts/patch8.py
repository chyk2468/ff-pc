import sys
B=sys.argv[1]+"/v2/keymapper/"
def edit(name,pairs):
    s=open(B+name,encoding="utf-8").read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(B+name,"w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[("layout, clock=time.perf_counter, note=","layout, note="),("        self.clock = clock\n","")])
edit("keymapper.py",[('''            self.show_windows()
        client, origin =''','''            self.show_windows()
        if self.mode in PLAYING and front and window_pid(front) == window_pid(self.phone_window):
            self.catcher.focus_force()  # a click beside the picture must not take the keys away
        client, origin =''')])
