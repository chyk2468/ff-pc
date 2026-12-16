import sys
B=sys.argv[1]+"/v3/keymapper/"
def edit(name,pairs):
    s=open(B+name,encoding="utf-8").read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(B+name,"w",encoding="utf-8",newline="\n").write(s)
s=open(B+"touch.py",encoding="utf-8").read(); i=s.index("    def _tick_look(self, now):"); j=s.index("    def release_mouse(self):")
s=s[:i]+'''    def _tick_aim(self, now):
        dx, dy = self.pending
        left, right, top, bottom = self.AIM_AREA
        aim = self.aim
        if not (dx or dy):
            if aim and not aim["key"]:  # the fire finger stays down for as long as its key does
                still = now - self.aim_last
                room = min(aim["x"] - left, right - aim["x"], aim["y"] - top, bottom - aim["y"])
                if still > self.LOOK_IDLE or (room < self.LOOK_NEAR_EDGE and still > self.LOOK_PAUSE):
                    self._lift_aim("mouse stopped")
            return
        self.aim_last = now
        if not aim:
            if now >= self.aim_ready:
                self._start_aim(now)
            return
        if now < aim["ready"]:
            return  # the movement waits in pending, so none of it is lost
        x = min(right, max(left, aim["x"] + dx))
        y = min(bottom, max(top, aim["y"] + dy))
        rest_x, rest_y = aim["x"] + dx - x, aim["y"] + dy - y
        self.pending = [rest_x if abs(rest_x) > 1e-9 else 0.0, rest_y if abs(rest_y) > 1e-9 else 0.0]
        if (x, y) != (aim["x"], aim["y"]):
            aim["x"], aim["y"] = x, y
            self.send(MOVE, aim["id"], x, y)
        if self.pending[0] or self.pending[1]:  # at the edge: start again
            self._lift_aim("no more room, starting again")
            self.aim_ready = now + self.AIM_GAP

    def _start_aim(self, now):
        """Put the aiming finger down: on the fire button while its key is held, otherwise at the Look point."""
        fire = next((b for b in self.layout["buttons"] if b.get("aim") and b["key"] in self.held), None)
        start = fire or self.layout["look"]
        self.aim = {"id": self.FIRE if fire else self.LOOK, "key": fire["key"] if fire else None, "x": start["x"],
                    "y": start["y"], "ready": now + (self.FIRE_SETTLE if fire else self.LOOK_SETTLE)}
        self.send(DOWN, self.aim["id"], self.aim["x"], self.aim["y"])
        self.note("camera", f"{self.aim_name()} finger down at {self.aim['x']:.2f}, {self.aim['y']:.2f}")

    def aim_name(self):
        return "fire" if self.aim and self.aim["key"] else "look"

    def _lift_aim(self, why):
        if self.aim:
            self.note("camera", f"{self.aim_name()} finger up at {self.aim['x']:.2f}, {self.aim['y']:.2f}: {why}")
            self.send(UP, self.aim["id"], self.aim["x"], self.aim["y"])
        self.aim = None

'''+s[j:]
open(B+"touch.py","w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[
('''    The joystick glides like a thumb. The mouse always moves the look finger, whatever else is pressed: buttons,
    Fire included, only go down and up. With the mouse unlocked, the left button is a finger at the pointer instead.
''','''    The joystick glides like a thumb. The mouse moves one aiming finger, and there is never a second one: while Fire is
    held, the game turns the camera only with the finger it believes is on the fire button. With a look finger down as
    well it often picks the wrong one, and the camera locks for the whole shot (measured in the test logs: 1% locked with
    one finger, 26% with two). So the look finger lifts when Fire goes down, and the fire finger does the aiming.
    With the mouse unlocked, the left button is a finger at the pointer instead.
'''),
("    STICK, LOOK, POINTER = 1, 2, 3\n","    STICK, LOOK, POINTER, FIRE = 1, 2, 3, 4\n"),
("where the look finger may travel. Never","where the aiming finger may travel. Never"),
("    LOOK_GAP = LOOK_SETTLE = 0.008  # a restart: this long lifted, then this long still\n","""    AIM_GAP = LOOK_SETTLE = 0.008  # a restart: this long lifted, then this long still
    FIRE_SETTLE = 0.02         # longer than one game frame, so the press always lands on the fire button itself
"""),
('''        self.look = None         # {"x", "y", "ready"}
''','''        self.aim = None          # {"id", "key", "x", "y", "ready"}; key is the fire key, or None for the look finger
'''),
("self.look_last = self.look_ready = 0.0","self.aim_last = self.aim_ready = 0.0"),
("# mouse movement still to be given to the look finger","# mouse movement still to be given to the aiming finger"),
('''        for button in buttons:
            self.next_pointer += 1
''','''        for button in buttons:
            if button.get("aim"):
                if not (self.aim and self.aim["key"]):
                    self._lift_aim("fire started")
                    self._start_aim(time.perf_counter() if now is None else now)
                continue
            self.next_pointer += 1
'''),
("    def key_down(self, key):\n","    def key_down(self, key, now=None):\n"),
('''        for finger in self.fingers.pop(key, []):
''','''        if self.aim and self.aim["key"] == key:
            self._lift_aim("fire released")
        for finger in self.fingers.pop(key, []):
'''),
("        self._tick_look(now)\n","        self._tick_aim(now)\n"),
('        self._lift_look("mouse unlocked or play stopped")\n','        self._lift_aim("mouse unlocked or play stopped")\n'),
])
edit("keymapper.py",[
('''    for button in layout["buttons"]:
        button.pop("drag", None)
''','''    for button in layout["buttons"]:
        button.pop("drag", None)
    if not any(button.get("aim") for button in layout["buttons"]):
        for button in layout["buttons"]:
            if button["name"] == "Fire":
                button["aim"] = True  # the mouse aims with this button's finger while its key is held
'''),
("self.mapper.stick = self.mapper.look = None","self.mapper.stick = self.mapper.aim = None"),
('''            look = self.mapper.look
            place = f"look finger at {look['x']:.2f}, {look['y']:.2f}" if look else "look finger restarting"
''','''            aim = self.mapper.aim
            place = f"{self.mapper.aim_name()} finger at {aim['x']:.2f}, {aim['y']:.2f}" if aim else "aiming finger restarting"
'''),
])
