import sys
B=sys.argv[1]+"/v4/keymapper/"
def edit(name,pairs):
    s=open(B+name,encoding="utf-8").read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(B+name,"w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[
('''    """One key is one finger: press is touch down, release is touch up. No macros.
''','''    """One key is one touch on its button. No macros.
'''),
('''    With the mouse unlocked, the left button is a finger at the pointer instead.
''','''    The same goes for the other buttons on the right half of the screen. While one is held the camera mostly stands still,
    and after a weapon button the look finger stays dead until it touches again. So they get a short tap, with the look
    finger lifted, like a thumb that leaves the aim, taps and comes back. The mouse movement of that moment is kept.
    With the mouse unlocked, the left button is a finger at the pointer instead.
'''),
('''    LOOK_NEAR_EDGE = 0.12 ''','''    TAP = 0.04                 # seconds a tapped button is down: at least two game frames, so it always counts
    LOOK_NEAR_EDGE = 0.12 '''),
('''        self.stick = None        # {''','''        self.taps = []           # (time to lift, finger) of buttons being tapped right now
        self.stick = None        # {'''),
('''        for button in buttons:
            if button.get("aim"):
                if not (self.aim and self.aim["key"]):
                    self._lift_aim("fire started")
                    self._start_aim(time.perf_counter() if now is None else now)
                continue
            self.next_pointer += 1
            finger = self.next_pointer, button["x"], button["y"]
            self.fingers.setdefault(key, []).append(finger)
            self.send(DOWN, *finger)
''','''        now = time.perf_counter() if now is None else now
        for button in buttons:
            if button.get("aim"):
                if not (self.aim and self.aim["key"]):
                    self._lift_aim("fire started")
                    self._start_aim(now)
                continue
            self.next_pointer += 1
            finger = self.next_pointer, button["x"], button["y"]
            if self.is_tap(button):
                if self.aim and not self.aim["key"]:
                    self._lift_aim(f"tapping {button['name']}")
                self.taps.append((now + self.TAP, finger))
            else:
                self.fingers.setdefault(key, []).append(finger)
            self.send(DOWN, *finger)
'''),
('''        for finger in self.fingers.pop(key, []):
            self.send(UP, *finger)
''','''        for finger in self.fingers.pop(key, []):
            self.send(UP, *finger)
            if finger[1] >= 0.5 and self.aim and not self.aim["key"]:
                self._lift_aim("button released")  # it may have gone dead while the button was held

    @staticmethod
    def is_tap(button):
        return button["x"] >= 0.5 and not button.get("hold") and not button.get("aim")

    def _tick_taps(self, now):
        ended = [tap for tap in self.taps if now >= tap[0]]
        for tap in ended:
            self.taps.remove(tap)
            self.send(UP, *tap[1])
        if ended and not self.taps:
            self.aim_ready = now + self.AIM_GAP
'''),
("        self._tick_aim(now)\n","        self._tick_taps(now)\n        self._tick_aim(now)\n"),
('''        aim = self.aim
        if not aim and self._fire_held():
''','''        aim = self.aim
        if self.taps:
            return  # the camera would not follow now; the movement waits in pending
        if not aim and self._fire_held():
'''),
('''        self.release_mouse()
        for key in list(self.held):
''','''        self.release_mouse()
        for _, finger in self.taps:
            self.send(UP, *finger)
        self.taps = []
        for key in list(self.held):
'''),
])
edit("testlog.py",[
('''Each play session gets its own folder. video.srt shows''','''Each play session gets its own folder. movement.csv has every touch and every mouse step. video.srt shows'''),
('''        self.start_time = self.flushed = time.perf_counter()
''','''        self.steps = (self.session / "movement.csv").open("w", encoding="utf-8")
        self.steps.write("seconds,what,finger or right,x or down,y\\n")
        self.start_time = self.flushed = time.perf_counter()
'''),
('''    def held(self, keys):
''','''    def step(self, what, *values):
        """One touch or one mouse step, with its exact time."""
        with self.lock:
            if self.file:
                self.steps.write(f"{time.perf_counter() - self.start_time:.4f},{what}," + ",".join(f"{v:.4f}".rstrip("0").rstrip(".") for v in values) + "\\n")

    def held(self, keys):
'''),
('''            self.file.close()
            self.file = None
''','''            self.file.close()
            self.steps.close()
            self.file = None
'''),
])
edit("settings.py",[
('''        if direction is None:
            self._button(line, "x",''','''        if direction is None and item["x"] >= 0.5 and not item.get("aim"):
            # the camera stands still while a button on the right half is held, so a short tap is the normal way
            press = self._button(line, "hold" if item.get("hold") else "tap", lambda: self._tap_or_hold(item, press), bg=CARD, width=3,
                                 fg=ACCENT if item.get("hold") else MUTED)
            press.pack(side="left")
        if direction is None:
            self._button(line, "x",'''),
('''    def _remove(self, item):
''','''    def _tap_or_hold(self, item, press):
        item["hold"] = not item.get("hold")
        press.configure(text="hold" if item["hold"] else "tap", fg=ACCENT if item["hold"] else MUTED)
        self.app.save()
        self.note.configure(text=f"{item['name']}: " + ("stays pressed while you hold the key. The camera may stand still meanwhile."
                                                         if item["hold"] else "a short tap, so the camera keeps following the mouse."))

    def _remove(self, item):
'''),
])
s=open(B+"keymapper.py",encoding="utf-8").read(); i=s.index("        client, origin = wintypes.RECT(), wintypes.POINT()\n"); j=s.index("        self.root.after(300, self.follow)\n")
body=s[i:j]; s=s[:i]+"        self.fit()\n"+s[j:]
s=s.replace("    def place_bar(self):\n",'''    def fit(self):
        """Lay the overlay exactly over the phone picture."""
'''+body+"\n    def place_bar(self):\n",1)
open(B+"keymapper.py","w",encoding="utf-8",newline="\n").write(s)
edit("keymapper.py",[
('''            w, h = self.phone.refresh_size()
''','''            w, h = self.phone.refresh_size()
            self.fit()
'''),
("self.mapper = Mapper(self.phone.touch, self.layout, note=self.note)","self.mapper = Mapper(self.send, self.layout, note=self.note)"),
('''    def note(self, kind, text):
''','''    def send(self, action, pointer, x, y):
        self.phone.touch(action, pointer, x, y)
        self.log.step(("down", "up", "move")[action], pointer, x, y)

    def note(self, kind, text):
'''),
('''            self.mapper.mouse_move(dx / self.rect[2], dy / self.rect[2])
''','''            self.mapper.mouse_move(dx / self.rect[2], dy / self.rect[2])
            self.log.step("mouse", dx, dy)
'''),
('''                button["aim"] = True  # the mouse aims with this button's finger while its key is held
''','''                button["aim"] = True  # the mouse aims with this button's finger while its key is held
    for button in layout["buttons"]:
        button.setdefault("hold", "grenade" in button["name"].lower())  # cooking a grenade needs a held button
'''),
('item = {"name": "New", "key": "", "x": x, "y": y}','item = {"name": "New", "key": "", "x": x, "y": y, "hold": False}'),
('''            self.mapper.pointer = None
''','''            self.mapper.pointer = None
            self.mapper.taps = []
'''),
])
