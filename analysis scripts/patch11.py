import sys,json
B=sys.argv[1]+"/v5/keymapper/"
def edit(name,pairs):
    s=open(B+name,encoding="utf-8").read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(B+name,"w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[
('''    finger lifted, like a thumb that leaves the aim, taps and comes back. The mouse movement of that moment is kept.
''','''    finger lifted, like a thumb that leaves the aim, taps and comes back. The mouse movement of that moment is kept.
    A button set to "hold" (gloo wall, grenade) stays down until its key is released, and the mouse aims with its finger.
'''),
("    AIM_GAP = LOOK_SETTLE = 0.008  # a restart: this long lifted, then this long still\n    FIRE_SETTLE = 0.02         # longer than one game frame, so the press always lands on the fire button itself\n",
"""    AIM_GAP = 0.008            # a restart: this long lifted...
    AIM_SETTLE = 0.02          # ...then this long still. The game ignores steps in the first 18 ms (one game frame)
    LAST_STEPS = 0.014         # steps this shortly before lifting are ignored too, so they are made again afterwards
"""),
('''        self.aim = None          # {"id", "key", "x", "y", "ready"}; key is the fire key, or None for the look finger
''','''        # {"id", "key", "name", "restart", "x", "y", "ready", "steps"}; key is the button's key, or None for the look finger
        self.aim = None
'''),
('''            if button.get("aim"):
                if not (self.aim and self.aim["key"]):
                    self._lift_aim("fire started")
                    self._start_aim(now)
                continue
''','''            if self.is_aimed(button):
                if not (self.aim and self.aim["key"]):
                    self._lift_aim(f"{button['name']} pressed", now)
                    self._start_aim(now, button)
                    continue
                if button.get("aim"):
                    continue
'''),
('''                    self._lift_aim(f"tapping {button['name']}")
''','''                    self._lift_aim(f"tapping {button['name']}", now)
'''),
('''            self._lift_aim("fire released")
''','''            self._lift_aim("key released")
'''),
('''    @staticmethod
    def is_tap(button):
''','''    @staticmethod
    def is_aimed(button):
        return bool(button.get("aim") or button.get("hold") and button["x"] >= 0.5)

    @staticmethod
    def is_tap(button):
'''),
('''        if not aim and self._fire_held():
''','''        if not aim and self._aimed_held():
'''),
('''            aim["x"], aim["y"] = x, y
''','''            aim["steps"] = [s for s in aim["steps"] if now - s[0] < self.LAST_STEPS] + [(now, x - aim["x"], y - aim["y"])]
            aim["x"], aim["y"] = x, y
'''),
('''        if self.pending[0] or self.pending[1]:  # at the edge: start again
            self._lift_aim("no more room, starting again")
            self.aim_ready = now + self.AIM_GAP
''','''        if self.pending[0] or self.pending[1]:  # at the edge
            if aim["restart"]:
                self._lift_aim("no more room, starting again", now)
                self.aim_ready = now + self.AIM_GAP
            else:
                self.pending = [0.0, 0.0]  # lifting a held wall or grenade would throw it, so it stops here
'''),
('''    def _fire_held(self):
        return next((b for b in self.layout["buttons"] if b.get("aim") and b["key"] in self.held), None)
''','''    def _aimed_held(self):
        return next((b for b in self.layout["buttons"] if b.get("aim") and b["key"] in self.held), None)
'''),
('''        """Put the aiming finger down: on the fire button while its key is held, otherwise at the Look point."""
        fire = self._fire_held()
        start = fire or self.layout["look"]
        self.aim = {"id": self.FIRE if fire else self.LOOK, "key": fire["key"] if fire else None, "x": start["x"],
                    "y": start["y"], "ready": now + (self.FIRE_SETTLE if fire else self.LOOK_SETTLE)}
''','''        """Put the aiming finger down: on button, or on the fire button while its key is held, or at the Look point."""
        button = button or self._aimed_held()
        start = button or self.layout["look"]
        self.aim = {"id": self.FIRE if button else self.LOOK, "key": button["key"] if button else None,
                    "name": button["name"].lower() if button else "look", "restart": not button or bool(button.get("aim")),
                    "x": start["x"], "y": start["y"], "ready": now + self.AIM_SETTLE, "steps": []}
'''),
("    def _start_aim(self, now):\n","    def _start_aim(self, now, button=None):\n"),
('''        return "fire" if self.aim and self.aim["key"] else "look"
''','''        return self.aim["name"] if self.aim else "look"
'''),
('''    def _lift_aim(self, why):
        if self.aim:
''','''    def _lift_aim(self, why, now=None):
        """With now, the last steps, which the game will not see, go back to pending for the next finger."""
        if self.aim:
            if now is not None:
                for at, dx, dy in self.aim["steps"]:
                    if now - at < self.LAST_STEPS:
                        self.pending[0] += dx
                        self.pending[1] += dy
'''),
])

edit("settings.py",[('"stays pressed while you hold the key. The camera may stand still meanwhile."','"stays pressed while you hold the key and the mouse aims it. Let go to use it."')])
edit("keymapper.py",[('"grenade" in button["name"].lower())  # cooking a grenade needs a held button','any(w in button["name"].lower() for w in ("grenade", "wall")))  # held to aim, used on release')])
p=B+"layouts/free-fire.json"; d=json.load(open(p,encoding="utf-8"))
for b in d["buttons"]:
    if b["key"]=="E" and b["name"]=="New":
        if b["y"]<.85: b["name"]="Gloo wall"; b["hold"]=True
        else: b["name"]="Crouch with wall"
json.dump(d,open(p,"w",encoding="utf-8"),indent=2,ensure_ascii=False); print([(b["name"],b["hold"],round(b["x"],3),round(b["y"],3)) for b in d["buttons"] if b["key"]=="E"])
