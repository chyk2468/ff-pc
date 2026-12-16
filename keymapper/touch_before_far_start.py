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


class Mapper:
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
    """

    STICK, LOOK, POINTER, FIRE = 1, 2, 3, 4
    SETTLE = 0.025             # the joystick finger stays still this long: if it moves in the same game frame, the game
                               # thinks it started at the moved position, and the joystick base ends up off-centre
    # left, right, top, bottom: where the aiming finger may travel. Never the left half: the game's joystick
    # grabs any finger there as soon as W, A, S and D are released, and the character runs away.
    AIM_AREA = (0.52, 0.985, 0.05, 0.95)
    TAP = 0.04                 # seconds a tapped button is down: at least two game frames, so it always counts
    DEAD_ZONE = 0.0144         # the game swallows the first movement of every new look finger: about 50 of 2772 pixels,
                               # measured as 38 to 60. The first step is made this much longer (40), so it never overshoots
    LOOK_NEAR_EDGE = 0.12      # this close to the edge, the finger starts again at the next short pause...
    LOOK_PAUSE = 0.12          # ...of this many seconds, when nobody can notice
    LOOK_IDLE = 10
    AIM_GAP = 0.008            # a restart: this long lifted...
    AIM_SETTLE = 0.02          # ...then this long still. The game ignores steps in the first 18 ms (one game frame)
    LAST_STEPS = 0.014         # steps this shortly before lifting are ignored too: a finger at the edge waits this long
                               # before it lifts, and when a key cannot wait, the steps are made again afterwards

    def __init__(self, send, layout, note=lambda kind, text: None):
        self.send = send
        self.layout = layout
        self.note = note         # what happened, for the test log
        self.direction = ""
        self.held = set()
        self.fingers = {}        # key -> one (pointer, x, y) for each button with that key
        self.taps = []           # (time to lift, finger) of buttons being tapped right now
        self.stick = None        # {"x", "y", "ready"}, x and y from -1 to 1 around the joystick's centre
        self.stick_time = 0.0
        # {"id", "key", "name", "restart", "x", "y", "ready", "lift", "steps", "extra"}; key is the button's key, or None for the look finger
        self.aim = None
        self.pointer = None      # (x, y) of the free mouse finger
        self.aim_last = self.aim_ready = 0.0
        self.pending = [0.0, 0.0]       # mouse movement still to be given to the aiming finger
        self.next_pointer = 10

    def key_down(self, key, now=None):
        if key in self.held:
            return  # keyboard auto-repeat
        self.held.add(key)
        buttons = [b for b in self.layout["buttons"] if b["key"] == key]
        names = [b["name"] for b in buttons] + ["Movement"] * (key in self.layout["stick"]["keys"])  # tick() moves the joystick
        self.note("press", f"{key} -> {' + '.join(names) or 'no button'}")
        now = time.perf_counter() if now is None else now
        for button in buttons:
            if self.is_aimed(button):
                if not (self.aim and self.aim["key"]):
                    self._lift_aim(f"{button['name']} pressed", now)
                    self._start_aim(now, button)
                    continue
                if button.get("aim"):
                    continue
            self.next_pointer += 1
            finger = self.next_pointer, button["x"], button["y"]
            if self.is_tap(button):
                if self.aim and not self.aim["key"] and not button.get("keeps_camera"):
                    self._lift_aim(f"tapping {button['name']}", now)
                self.taps.append((now + self.TAP, finger))
            else:
                self.fingers.setdefault(key, []).append(finger)
            self.send(DOWN, *finger)

    def key_up(self, key):
        if key not in self.held:
            return
        self.held.discard(key)
        self.note("release", key)
        if self.aim and self.aim["key"] == key:
            self._lift_aim("key released")
        for finger in self.fingers.pop(key, []):
            self.send(UP, *finger)
            if finger[1] >= 0.5 and self.aim and not self.aim["key"]:
                self._lift_aim("button released")  # it may have gone dead while the button was held

    @staticmethod
    def is_aimed(button):
        return bool(button.get("aim") or button.get("hold") and button["x"] >= 0.5)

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
            if self.aim:  # it stayed down; the game follows it again from the next frame on
                self.aim["ready"] = max(self.aim["ready"], now + self.AIM_SETTLE)

    def mouse_move(self, dx, dy):
        """dx and dy are fractions of the screen width."""
        self.pending[0] += dx * self.layout["speed_x"]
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

    def tick(self, now):
        self._tick_stick(now)
        self._tick_taps(now)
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
        dx, dy = self.pending
        left, right, top, bottom = self.AIM_AREA
        aim = self.aim
        if self.taps:
            return  # the camera would not follow now; the movement waits in pending
        if not aim and self._aimed_held():
            if now >= self.aim_ready:
                self._start_aim(now)  # firing goes on after a restart, also when the mouse has stopped
            return
        if not (dx or dy) and not (aim and aim["lift"]):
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
        if aim["lift"] and now >= aim["lift"]:
            self._lift_aim("no more room, starting again")
            self.aim_ready = now + self.AIM_GAP
            return
        if now < aim["ready"] or aim["lift"]:
            return  # the movement waits in pending, so none of it is lost
        if aim["extra"] and (dx or dy):
            length = math.hypot(dx, dy / self.layout["aspect"])
            aim["x"] += dx / length * aim["extra"]
            aim["y"] += dy / length * aim["extra"]
            aim["extra"] = 0.0
        x = min(right, max(left, aim["x"] + dx))
        y = min(bottom, max(top, aim["y"] + dy))
        rest_x, rest_y = aim["x"] + dx - x, aim["y"] + dy - y
        self.pending = [rest_x if abs(rest_x) > 1e-9 else 0.0, rest_y if abs(rest_y) > 1e-9 else 0.0]
        if (x, y) != (aim["x"], aim["y"]):
            aim["steps"] = [s for s in aim["steps"] if now - s[0] < self.LAST_STEPS] + [(now, x - aim["x"], y - aim["y"])]
            aim["x"], aim["y"] = x, y
            self.send(MOVE, aim["id"], x, y)
        if self.pending[0] or self.pending[1]:  # at the edge
            if aim["restart"]:
                aim["lift"] = now + self.LAST_STEPS
            else:
                self.pending = [0.0, 0.0]  # lifting a held wall or grenade would throw it, so it stops here

    def _aimed_held(self):
        return next((b for b in self.layout["buttons"] if b.get("aim") and b["key"] in self.held), None)

    def _start_aim(self, now, button=None):
        """Put the aiming finger down: on button, or on the fire button while its key is held, or at the Look point."""
        button = button or self._aimed_held()
        start = button or self.layout["look"]
        self.aim = {"id": self.FIRE if button else self.LOOK, "key": button["key"] if button else None,
                    "name": button["name"].lower() if button else "look", "restart": not button or bool(button.get("aim")),
                    "x": start["x"], "y": start["y"], "ready": now + self.AIM_SETTLE, "lift": None, "steps": [],
                    "extra": 0.0 if button else self.DEAD_ZONE}
        self.send(DOWN, self.aim["id"], self.aim["x"], self.aim["y"])
        self.note("camera", f"{self.aim_name()} finger down at {self.aim['x']:.2f}, {self.aim['y']:.2f}")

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
        self.aim = None

    def release_mouse(self):
        """Lift everything the mouse does, and leave the keyboard alone."""
        for key in [k for k in self.held if k.endswith("click")]:
            self.key_up(key)
        self.pointer_up()
        self._lift_aim("mouse unlocked or play stopped")
        self.pending = [0.0, 0.0]

    def release_all(self):
        self.release_mouse()
        for _, finger in self.taps:
            self.send(UP, *finger)
        self.taps = []
        for key in list(self.held):
            self.key_up(key)
        if self.stick:
            self.send(UP, self.STICK, *self._stick_point())
            self.stick = None
