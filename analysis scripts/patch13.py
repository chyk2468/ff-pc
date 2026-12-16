import sys,json
B=sys.argv[1]+"/v6/keymapper/"
def edit(name,pairs):
    s=open(B+name,encoding="utf-8").read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(B+name,"w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[
('''                if self.aim and not self.aim["key"]:
                    self._lift_aim(f"tapping''','''                if self.aim and not self.aim["key"] and not button.get("keeps_camera"):
                    self._lift_aim(f"tapping'''),
('''        if ended and not self.taps:
            self.aim_ready = now + self.AIM_GAP
''','''        if ended and not self.taps:
            self.aim_ready = now + self.AIM_GAP
            if self.aim:  # it stayed down; the game follows it again from the next frame on
                self.aim["ready"] = max(self.aim["ready"], now + self.AIM_SETTLE)
'''),
('''    A button set to "hold"''','''    After Jump the look finger works again by itself, so there it stays down ("keeps_camera").
    A button set to "hold"'''),
])
edit("keymapper.py",[('''    for button in layout["buttons"]:
        button.setdefault("hold",''','''    for button in layout["buttons"]:
        button.setdefault("keeps_camera", button["name"] == "Jump")
        button.setdefault("hold",''')])
