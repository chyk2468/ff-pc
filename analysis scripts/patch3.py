def sub(path, pairs):
    s=open(path,encoding="utf-8").read()
    for a,b in pairs:
        assert s.count(a)==1,(s.count(a),a)
        s=s.replace(a,b)
    open(path,"w",encoding="utf-8",newline="\n").write(s)
p="keymapper/touch.py"; s=open(p,encoding="utf-8").read(); s=s[:s.index("class Mapper:")]+'''class Mapper:
    """One key is one finger: press is touch down, release is touch up. No macros.

    The joystick glides like a thumb, and the mouse moves either the look finger or, while firing, the fire finger.
    """

    STICK, LOOK = 1, 2
    SETTLE = 0.025             # a new finger stays still this long: if it moves in the same game frame, the game
                               # thinks it started at the moved position, and the joystick base ends up off-centre
    LOOK_RANGE = (0.16, 0.30)  # how far the look finger travels before it lifts and starts again
    LOOK_GAP = 0.016           # seconds lifted, so the game notices the new touch
    LOOK_IDLE = 0.6

    def __init__(self, send, layout, clock=time.perf_counter):
        self.send = send
        self.layout = layout
        self.clock = clock
        self.held = set()
        self.fingers = {}        # key -> {"id", "x", "y", "ready", "drag"}
        self.stick = None        # {"x", "y", "ready"}, x and y from -1 to 1 around the joystick's centre
        self.stick_time = 0.0
        self.look = None         # {"x", "y", "ready"}
        self.look_ready = self.look_last = 0.0
        self.pending = [0.0, 0.0]       # mouse movement still to be given to the look finger
        self.drag_pending = [0.0, 0.0]  # the same for the fire finger
        self.next_pointer = 10

    def key_down(self, key):
        if key in self.held:
            return  # keyboard auto-repeat
        self.held.add(key)
        if key in self.layout["stick"]["keys"]:
            return  # tick() moves the joystick
        for button in self.layout["buttons"]:
            if button["key"] == key:
                self.next_pointer += 1
                now = self.clock()
                finger = {"id": self.next_pointer, "x": button["x"], "y": button["y"], "ready": now + self.SETTLE,
                          "drag": bool(button.get("drag") and self.layout["fire_drag"])}
                if finger["drag"]:
                    self.drag_pending = [0.0, 0.0]
                    if self.look:
                        self._lift_look(now)  # the fire finger aims now
                self.fingers[key] = finger
                self.send(DOWN, finger["id"], finger["x"], finger["y"])
                return

    def key_up(self, key):
        if key not in self.held:
            return
        self.held.discard(key)
        finger = self.fingers.pop(key, None)
        if finger:
            self.send(UP, finger["id"], finger["x"], finger["y"])

    def _drag_finger(self):
        return next((f for f in self.fingers.values() if f["drag"]), None)

    def mouse_move(self, dx, dy):
        """dx and dy are fractions of the screen width."""
        target, name = (self.drag_pending, "fire") if self._drag_finger() else (self.pending, "speed")
        target[0] += dx * self.layout[f"{name}_x"]
        target[1] += dy * self.layout[f"{name}_y"] * self.layout["aspect"]

    def tick(self, now):
        self._tick_stick(now)
        self._tick_drag(now)
        self._tick_look(now)

    def _stick_point(self):
        stick = self.layout["stick"]
        # radius is a fraction of the width, so scale y by the aspect ratio to keep the circle round
        return (stick["x"] + self.stick["x"] * stick["radius"],
                stick["y"] + self.stick["y"] * stick["radius"] * self.layout["aspect"])

    def _tick_stick(self, now):
        elapsed, self.stick_time = now - self.stick_time, now
        up, left, down, right = (k in self.held for k in self.layout["stick"]["keys"])
        tx, ty = right - left, down - up
        if not (tx or ty):
            if self.stick:
                self.send(UP, self.STICK, *self._stick_point())
                self.stick = None
            return
        if not self.stick:
            self.stick = {"x": 0.0, "y": 0.0, "ready": now + self.SETTLE}
            self.send(DOWN, self.STICK, *self._stick_point())
            return
        if now < self.stick["ready"]:
            return
        length = math.hypot(tx, ty)  # two keys give a true diagonal, as far out as a single key
        dx, dy = tx / length - self.stick["x"], ty / length - self.stick["y"]
        distance = math.hypot(dx, dy)
        if distance < 1e-6:
            return
        glide = self.layout["glide"]
        step = min(1.0, elapsed / glide / distance) if glide else 1.0
        self.stick["x"] += dx * step
        self.stick["y"] += dy * step
        self.send(MOVE, self.STICK, *self._stick_point())

    def _tick_drag(self, now):
        finger = self._drag_finger()
        dx, dy = self.drag_pending
        if not (dx or dy) or (finger and now < finger["ready"]):
            return
        self.drag_pending = [0.0, 0.0]
        if finger:
            x, y = min(0.985, max(0.015, finger["x"] + dx)), min(0.97, max(0.03, finger["y"] + dy))
            dx, dy = dx - (x - finger["x"]), dy - (y - finger["y"])
            if (x, y) != (finger["x"], finger["y"]):
                finger["x"], finger["y"] = x, y
                self.send(MOVE, finger["id"], x, y)
            # at the edge of the screen the look finger takes over, so aiming never stops and fire stays pressed
            self.pending[0] += dx if abs(dx) > 1e-9 else 0.0
            self.pending[1] += dy if abs(dy) > 1e-9 else 0.0

    def _tick_look(self, now):
        ax, ay = self.layout["look"]["x"], self.layout["look"]["y"]
        dx, dy = self.pending
        if not (dx or dy):
            if self.look and now - self.look_last > self.LOOK_IDLE:
                self._lift_look(now)
            return
        if now < self.look_ready:
            return
        if not self.look:
            self.look = {"x": ax, "y": ay, "ready": now + self.SETTLE}
            self.look_last = now
            self.send(DOWN, self.LOOK, ax, ay)
            return
        if now < self.look["ready"]:
            return  # the movement waits in pending, so none of it is lost
        rx, ry = self.LOOK_RANGE
        x = min(ax + rx, max(ax - rx, self.look["x"] + dx))
        y = min(ay + ry, max(ay - ry, self.look["y"] + dy))
        self.pending = [dx - (x - self.look["x"]), dy - (y - self.look["y"])]
        self.look["x"], self.look["y"] = x, y
        self.look_last = now
        self.send(MOVE, self.LOOK, x, y)
        if abs(self.pending[0]) > 1e-9 or abs(self.pending[1]) > 1e-9:
            self._lift_look(now)
        else:
            self.pending = [0.0, 0.0]

    def _lift_look(self, now):
        self.send(UP, self.LOOK, self.look["x"], self.look["y"])
        self.look = None
        self.look_ready = now + self.LOOK_GAP

    def release_all(self):
        for key in list(self.held):
            self.key_up(key)
        if self.stick:
            self.send(UP, self.STICK, *self._stick_point())
            self.stick = None
        if self.look:
            self._lift_look(0.0)
        self.pending, self.drag_pending = [0.0, 0.0], [0.0, 0.0]
'''
s=s.replace("import os\n","import math\nimport os\n",1); open(p,"w",encoding="utf-8",newline="\n").write(s)
sub("keymapper/keymapper.py",[
('''"speed_y": old_speed, "label_opacity": 0.45, "label_size": 0.019}.items():
        layout.setdefault(name, value)
''','''"speed_y": old_speed, "fire_drag": True, "fire_x": 0.5, "fire_y": 0.7,
                        "glide": 0.06, "label_opacity": 0.45, "label_size": 0.019}.items():
        layout.setdefault(name, value)
    if not any("drag" in button for button in layout["buttons"]):
        for button in layout["buttons"]:
            if button["name"] == "Fire":
                button["drag"] = True  # the mouse drags this finger while its key is held
'''),
('''            self.mapper.fingers.clear()
''','''            self.mapper.fingers.clear()
            self.mapper.stick = self.mapper.look = None
'''),
])
sub("keymapper/settings.py",[
('''# layout name, label, lowest, highest, step
CAMERA = [("speed_x", "Left / right (X)", 0.02, 2.0, 0.01), ("speed_y", "Up / down (Y)", 0.02, 2.0, 0.01)]
DISPLAY = [("label_opacity", "Key labels while playing", 0.0, 1.0, 0.05), ("label_size", "Key label size", 0.008, 0.035, 0.001)]
''','''

def speed(number, low, high):
    return f"{number:.2f}"


def percent(number, low, high):
    return f"{(number - low) / (high - low):.0%}"


def milliseconds(number, low, high):
    return f"{number * 1000:.0f} ms"


# layout name, label, lowest, highest, step, how the value is shown
CAMERA = [("speed_x", "Camera left / right (X)", 0.02, 2.0, 0.01, speed), ("speed_y", "Camera up / down (Y)", 0.02, 2.0, 0.01, speed)]
FIRE = [("fire_x", "Fire drag left / right (X)", 0.02, 3.0, 0.01, speed), ("fire_y", "Fire drag up / down (Y)", 0.02, 3.0, 0.01, speed)]
STICK = [("radius", "Joystick size", 0.02, 0.12, 0.002, percent)]
DISPLAY = [("glide", "Joystick glide time", 0.0, 0.2, 0.01, milliseconds),
           ("label_opacity", "Key labels while playing", 0.0, 1.0, 0.05, percent),
           ("label_size", "Key label size", 0.008, 0.035, 0.001, percent)]
'''),
('"Camera speed", "Lower is slower. Change X and Y separately."','"Mouse speed", "Lower is slower. Fire drag is used while you hold the fire key."'),
('''            self._slider(camera, layout, *row)
''','''            self._slider(camera, layout, *row)
        for row in FIRE:
            self._slider(camera, layout, *row)
        self._switch(camera, layout, "fire_drag", "Drag the fire button with the mouse")
'''),
('"The size of the joystick and of the key labels."','"Glide: 0 is instant, higher turns more smoothly."'),
('''        self._slider(display, layout["stick"], "radius", "Joystick size", 0.02, 0.12, 0.002)
''','''        for row in STICK:
            self._slider(display, layout["stick"], *row)
'''),
('def _slider(self, parent, target, name, label, low, high, step):','''def _switch(self, parent, target, name, label):
        value = tk.BooleanVar(value=target[name])

        def changed():
            target[name] = value.get()
            self.app.save()

        switch = tk.Checkbutton(parent, text=label, variable=value, command=changed, bg=CARD, fg=TEXT, selectcolor=FIELD,
                                activebackground=CARD, activeforeground=TEXT, font=("Segoe UI", 10), takefocus=0)
        switch.variable = value  # tkinter forgets the value without a reference
        switch.pack(anchor="w", pady=(4, 0))

    def _slider(self, parent, target, name, label, low, high, step, show):'''),
('''        # speeds show as they are; the sizes are tiny fractions, so show those as a percentage of their range
        is_speed = name.startswith("speed")
        shown = tk.Label(row, bg=CARD, fg=ACCENT, width=5,''','''        shown = tk.Label(row, bg=CARD, fg=ACCENT, width=6,'''),
('''text=f"{number:.2f}" if is_speed else f"{(number - low) / (high - low):.0%}")''','''text=show(number, low, high))'''),
])
