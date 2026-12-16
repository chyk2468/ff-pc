"""Touch link to the phone, and the logic that turns keys and mouse movement into touches."""
import math
import os
import random
import re
import socket
import struct
import subprocess
import time
from pathlib import Path

from aimpanning import AimPanning

SERVER_VERSION = "5.0.1"  # must match the installed scrcpy
DOWN, UP, MOVE = 0, 1, 2
NO_WINDOW = subprocess.CREATE_NO_WINDOW


def find_adb():
    sdk = Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk/platform-tools/adb.exe"
    return str(sdk if sdk.exists() else find_scrcpy_dir() / "adb.exe")


def find_scrcpy_dir():
    packages = Path(os.environ["LOCALAPPDATA"]) / "Microsoft/WinGet/Packages"
    for exe in packages.glob(f"Genymobile.scrcpy*/*v{SERVER_VERSION}/scrcpy.exe"):
        return exe.parent
    raise RuntimeError(f"scrcpy {SERVER_VERSION} was not found. Run: winget install --id Genymobile.scrcpy --version {SERVER_VERSION}")


class Phone:
    """Control-only scrcpy server: no video or audio, only touch messages."""

    REMOTE = "/data/local/tmp/keymapper-server.jar"

    def __init__(self):
        self.adb_path = find_adb()
        serials = [line.split()[0] for line in self._run("devices", "-l").splitlines()[1:]
                   if " device " in line and not re.match(r"\S+:\d+\s|emulator-", line)]
        if len(serials) != 1:
            raise RuntimeError(f"Expected one phone connected by USB, found {len(serials)}.")
        self.serial = serials[0]
        self.size = (0, 0)
        self._run("-s", self.serial, "push", str(find_scrcpy_dir() / "scrcpy-server"), self.REMOTE)
        scid = f"{random.getrandbits(31):08x}"
        self.port = self._run("-s", self.serial, "forward", "tcp:0", f"localabstract:scrcpy_{scid}").strip()
        self.server = subprocess.Popen(
            [self.adb_path, "-s", self.serial, "shell", f"CLASSPATH={self.REMOTE}", "app_process", "/",
             "com.genymobile.scrcpy.Server", SERVER_VERSION, f"scid={scid}", "log_level=warn",
             "video=false", "audio=false", "control=true", "tunnel_forward=true", "cleanup=false",
             "clipboard_autosync=false", "power_on=false", "send_device_meta=false"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=NO_WINDOW)
        try:
            self.sock = self._connect()
        except Exception:
            self.close()
            raise

    def _run(self, *args):
        result = subprocess.run([self.adb_path, *args], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=20, creationflags=NO_WINDOW)
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or f"adb {args[0]} failed")
        return result.stdout

    def _connect(self):
        deadline = time.monotonic() + 20  # a phone busy with a game can need several seconds
        while time.monotonic() < deadline:
            if self.server.poll() is not None:
                raise RuntimeError("Touch link stopped: " + self.server.stdout.read().decode(errors="replace").strip())
            sock = socket.create_connection(("127.0.0.1", int(self.port)), timeout=2)
            try:
                # adb accepts the connection before the phone does; the first byte proves the phone is there.
                if sock.recv(1):
                    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    return sock
            except OSError:
                pass
            sock.close()
            time.sleep(0.1)
        raise RuntimeError("The phone did not answer the touch link.")

    def refresh_size(self):
        """Read the current screen size; it swaps when the phone rotates."""
        # Display 0 is the real screen. scrcpy adds its own display with the video's size, and that one can be listed first.
        displays = self._run("-s", self.serial, "shell", "dumpsys", "window", "displays")
        found = re.search(r"mDisplayId=0\b.*?\bcur=(\d+)x(\d+)", displays, re.DOTALL)
        if not found:
            raise RuntimeError("Could not read the phone's screen size.")
        self.size = int(found[1]), int(found[2])
        return self.size

    def heat(self):
        battery = re.search(r"temperature: (\d+)", self._run("-s", self.serial, "shell", "dumpsys", "battery"))
        status = re.search(r"Thermal Status: (\d)", self._run("-s", self.serial, "shell", "dumpsys", "thermalservice"))
        level = ("normal", "light", "moderate", "severe", "critical", "emergency", "shutdown")[int(status[1])] if status else "unknown"
        return f"battery {int(battery[1]) / 10 if battery else '?'} C, heat {level}"

    def touch(self, action, pointer, x, y):
        """x and y are fractions of the screen, 0 to 1."""
        w, h = self.size
        px = min(w - 1, max(0, round(x * w)))
        py = min(h - 1, max(0, round(y * h)))
        pressure = 0 if action == UP else 0xFFFF
        self.sock.sendall(struct.pack(">BBqiiHHHii", 2, action, pointer, px, py, w, h, pressure, 0, 0))

    def close(self):
        if getattr(self, "sock", None):
            self.sock.close()
        if self.server.poll() is None:
            self.server.kill()
        try:
            self._run("-s", self.serial, "forward", "--remove", f"tcp:{self.port}")
        except (RuntimeError, subprocess.TimeoutExpired):
            pass  # the cable is already out, so the forward is gone too


class Mapper(AimPanning):
    """One key is one touch on its button. No macros.

    The joystick glides like a thumb. The mouse moves one aiming finger, and there is never a second one: while Fire is
    held, the game turns the camera only with the finger it believes is on the fire button. With a look finger down as
    well it often picks the wrong one, and the camera locks for the whole shot (measured in the test logs: 1% locked with
    one finger, 26% with two). So the look finger lifts when Fire goes down, and the fire finger does the aiming.
    The same goes for the other buttons on the right half of the screen. While one is held the camera mostly stands still,
    and after a weapon button the look finger stays dead until it touches again. So they get a short tap, with the look
    finger lifted, like a thumb that leaves the aim, taps and comes back. The mouse movement of that moment is kept.
    After Jump the look finger works again by itself, so there it stays down ("keeps_camera").
    A button set to "hold" (gloo wall, grenade) stays down until its key is released, and the mouse aims with its finger.
    With the mouse unlocked, the left button is a finger at the pointer instead.

    Turning the camera with the look finger is aim panning. It lives in aimpanning.py and is locked: nothing here may change it.
    """

    STICK, POINTER, FIRE = 1, 3, 4  # 2 is the look finger
    TURN_GAP = 0.08            # seconds between one press of a key with turns and the next (the user can change it per key)
    SETTLE = 0.025             # the joystick finger stays still this long: if it moves in the same game frame, the game
                               # thinks it started at the moved position, and the joystick base ends up off-centre
    TAP = 0.04                 # seconds a tapped button is down: at least two game frames, so it always counts
    # Each restart while firing makes the aim twitch (8-11 pixels on a 1280 wide picture), so the fire finger may go closer to
    # the edges, and at the edge it waits until this much more is asked for (fractions of the width and of the height).
    FIRE_AREA = (0.52, 0.995, 0.01, 0.985)
    FIRE_EXTRA = (0.012, 0.03)
    # A gun shoots only 0.1-0.25 s after Fire is pressed. A mouse macro can click for a few ms and press a weapon key at once,
    # and then the gun is switched before the shot. So a shorter click is passed on this long, and the buttons pressed right
    # after it follow in the same order. One click stays one click.
    FIRE_TAP = 0.2            # a short left click from a mouse macro is held this long: 76 and 137 ms clicks fired nothing
    MOST_WAITING = 4           # more than this is thrown away, so nothing piles up
    AFTER_FIRE = 0.05          # the next button follows this long after such a click
    FIRE_GAP = 0.036           # the fire finger stays lifted for two game frames (16.7 ms each). With 8-12 ms the game often saw
                               # "up" and "down" in one frame and missed the new press: no more shots after 34 of 74 restarts

    def __init__(self, send, layout, note=lambda kind, text: None):
        self.send = send
        self.layout = layout
        self.note = note         # what happened, for the test log
        self.direction = ""
        self.held = set()
        self.turns = {}          # key -> which of its buttons the next press uses
        self.turn_up = {}        # key -> when it was last let go
        self.delayed = []        # (time, key, button): presses that wait for the delay between two turns
        self.fingers = {}        # key -> one (pointer, x, y) for each button with that key
        self.later = []          # fire and weapon buttons that wait, in order, for a short click to end
        self.later_at = 0.0
        self.fire_up = -9.0      # when the fire finger was lifted last
        self.taps = []           # (time to lift, finger) of buttons being tapped right now
        self.stick = None        # {"x", "y", "ready"}, x and y from -1 to 1 around the joystick's centre
        self.stick_time = 0.0
        # the one aiming finger: {"id", "key", "name", "x", "y", "ready", "lift", "steps", ...}; key is the button's key, or
        # None for the look finger, which aimpanning.py moves
        self.aim = None
        self.pointer = None      # (x, y) of the free mouse finger
        self.next_pointer = 10
        self._init_panning()

    def key_down(self, key, now=None):
        if key in self.held:
            return  # keyboard auto-repeat
        self.held.add(key)
        buttons = [b for b in self.layout["buttons"] if b["key"] == key]
        names = [b["name"] for b in buttons] + ["Movement"] * (key in self.layout["stick"]["keys"])  # tick() moves the joystick
        self.note("press", f"{key} -> {' + '.join(names) or 'no button'}")
        now = time.perf_counter() if now is None else now
        self._key_for_panning(key, buttons, now)
        if len(buttons) > 1 and any(b.get("hold") for b in buttons):
            # one press does them all in their order: the 1st now, the 2nd after the delay set for this key, then the 3rd after
            # another delay, and so on. A press let go early still does the rest, as taps.
            gap = self.layout.get("turn_gap", {}).get(key, self.TURN_GAP)
            for n, button in enumerate(buttons):
                if n == 0:
                    self._press(button, key, now)
                else:
                    self.delayed.append((now + n * gap, key, button))
            return
        for button in buttons:
            self._press(button, key, now)

    def _press(self, button, key, now):
        waits = self._click_open(now) or button.get("aim") and now < self.fire_up + self.FIRE_GAP
        if waits and (button.get("aim") or self.is_tap(button) and not button.get("keeps_camera")):
            if len(self.later) < self.MOST_WAITING:
                self.later.append(button)
            return
        if self.is_aimed(button):
            if not (self.aim and self.aim["key"]):
                self._lift_aim(f"{button['name']} pressed", now)
                self._start_aim(now, button)
                return
            if button.get("aim"):
                return
        if self.is_tap(button):
            self._tap(button, now)
            return
        self.next_pointer += 1
        finger = self.next_pointer, button["x"], button["y"]
        self.fingers.setdefault(key, []).append(finger)
        self.send(DOWN, *finger)

    def _tick_delayed(self, now):
        """A press that waited for its turn. If its key was let go meanwhile, it becomes a tap."""
        if not self.delayed:
            return
        ready = [d for d in self.delayed if now >= d[0]]
        self.delayed = [d for d in self.delayed if now < d[0]]
        for _, key, button in ready:
            if key in self.held:
                self._press(button, key, now)
            else:
                self._tap(button, now)

    def _tap(self, button, now):
        self.next_pointer += 1
        finger = self.next_pointer, button["x"], button["y"]
        if button.get("keeps_camera"):
            self.jumped = now
        elif self.aim and not self.aim["key"]:
            self._lift_aim(f"tapping {button['name']}", now)
        self.taps.append((now + self.TAP, finger))
        self.send(DOWN, *finger)

    def _click_open(self, now):
        """A short click is still being passed on."""
        return bool(self.later or self.aim and self.aim.get("ending") or now < self.later_at)

    def _tick_later(self, now):
        aim = self.aim
        if aim and aim.get("ending") and now >= aim["down"] + self.FIRE_TAP:
            self._lift_aim("short click ended", now)
            self.later_at = now + self.AFTER_FIRE
            self.aim_ready = self.later_at if self.later else now + self.AIM_GAP
        if not self.later or self.aim and self.aim.get("ending") or self.taps:
            return
        button = self.later[0]
        if button.get("aim"):
            if self.aim and self.aim["key"]:
                self.later.pop(0)  # it is already firing
            elif now >= self.fire_up + self.FIRE_GAP:
                self.later.pop(0)
                self._lift_aim(f"{button['name']} pressed", now)
                self._start_aim(now, button)
                self.aim["ending"] = button["key"] not in self.held or button in self.later
        elif now >= self.later_at:
            while self.later and self.later[0]["key"] == button["key"]:  # one key can press two buttons at once
                self._tap(self.later.pop(0), now)

    def key_up(self, key):
        if key not in self.held:
            return
        self.held.discard(key)
        self.turn_up[key] = self.now
        self.note("release", key)
        if self.aim and self.aim["key"] == key:
            if self.aim["fire"] and not self.aim["again"] and self.now < self.aim["down"] + self.FIRE_TAP:
                self.aim["ending"] = True  # _tick_aim() lifts it
            else:
                self._lift_aim("key released")
        for finger in self.fingers.pop(key, []):
            self.send(UP, *finger)
            if finger[1] >= 0.5 and self.aim and not self.aim["key"]:
                self._lift_aim("button released")  # it may have gone dead while the button was held

    # Aimed and tapped buttons are there for a game whose camera follows the mouse. In a layout with "camera": false every
    # key is simply one finger on its button, for as long as the key is held.
    def is_aimed(self, button):
        return self.layout.get("camera", True) and bool(button.get("aim") or button.get("hold") and button["x"] >= 0.5)

    def is_tap(self, button):
        return self.layout.get("camera", True) and button["x"] >= 0.5 and not button.get("hold") and not button.get("aim")

    def _tick_taps(self, now):
        ended = [tap for tap in self.taps if now >= tap[0]]
        for tap in ended:
            self.taps.remove(tap)
            self.send(UP, *tap[1])
        if ended and not self.taps:
            self.aim_ready = max(self.aim_ready, now + self.AIM_GAP)
            if self.aim:  # it stayed down; the game follows it again from the next frame on
                self.aim["ready"] = max(self.aim["ready"], now + self.AIM_SETTLE)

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

    def tick(self, now):
        self.now = now
        self._tick_stick(now)
        self._tick_taps(now)
        self._tick_delayed(now)
        self._tick_later(now)
        self._tick_aim(now)

    def _stick_point(self):
        stick = self.layout["stick"]
        # radius is a fraction of the width, so scale y by the aspect ratio to keep the circle round
        return (stick["x"] + self.stick["x"] * stick["radius"],
                stick["y"] + self.stick["y"] * stick["radius"] * self.layout["aspect"])

    def _tick_stick(self, now):
        elapsed, self.stick_time = now - self.stick_time, now
        up, left, down, right = (k in self.held for k in self.layout["stick"]["keys"])
        tx, ty = right - left, down - up
        direction = " ".join(word for word, on in (("up", ty < 0), ("down", ty > 0), ("left", tx < 0), ("right", tx > 0)) if on)
        if direction != self.direction:
            self.direction = direction
            self.note("joystick", direction or "centre (released)")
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

    def _tick_aim(self, now):
        if not self.aim and self._aimed_held() and not self.later:
            self._wait()
            if now >= self.aim_ready:
                self._start_aim(now)  # firing goes on after a restart, also during a tap and when the mouse has stopped
        elif self.taps:
            self._wait()  # the camera would not follow now; the movement waits in pending
        elif self.aim and self.aim["key"]:
            self._drag_button(now)
        else:
            self._pan(now)

    def _drag_button(self, now):
        """The mouse aims with the finger on the fire button, or on a held wall or grenade."""
        dx, dy = self.pending[0] + self.backlog[0], self.pending[1] + self.backlog[1]
        aim = self.aim
        left, right, top, bottom = self.FIRE_AREA
        if not (dx or dy) and not aim["lift"]:
            return  # it stays down for as long as its key does
        self.aim_last = now
        if aim["lift"] and now >= aim["lift"]:
            self.aim_ready = now + self.FIRE_GAP
            self._lift_aim("no more room, starting again")
            return
        if now < aim["ready"] or aim["lift"]:
            self._wait()
            return  # the movement waits in pending, so none of it is lost
        dx, dy = self._spread(now)
        x, y = min(right, max(left, aim["x"] + dx)), min(bottom, max(top, aim["y"] + dy))
        rest_x, rest_y = aim["x"] + dx - x, aim["y"] + dy - y
        rest_x, rest_y = rest_x if abs(rest_x) > 1e-9 else 0.0, rest_y if abs(rest_y) > 1e-9 else 0.0
        self.pending = [rest_x, rest_y]
        if (x, y) != (aim["x"], aim["y"]):
            aim["steps"] = [s for s in aim["steps"] if now - s[0] < self.LAST_STEPS] + [(now, x - aim["x"], y - aim["y"])]
            aim["x"], aim["y"] = x, y
            self.send(MOVE, aim["id"], x, y)
        if rest_x or rest_y:  # at the edge
            if not aim["restart"]:
                self.pending, self.backlog = [0.0, 0.0], [0.0, 0.0]  # lifting a held wall or grenade would throw it, so it stops here
            elif abs(rest_x) >= self.FIRE_EXTRA[0] or abs(rest_y) >= self.FIRE_EXTRA[1]:
                aim["lift"] = now + self.LAST_STEPS  # less than that waits in pending; moving back uses it up first

    def _aimed_held(self):
        return next((b for b in self.layout["buttons"] if b.get("aim") and b["key"] in self.held), None)

    def _start_aim(self, now, button=None):
        """Put the finger down on button, or on the fire button again while its key is held."""
        again = not button  # firing goes on, so this is not a new click
        button = button or self._aimed_held()
        self.aim = {"id": self.FIRE, "key": button["key"], "name": button["name"].lower(), "restart": bool(button.get("aim")),
                    "x": button["x"], "y": button["y"], "ready": now + self.AIM_SETTLE, "lift": None, "steps": [],
                    "fire": bool(button.get("aim")), "down": now, "again": again}
        self.send(DOWN, self.FIRE, button["x"], button["y"])
        self.note("camera", f"{self.aim_name()} finger down at {button['x']:.2f}, {button['y']:.2f}")

    def aim_name(self):
        return self.aim["name"] if self.aim else "look"

    def _lift_aim(self, why, now=None):
        """With now, the last steps, which the game will not see, go back to pending for the next finger."""
        if self.aim:
            if now is not None:
                for at, dx, dy in self.aim["steps"]:
                    if now - at < self.LAST_STEPS:
                        self.pending[0] += dx
                        self.pending[1] += dy
            self.note("camera", f"{self.aim_name()} finger up at {self.aim['x']:.2f}, {self.aim['y']:.2f}: {why}")
            self.send(UP, self.aim["id"], self.aim["x"], self.aim["y"])
            if self.aim["fire"]:
                self.fire_up = self.now if now is None else now
        self.aim = None

    def release_mouse(self):
        """Lift everything the mouse does, and leave the keyboard alone."""
        for key in [k for k in self.held if k.endswith("click")]:
            self.key_up(key)
        self.pointer_up()
        self.later, self.later_at = [], 0.0
        self._lift_aim("mouse unlocked or play stopped")
        self._stop_panning()

    def release_all(self):
        self.delayed = []
        self.release_mouse()
        for _, finger in self.taps:
            self.send(UP, *finger)
        self.taps = []
        for key in list(self.held):
            self.key_up(key)
        if self.stick:
            self.send(UP, self.STICK, *self._stick_point())
            self.stick = None
