import sys
B=sys.argv[1]+"/v6/keymapper/"
def edit(name,pairs):
    s=open(B+name,encoding="utf-8").read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(B+name,"w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[
("    LOOK_NEAR_EDGE = 0.12 ","""    DEAD_ZONE = 0.0144         # the game swallows the first movement of every new look finger: about 50 of 2772 pixels,
                               # measured as 38 to 60. The first step is made this much longer (40), so it never overshoots
    LOOK_NEAR_EDGE = 0.12 """),
("    LOOK_PAUSE = 0.05 ","    LOOK_PAUSE = 0.12 "),
("    LOOK_IDLE = 1.5\n","    LOOK_IDLE = 10\n"),
('''        x = min(right, max(left, aim["x"] + dx))
''','''        if aim["extra"] and (dx or dy):
            length = math.hypot(dx, dy / self.layout["aspect"])
            aim["x"] += dx / length * aim["extra"]
            aim["y"] += dy / length * aim["extra"]
            aim["extra"] = 0.0
        x = min(right, max(left, aim["x"] + dx))
'''),
('"lift": None, "steps": []}','"lift": None, "steps": [],\n                    "extra": 0.0 if button else self.DEAD_ZONE}'),
('"ready", "lift", "steps"}','"ready", "lift", "steps", "extra"}'),
])
edit("keymapper.py",[
('''        self._button(top, "Exit", self.close)
''','''        self.debug_button = self._button(top, "", self.toggle_debug)
        self._button(top, "Exit", self.close)
'''),
('''    def say(self, text):
''','''    def toggle_debug(self):
        self.layout["test_log"] = not self.layout["test_log"]
        self.save()
        self.show_debug()
        self.say("Debug is on: the next play is recorded in the Test logs folder." if self.layout["test_log"]
                 else "Debug is off: nothing is recorded while you play.")

    def show_debug(self):
        on = self.layout["test_log"]
        self.debug_button.configure(text="Debug: on" if on else "Debug: off", bg="#b3261e" if on else "#2b313a")

    def say(self, text):
'''),
('''        if mode == "edit":
            self.tools.pack(side="left", padx=(14, 0))
''','''        self.show_debug()
        if mode == "edit":
            self.tools.pack(side="left", padx=(14, 0))
'''),
('''        _, _, w, h = self.rect
        for item in self.items():
''','''        _, _, w, h = self.rect
        if self.mode in PLAYING and self.layout["test_log"]:
            self.canvas.create_text(8, 8, text="REC", anchor="nw", fill="#ff3b30", font=("Segoe UI", 11, "bold"))
        for item in self.items():
'''),
])
edit("settings.py",[
('"Save a test log and video while playing")','"Debug: save a test log and video while playing")'),
('''        def changed():
            target[name] = value.get()
            self.app.save()
''','''        def changed():
            target[name] = value.get()
            self.app.save()
            self.app.show_debug()
'''),
])
