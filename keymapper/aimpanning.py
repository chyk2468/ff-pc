"""Aim panning: the look finger that turns the camera with the mouse, and nothing else.

LOCKED. Fire, weapon keys, the joystick and the mouse buttons live in touch.py and must never need a change here.
After any change anywhere in the app, run:
    python "analysis scripts/check_aimpanning.py"
It replays real mouse movement and fails when a single step of the look finger differs from the saved reference, or when
the buttons on the screen leave the look finger no place on the far side.
"""
import math

DOWN, UP, MOVE = 0, 1, 2


class AimPanning:
    """Mapper's camera half. It uses Mapper's send, note, layout, aim (the finger), taps, stick and _lift_aim()."""

    LOOK = 2                   # the look finger's number
    # left, right, top, bottom: where the aiming finger may travel. Never the left half: the game's joystick
    # grabs any finger there as soon as W, A, S and D are released, and the character runs away.
    AIM_AREA = (0.52, 0.985, 0.05, 0.95)
    DEAD_ZONE = 0.021          # the game swallows the first movement of every new look finger: about 58 of 2408 pixels on
                               # the new phone, 50 of 2772 on the old one. The first step is this long (50), and the
                               # movement follows in the next round. Waiting a whole game frame in between gained nothing
                               # (about 500 landings in eleven recordings) and made every restart 14 ms longer
    FAR_EDGE = 0.03            # a new look finger starts this far inside the area...
    CLEAR = 0.12               # ...and this far from every button (fraction of the height). With no such place, the clearest
    LEAST_CLEAR = 0.06         # one on that side is used, if it is at least this far from all of them: a button's own size
    START_HEIGHTS = (0.25, 0.75)
    TOP_SPEED = 2.08           # screen widths per second (5000 px). Up to here the game turns evenly, above it about half is lost
    SNAP = 0.006               # mouse movement saved during a pause (jump, gun, restart) used to come out as one jump of the
    CATCH_UP = (0.05, 0.12)    # view, up to 46 degrees in one picture. More than SNAP (14 px) is now spread over this many
                               # seconds, at TOP_SPEED if that fits. New mouse movement is never delayed by it
    LOOK_NEAR_EDGE = 0.12      # this close to the edge, the finger starts again at the next short pause...
    LOOK_PAUSE = 0.12          # ...of this many seconds, when nobody can notice
    LOOK_IDLE = 10
    # A finger that only lands when the mouse starts to move makes every start 41 ms late. So after a shot, a weapon key, or a
    # restart it lands by itself and waits, lying still, which the game ignores. The camera then starts at once.
    READY_AHEAD = True
    AIM_GAP = 0.008            # a restart: this long lifted...
    AIM_SETTLE = 0.02          # ...then this long still. The game ignores steps in the first 18 ms (one game frame)
    LAST_STEPS = 0.014         # steps this shortly before lifting are ignored too: a finger at the edge waits this long
                               # before it lifts, and when a key cannot wait, the steps are made again afterwards
    # The game turns faster the further a look finger already is from where it landed. Degrees per screen width of finger
    # travel: at the start, and the increase per screen width of distance. During auto-run (yellow Run icon) it is only
    # 0.44 of that, except in the air after a jump (AIR). Measured on the vivo, 2408 px, in eight recordings. The look finger
    # makes up for all of it, so the same mouse movement always turns the same.
    TURN = (172, 2050)
    AUTO_RUN = 0.44
    # A jump out of auto-run is fast at once: 0.1 s here made the finger go 2.3 times too far just after every jump (33 jumps
    # in the 17:17 and 17:32 recordings, 16 December 2026).
    IN_AIR = (0.06, 0.89)      # seconds after Jump is pressed
    AIR = 1.15                 # the turn speed in that time, for a jump out of auto-run
    # The game changes speed within 40 ms of the Run key, but the icon reaches the PC only 80-130 ms after it, and until then
    # the camera turned at half speed. So the keys decide at once, and for this many seconds the icon is not asked.
    RUN_GUESS = 0.2
    STEADY = 310               # the constant speed instead, in the same unit

    def _init_panning(self):
        self.pending = [0.0, 0.0]       # mouse movement still to be given to the aiming finger
        self.waited = False      # pending was saved up during a pause
        self.backlog = [0.0, 0.0]       # the part of that still to be spread...
        self.backlog_end = self.backlog_time = 0.0      # ...until then, and when the last part was sent
        self.auto_run = False    # the app sets this from the colour of the game's Run icon
        self.run_guess, self.run_guess_end = False, -9.0      # what the keys say, and until when that counts
        self.jumped = self.now = -9.0
        self.aim_last = self.aim_ready = 0.0
        self.panning = False     # the mouse is locked to the camera and has moved it

    def _stop_panning(self):
        """The mouse is unlocked or play has stopped: forget everything, and land no finger until the mouse moves again."""
        self.pending, self.backlog, self.waited = [0.0, 0.0], [0.0, 0.0], False
        self.panning = False

    def mouse_move(self, dx, dy):
        """dx and dy are fractions of the screen width."""
        self.pending[0] += dx * self.layout["speed_x"]
        self.pending[1] += dy * self.layout["speed_y"] * self.layout["aspect"]
        self.panning = True

    def _wait(self):
        """The finger cannot turn the camera now, so everything goes back to pending."""
        self.pending = [self.pending[0] + self.backlog[0], self.pending[1] + self.backlog[1]]
        self.backlog = [0.0, 0.0]
        self.waited = self.pending != [0.0, 0.0]

    def _spread(self, now):
        """The movement to send now: all that is new, plus a share of what was saved during a pause."""
        if self.waited:
            self.waited = False
            size = math.hypot(self.pending[0], self.pending[1] / self.layout["aspect"])
            if size > self.SNAP:
                self.backlog, self.pending = self.pending, [0.0, 0.0]
                shortest, longest = self.CATCH_UP
                self.backlog_end = now + min(longest, max(shortest, size / self.TOP_SPEED))
                self.backlog_time = now - 0.004  # one round of the play loop, so it starts at once
        if self.backlog != [0.0, 0.0]:
            left = self.backlog_end - self.backlog_time
            share = min(1.0, (now - self.backlog_time) / left) if left > 0 else 1.0
            self.backlog_time = now
            for i in (0, 1):
                part = self.backlog[i] * share
                self.pending[i] += part
                self.backlog[i] = 0.0 if share == 1.0 else self.backlog[i] - part
        return self.pending

    def _running(self, now):
        return self.run_guess if now < self.run_guess_end else self.auto_run

    def _key_for_panning(self, key, buttons, now):
        """Run starts auto-run when no movement key is held; a movement key ends it."""
        movement = self.layout["stick"]["keys"]
        if key in movement:
            self.run_guess, self.run_guess_end = False, now + self.RUN_GUESS
        elif any(b["name"] == "Run" for b in buttons) and not self._running(now) and not any(k in self.held for k in movement):
            self.run_guess, self.run_guess_end = True, now + self.RUN_GUESS

    def _curve(self):
        """The game's turn speed as a share of the constant speed: at the landing point, and the increase."""
        in_air = self.IN_AIR[0] < self.now - self.jumped < self.IN_AIR[1]
        share = 1.0
        if self._running(self.now) and not self.stick:  # W, A, S and D end auto-run
            share = self.AIR if in_air else self.AUTO_RUN
        return self.TURN[0] * share / self.STEADY, self.TURN[1] * share / self.STEADY

    def _turn(self, x):
        """How far the camera is turned by a look finger at x, counted from where it landed."""
        start, increase = self._curve()
        far = abs(x - self.aim["x0"])
        return math.copysign(start * far + increase * far * far / 2, x - self.aim["x0"])

    def _place(self, turn):
        """Where the look finger has to be for that turn: the opposite of _turn."""
        start, increase = self._curve()
        far = (math.sqrt(start * start + 2 * increase * abs(turn)) - start) / increase if increase else abs(turn) / start
        return self.aim["x0"] + math.copysign(far, turn)

    def _pan(self, now):
        """One round of the play loop with the look finger, or with no finger down yet."""
        dx, dy = self.pending[0] + self.backlog[0], self.pending[1] + self.backlog[1]
        aim = self.aim
        left, right, top, bottom = self.AIM_AREA
        if not (dx or dy) and not (aim and aim["lift"]):
            if aim:
                still = now - self.aim_last
                # room only ahead of the last movement: the far-side start has no room behind it, and that is fine
                ahead = [(right - aim["x"]) if aim.get("dir", (0, 0))[0] > 0 else (aim["x"] - left) if aim.get("dir", (0, 0))[0] < 0 else 1,
                         (bottom - aim["y"]) if aim.get("dir", (0, 0))[1] > 0 else (aim["y"] - top) if aim.get("dir", (0, 0))[1] < 0 else 1]
                room = min(ahead)
                if still > self.LOOK_IDLE or (room < self.LOOK_NEAR_EDGE and still > self.LOOK_PAUSE):
                    self._lift_aim("mouse stopped")
                    self.aim_ready = now + self.AIM_GAP
            elif self._may_wait_ready(now):
                self._start_look(now)
            return
        self.aim_last = now
        if not aim:
            self._wait()
            if now >= self.aim_ready:
                self._start_look(now)
            return
        if aim["lift"] and now >= aim["lift"]:
            self.aim_ready = now + self.AIM_GAP
            self._lift_aim("no more room, starting again")
            return
        if now < aim["ready"] or aim["lift"]:
            self._wait()
            return  # the movement waits in pending, so none of it is lost
        if aim["extra"] and (dx or dy):
            length = math.hypot(dx, dy / self.layout["aspect"])
            aim["x"] = min(right, max(left, aim["x"] + dx / length * aim["extra"]))
            aim["y"] = min(bottom, max(top, aim["y"] + dy / length * aim["extra"]))
            aim["extra"] = 0.0  # only the part the game swallows now
            self.send(MOVE, aim["id"], aim["x"], aim["y"])
            return
        dx, dy = self._spread(now)
        here = self._turn(aim["x"])
        x = min(right, max(left, self._place(here + dx) if dx else aim["x"]))
        y = min(bottom, max(top, aim["y"] + dy))
        turned = self._turn(x) - here
        rest_x, rest_y = dx - turned, aim["y"] + dy - y
        rest_x, rest_y = rest_x if abs(rest_x) > 1e-9 else 0.0, rest_y if abs(rest_y) > 1e-9 else 0.0
        self.pending = [rest_x, rest_y]
        if (x, y) != (aim["x"], aim["y"]):
            aim["steps"] = [s for s in aim["steps"] if now - s[0] < self.LAST_STEPS] + [(now, turned, y - aim["y"])]
            aim["dir"] = (x - aim["x"], y - aim["y"])
            aim["x"], aim["y"] = x, y
            self.send(MOVE, aim["id"], x, y)
        if rest_x or rest_y:  # at the edge
            aim["lift"] = now + self.LAST_STEPS

    def _may_wait_ready(self, now):
        """May the look finger land before the mouse moves? Not with another finger held on the right half of the screen."""
        return (self.READY_AHEAD and self.panning and now >= self.aim_ready and now - self.aim_last < self.LOOK_IDLE
                and not any(x >= 0.5 for held in self.fingers.values() for _, x, _ in held))

    def _start_look(self, now):
        """Put the look finger down on the far side of the coming turn, or at the Look point."""
        start = self._far_start(self.pending[0] + self.backlog[0]) or self.layout["look"]
        self.aim = {"id": self.LOOK, "key": None, "name": "look", "x": start["x"], "y": start["y"], "ready": now + self.AIM_SETTLE,
                    "lift": None, "steps": [], "x0": start["x"], "fire": False, "extra": self.DEAD_ZONE}
        self.send(DOWN, self.LOOK, start["x"], start["y"])
        self.note("camera", f"look finger down at {start['x']:.2f}, {start['y']:.2f}")

    def _far_start(self, dx):
        """The far side for a turn to dx. The whole width is then free for that turn, instead of only half of it from the middle,
        and the camera finger lasts about three times as long. So new buttons on the screen may move this place, but never
        quietly send it back to the middle: that made panning stutter twice as often on 16 December 2026."""
        left, right, _, _ = self.AIM_AREA
        if abs(dx) < 0.004:  # no clear direction yet, so the middle is the better guess
            return None
        middle, (top, bottom) = self.layout["look"]["y"], self.START_HEIGHTS
        edge, inward = (left + 0.02, 1) if dx > 0 else (right - self.FAR_EDGE, -1)
        heights = sorted((y / 100 for y in range(round(top * 100), round(bottom * 100) + 1)), key=lambda y: abs(y - middle))
        for y in heights:
            if self._clear(edge, y) > self.CLEAR:
                return {"x": edge, "y": y}
        for step in range(4):  # at the edge first; further in only when every height there is on a button
            x = edge + inward * step * 0.015
            y = max(heights, key=lambda y: self._clear(x, y))
            if self._clear(x, y) >= self.LEAST_CLEAR:
                return {"x": x, "y": y}
        return None

    def _clear(self, x, y):
        """How far the nearest button is, as a fraction of the height."""
        return min((math.hypot((b["x"] - x) * self.layout["aspect"], b["y"] - y) for b in self.layout["buttons"]), default=1.0)
