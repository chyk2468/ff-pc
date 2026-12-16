import sys
B=sys.argv[1]+"/v2/keymapper/"
def edit(name, pairs, cuts=()):
    p=B+name; s=open(p,encoding="utf-8").read()
    for a,b,new in cuts:
        assert s.count(a)==1 and s.count(b)>=1,(name,a,b); i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    open(p,"w",encoding="utf-8",newline="\n").write(s)
edit("touch.py",[
('''    The joystick glides like a thumb, and the mouse moves either the look finger or, while firing, the fire finger.
''','''    The joystick glides like a thumb. The mouse always moves the look finger, whatever else is pressed: buttons,
    Fire included, only go down and up. With the mouse unlocked, the left button is a finger at the pointer instead.
'''),
('    STICK, LOOK = 1, 2\n','    STICK, LOOK, POINTER = 1, 2, 3\n'),
('''    SETTLE = 0.025             # a new finger stays still this long: if it moves in the same game frame, the game
                               # thinks it started at the moved position, and the joystick base ends up off-centre
''','''    SETTLE = 0.025             # the joystick finger stays still this long: if it moves in the same game frame, the game
                               # thinks it started at the moved position, and the joystick base ends up off-centre
'''),
('where the look and fire fingers may travel.','where the look finger may travel.'),
('''    LOOK_GAP = 0.016           # seconds lifted, so the game notices the new touch
''','''    LOOK_GAP = LOOK_SETTLE = 0.008  # a restart: this long lifted, then this long still
'''),
('# key -> one {"id", "x", "y", "ready", "drag"} for each button with that key','# key -> one (pointer, x, y) for each button with that key'),
('        self.look = None         # {"x", "y", "from", "ready"}\n','        self.look = None         # {"x", "y", "ready"}\n        self.pointer = None      # (x, y) of the free mouse finger\n'),
('''        self.drag_pending = [0.0, 0.0]  # the same for the fire finger
''',''),
('''            finger = {"id": self.next_pointer, "x": button["x"], "y": button["y"], "ready": self.clock() + self.SETTLE,
                      "drag": bool(button.get("drag") and self.layout["fire_drag"])}
            if finger["drag"]:
                self.drag_pending = [0.0, 0.0]
                self._lift_look("fire started")  # the fire finger aims now
            self.fingers.setdefault(key, []).append(finger)
            self.send(DOWN, finger["id"], finger["x"], finger["y"])
''','''            finger = self.next_pointer, button["x"], button["y"]
            self.fingers.setdefault(key, []).append(finger)
            self.send(DOWN, *finger)
'''),
('''            self.send(UP, finger["id"], finger["x"], finger["y"])
''','''            self.send(UP, *finger)
'''),
('''        target, name = (self.drag_pending, "fire") if self._drag_finger() else (self.pending, "speed")
        target[0] += dx * self.layout[f"{name}_x"]
        target[1] += dy * self.layout[f"{name}_y"] * self.layout["aspect"]
''','''        self.pending[0] += dx * self.layout["speed_x"]
        self.pending[1] += dy * self.layout["speed_y"] * self.layout["aspect"]

    def pointer_down(self, x, y):
        self.pointer_up()
        self.pointer = x, y
        self.send(DOWN, self.POINTER, x, y)
        self.note("pointer", f"finger down at {x:.2f}, {y:.2f}")

    def pointer_move(self, x, y):
        if self.pointer and (x, y) != self.pointer:
            self.pointer = x, y
            self.send(MOVE, self.POINTER, x, y)

    def pointer_up(self):
        if self.pointer:
            self.send(UP, self.POINTER, *self.pointer)
            self.note("pointer", f"finger up at {self.pointer[0]:.2f}, {self.pointer[1]:.2f}")
            self.pointer = None
'''),
('        self._tick_drag(now)\n',''),
('''                travelled = max(abs(self.look["x"] - self.look["from"][0]), abs(self.look["y"] - self.look["from"][1]))
                # only after a real turn: small careful aiming must not restart at every little pause
                if still > self.LOOK_IDLE or (room < self.LOOK_NEAR_EDGE < travelled and still > self.LOOK_PAUSE):
''','''                if still > self.LOOK_IDLE or (room < self.LOOK_NEAR_EDGE and still > self.LOOK_PAUSE):
'''),
('''                x, y = self._look_start(dx)
                self.look = {"x": x, "y": y, "from": (x, y), "ready": now + self.SETTLE}
''','''                x, y = self.layout["look"]["x"], self.layout["look"]["y"]
                self.look = {"x": x, "y": y, "ready": now + self.LOOK_SETTLE}
'''),
('''    def release_all(self):
        for key in list(self.held):
            self.key_up(key)
''','''    def release_mouse(self):
        """Lift everything the mouse does, and leave the keyboard alone."""
        for key in [k for k in self.held if k.endswith("click")]:
            self.key_up(key)
        self.pointer_up()
        self._lift_look("mouse unlocked or play stopped")
        self.pending = [0.0, 0.0]

    def release_all(self):
        self.release_mouse()
        for key in list(self.held):
            self.key_up(key)
'''),
('''            self.stick = None
        self._lift_look("play stopped")
        self.pending, self.drag_pending = [0.0, 0.0], [0.0, 0.0]''','''            self.stick = None'''),
],cuts=[('    def _drag_finger(self):','    def mouse_move(self',''),('    def _tick_drag(self, now):','    def _tick_look(self, now):','')])
edit("settings.py",[
('''FIRE = [("fire_x", "Fire drag left / right (X)", 0.02, 3.0, 0.01, speed), ("fire_y", "Fire drag up / down (Y)", 0.02, 3.0, 0.01, speed)]
''',''),
('"Lower is slower. Fire drag is used while you hold the fire key."','"Lower is slower. The same speed is used everywhere, also while firing."'),
('''        for row in FIRE:
            self._slider(camera, layout, *row)
        self._switch(camera, layout, "fire_drag", "Drag the fire button with the mouse")
''',''),
])
edit("keymapper.py",[
('**{111 + n: f"F{n}" for n in range(1, 7)}}','**{111 + n: f"F{n}" for n in range(2, 7)}}'),
('HOTKEYS = {118: "settings", 119: "edit", 120: "play"}  # F7, F8, F9','HOTKEYS = {112: "play", 118: "settings", 119: "edit"}  # F1, F7, F8\nPLAYING = ("play", "free")  # mouse locked to the camera, and mouse unlocked; the keys work in both'),
('"fire_drag": True, "fire_x": 0.4, "fire_y": 0.4, "raw_mouse": True,\n','"raw_mouse": True,\n'),
('''    if not any("drag" in button for button in layout["buttons"]):
        for button in layout["buttons"]:
            if button["name"] == "Fire":
                button["drag"] = True  # the mouse drags this finger while its key is held
''','''    for name in ("fire_drag", "fire_x", "fire_y"):  # from when the mouse dragged the fire button
        layout.pop(name, None)
    for button in layout["buttons"]:
        button.pop("drag", None)
'''),
('"Play (F9)"','"Play (F1)"'),
('''        if self.mode == "play" or isinstance(error, OSError):
            self.mapper.held.clear()
''','''        if self.mode in PLAYING or isinstance(error, OSError):
            self.mapper.held.clear()
            self.mapper.pointer = None
'''),
('if not in_front and self.mode == "play":','if not in_front and self.mode in PLAYING:'),
('''                 "play": (self.hud, self.catcher),
''','''                 "play": (self.hud, self.catcher), "free": (self.hud, self.catcher),
'''),
('"The mouse works like a finger. F8 = edit keys, F9 = play."','"The mouse works like a finger. F1 = play, F8 = edit keys."'),
('''            self.center = self.rect[0] + self.rect[2] // 2, self.rect[1] + self.rect[3] // 2
            user32.SetCursorPos(*self.center)
            self.raw.take()  # forget movement from before play started
''','''            self.center_mouse()
'''),
('''    def _listen_hotkeys(self):
''','''    def center_mouse(self):
        self.center = self.rect[0] + self.rect[2] // 2, self.rect[1] + self.rect[3] // 2
        user32.SetCursorPos(*self.center)
        self.raw.take()  # forget movement from before this moment

    def toggle_lock(self):
        """F1 while playing: the mouse turns the camera, or it is a free pointer. Keys stay pressed through the switch."""
        self.mapper.release_mouse()
        self.mode = "free" if self.mode == "play" else "play"
        self.catcher.configure(cursor="none" if self.mode == "play" else "arrow")
        self.note("mouse", "locked to the camera (F1)" if self.mode == "play" else "unlocked (F1)")
        if self.mode == "play":
            self.center_mouse()

    def _listen_hotkeys(self):
'''),
('self.root.after(4 if self.mode == "play" else 40, self.loop)','self.root.after(4 if self.mode in PLAYING else 40, self.loop)'),
('''            if self.visible:
                self.set_mode("mouse" if self.mode == mode else mode)
        if self.mode != "play":
            return
''','''            if self.visible and mode == "play" and self.mode in PLAYING:
                self.toggle_lock()
            elif self.visible:
                self.set_mode("mouse" if self.mode == mode else mode)
        if self.mode not in PLAYING:
            return
'''),
('''        point = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(point))
        dx, dy = point.x - self.center[0], point.y - self.center[1]
        if dx or dy:
            user32.SetCursorPos(*self.center)
        if self.layout["raw_mouse"] and self.raw.working:
            dx, dy = self.raw.take()
        if dx or dy:
            self.mapper.mouse_move(dx / self.rect[2], dy / self.rect[2])
            self.moved[0] += dx
            self.moved[1] += dy
''','''        if self.mode == "play":
            self.read_mouse()
        elif self.mapper.pointer and not user32.GetAsyncKeyState(1) & 0x8000:
            self.mapper.pointer_up()
'''),
('''        if any(self.moved) and now - self.last_moved > 0.1:
            finger, name = self.mapper._drag_finger(), "fire"
            if not finger:
                finger, name = self.mapper.look, "look"
            place = f"{name} finger at {finger['x']:.2f}, {finger['y']:.2f}" if finger else "no finger down"
            self.log.write("mouse", f"right {self.moved[0]:+.0f}, down {self.moved[1]:+.0f}; {place}")
            self.moved, self.last_moved = [0, 0], now
''','''        if any(self.moved) and now - self.last_moved > 0.1:
            look = self.mapper.look
            place = f"look finger at {look['x']:.2f}, {look['y']:.2f}" if look else "look finger restarting"
            self.log.write("mouse", f"right {self.moved[0]:+.0f}, down {self.moved[1]:+.0f}; {place}")
            self.moved, self.last_moved = [0, 0], now

    def read_mouse(self):
        point = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(point))
        dx, dy = point.x - self.center[0], point.y - self.center[1]
        if dx or dy:
            user32.SetCursorPos(*self.center)
        if self.layout["raw_mouse"] and self.raw.working:
            dx, dy = self.raw.take()
        if dx or dy:
            self.mapper.mouse_move(dx / self.rect[2], dy / self.rect[2])
            self.moved[0] += dx
            self.moved[1] += dy
'''),
('''    def on_key(self, event):
        if self.mode == "play":
''','''    def on_key(self, event):
        if event.keycode in HOTKEYS:  # arrives here only when another program owns the hotkey
            self.hotkeys.put(HOTKEYS[event.keycode])
        elif self.mode in PLAYING:
'''),
('''        if self.mode == "play" and event.keycode in VK_NAMES:
''','''        if self.mode in PLAYING and event.keycode in VK_NAMES:
'''),
('''    def on_press(self, event):
        if self.mode == "play":
            if event.num in MOUSE_KEYS:
''','''    def on_press(self, event):
        if self.mode in PLAYING:
            if self.mode == "free" and event.num == 1:
                self.mapper.pointer_down(*self.to_phone(event))
            elif event.num in MOUSE_KEYS:
'''),
('''    def on_drag(self, event):
''','''    def on_drag(self, event):
        if self.mode == "free":
            return self.mapper.pointer_move(*self.to_phone(event))
'''),
('''        if self.mode == "play":
            if event.num in MOUSE_KEYS:
                self.mapper.key_up(MOUSE_KEYS[event.num])
''','''        if self.mode in PLAYING:
            if event.num == 1:
                self.mapper.pointer_up()
            if event.num in MOUSE_KEYS:
                self.mapper.key_up(MOUSE_KEYS[event.num])
'''),
('Keep it on an empty place on the right side, about 4/5 across.','Keep it on an empty place, in the middle of the right half.'),
])
import json
p=B+"layouts/free-fire.json"; d=json.load(open(p,encoding="utf-8"))
for k in ("fire_drag","fire_x","fire_y"): d.pop(k,None)
for b in d["buttons"]: b.pop("drag",None)
d["look"]={"x":.745,"y":.5}
if not any(b["key"]=="R" or b["name"]=="Reload" for b in d["buttons"]): d["buttons"].append({"name":"Reload","key":"R","x":.823,"y":.105})
json.dump(d,open(p,"w",encoding="utf-8"),indent=2,ensure_ascii=False); print("layout look",d["look"],"buttons",len(d["buttons"]))
