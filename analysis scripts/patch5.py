def sub(path, pairs):
    s=open(path,encoding="utf-8").read()
    for a,b in pairs:
        assert s.count(a)==1,(s.count(a),a)
        s=s.replace(a,b)
    open(path,"w",encoding="utf-8",newline="\n").write(s)
p="keymapper/touch.py"
sub(p,[
('''    STICK, LOOK = 1, 2
''','''    STICK, LOOK_A, LOOK_B = 1, 2, 3
'''),
('''    LOOK_RANGE = (0.16, 0.30)  # how far the look finger travels before it lifts and starts again
    LOOK_GAP = 0.016           # seconds lifted, so the game notices the new touch
    LOOK_IDLE = 0.6
''','''    LOOK_AREA = (0.03, 0.97, 0.05, 0.95)  # left, right, top, bottom: where the look finger may travel
    LOOK_FAR = (0.17, 0.22)    # this far from its start, the finger resets at the next short pause...
    LOOK_PAUSE = 0.05          # ...of this many seconds, when nobody can notice
    LOOK_IDLE = 1.5
    LOOK_NEAR_EDGE = 0.10      # this close to the edge, a second finger goes down, ready to take over without a stop
    HANDOVER = True            # False: lift first, then put the new finger down
'''),
('''        self.look = None         # {"x", "y", "ready"}
        self.look_ready = self.look_last = 0.0
''','''        self.look = None         # {"id", "x", "y", "ready"}
        self.look_next = None    # the second look finger, waiting to take over
        self.look_last = 0.0
'''),
('''                    if self.look:
                        self._lift_look(now)  # the fire finger aims now
''','''                    self._lift_look()  # the fire finger aims now
'''),
('''        if self.look:
            self._lift_look(0.0)
        self.pending, self''','''        self._lift_look()
        self.pending, self'''),
])
s=open(p,encoding="utf-8").read(); a=s.index("    def _tick_look(self, now):"); b=s.index("    def release_all(self):")
s=s[:a]+'''    def _new_look(self, now):
        start = self.layout["look"]
        busy = self.look["id"] if self.look else None
        finger = {"id": self.LOOK_B if busy == self.LOOK_A else self.LOOK_A, "x": start["x"], "y": start["y"],
                  "ready": now + self.SETTLE}
        self.send(DOWN, finger["id"], finger["x"], finger["y"])
        return finger

    def _tick_look(self, now):
        dx, dy = self.pending
        start = self.layout["look"]
        if not (dx or dy):
            if self.look:
                still = now - self.look_last
                far = (abs(self.look["x"] - start["x"]) > self.LOOK_FAR[0] or
                       abs(self.look["y"] - start["y"]) > self.LOOK_FAR[1])
                if still > self.LOOK_IDLE or (far and still > self.LOOK_PAUSE):
                    self._lift_look()
            return
        self.look_last = now
        if not self.look:
            self.look = self._new_look(now)
            return
        if now < self.look["ready"]:
            return  # the movement waits in pending, so none of it is lost
        left, right, top, bottom = self.LOOK_AREA
        x = min(right, max(left, self.look["x"] + dx))
        y = min(bottom, max(top, self.look["y"] + dy))
        rest_x, rest_y = self.look["x"] + dx - x, self.look["y"] + dy - y
        self.pending = [rest_x if abs(rest_x) > 1e-9 else 0.0, rest_y if abs(rest_y) > 1e-9 else 0.0]
        if (x, y) != (self.look["x"], self.look["y"]):
            self.look["x"], self.look["y"] = x, y
            self.send(MOVE, self.look["id"], x, y)

        near = self.LOOK_NEAR_EDGE
        heading_out = ((dx > 0 and x > right - near) or (dx < 0 and x < left + near) or
                       (dy > 0 and y > bottom - near) or (dy < 0 and y < top + near))
        at_edge = bool(self.pending[0] or self.pending[1])
        if self.HANDOVER:
            if heading_out and not self.look_next:
                self.look_next = self._new_look(now)
            if at_edge and self.look_next and now >= self.look_next["ready"]:
                self.send(UP, self.look["id"], x, y)
                self.look, self.look_next = self.look_next, None
        elif at_edge:
            self._lift_look()

    def _lift_look(self):
        for finger in (self.look, self.look_next):
            if finger:
                self.send(UP, finger["id"], finger["x"], finger["y"])
        self.look = self.look_next = None

'''+s[b:]
open(p,"w",encoding="utf-8",newline="\n").write(s)
sub("keymapper/keymapper.py",[('self.mapper.stick = self.mapper.look = None','self.mapper.stick = self.mapper.look = self.mapper.look_next = None')])
