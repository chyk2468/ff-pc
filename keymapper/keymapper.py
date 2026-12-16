"""Keyboard and mouse buttons on top of the scrcpy "Phone Screen" window.

Usage: keymapper.py [layout name]    (default: free-fire; each name is its own file in layouts/)
A layout belongs to one game and has its own keys, settings and test logs. With "camera": false the mouse never turns a
camera: it stays a finger at the pointer while the keys press their buttons.
"""
import ctypes
import json
import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
from ctypes import wintypes
from pathlib import Path
from tkinter import messagebox

import runicon
from rawmouse import WM_INPUT, RawMouse
from settings import SettingsWindow
from testlog import TestLog
from touch import Mapper, Phone

HERE = Path(__file__).resolve().parent
WINDOW_TITLE = "Phone Screen"
CLEAR = "#010203"  # this exact colour is see-through
ACCENT, DARK = "#ffb800", "#15181d"
user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.FindWindowW.restype = user32.GetForegroundWindow.restype = wintypes.HWND
user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
for _name in ("SetForegroundWindow", "IsIconic"):
    getattr(user32, _name).argtypes = [wintypes.HWND]
user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]

user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]

MOUSE_KEYS = {1: "Left click", 2: "Middle click", 3: "Right click"}
VK_NAMES = {8: "Backspace", 9: "Tab", 13: "Enter", 16: "Shift", 17: "Ctrl", 18: "Alt", 20: "Caps", 32: "Space",
            33: "PgUp", 34: "PgDn", 35: "End", 36: "Home", 37: "Left", 38: "Up", 39: "Right", 40: "Down", 45: "Ins",
            186: ";", 187: "=", 188: ",", 189: "-", 190: ".", 191: "/", 192: "`", 219: "[", 220: "\\", 221: "]", 222: "'",
            **{c: chr(c) for c in (*range(48, 58), *range(65, 91))},
            **{96 + n: f"Num{n}" for n in range(10)}, **{111 + n: f"F{n}" for n in range(2, 6)}}
KEY_VKS = {name: vk for vk, name in VK_NAMES.items()} | {"Left click": 1, "Right click": 2, "Middle click": 4}
VK_ESC, VK_DELETE = 27, 46
def ordinal(number):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(number, f"{number}th")


HOTKEYS = {112: "play", 117: "labels", 118: "settings", 119: "edit"}  # F1, F6, F7, F8
PLAYING = ("play", "free")  # mouse locked to the camera, and mouse unlocked; the keys work in both
DIRECTIONS = ("up", "left", "down", "right")


def load_layout(path):
    layout = json.loads(path.read_text(encoding="utf-8"))
    old_speed = layout.pop("sensitivity", 0.4)  # layouts saved before X and Y were separate
    for name, value in {"speed_x": old_speed, "speed_y": old_speed, "raw_mouse": True,
                        "glide": 0.06, "label_opacity": 0.45, "label_size": 0.019, "labels": True, "test_log": True}.items():
        layout.setdefault(name, value)
    layout.setdefault("look", {"x": 0.745, "y": 0.5})
    layout.setdefault("turn_gap", {})  # per key with several buttons: seconds between one press and the next
    for name in ("fire_drag", "fire_x", "fire_y"):  # from when the mouse dragged the fire button
        layout.pop(name, None)
    for button in layout["buttons"]:
        button.pop("drag", None)
    if not any(button.get("aim") for button in layout["buttons"]):
        for button in layout["buttons"]:
            if button["name"] == "Fire":
                button["aim"] = True  # the mouse aims with this button's finger while its key is held
    for button in layout["buttons"]:
        button.setdefault("keeps_camera", button["name"] == "Jump")
        button.setdefault("hold", any(w in button["name"].lower() for w in ("grenade", "wall")))  # held to aim, used on release
    return layout


def window_pid(hwnd):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


class App:
    def __init__(self, layout_name):
        self.path = HERE / "layouts" / f"{layout_name}.json"
        self.layout = load_layout(self.path)
        self.game = layout_name.replace("-", " ").title()
        self.camera = self.layout.get("camera", True)  # the mouse turns the camera
        self.phone = Phone()
        self.mode = "mouse"
        self.rect = None           # where the phone picture is on the PC screen: x, y, w, h
        self.selected = None
        self.stick_step = 0        # which of up/left/down/right the next key press sets
        self.drag = None
        self.visible = True
        self.hotkeys = queue.Queue()
        self.raw = RawMouse()
        self.log = TestLog(HERE.parent / ("Test logs" if layout_name == "free-fire" else f"Test logs - {self.game}"))
        self.moved = [0, 0]        # mouse movement since the last line about it in the log
        self.last_loop = self.last_moved = 0.0
        self.mapper = Mapper(self.send, self.layout, note=self.note)
        self._build_windows()
        threading.Thread(target=self._listen_hotkeys, daemon=True).start()
        threading.Thread(target=self._watch_run, daemon=True).start()
        ctypes.WinDLL("winmm").timeBeginPeriod(1)  # lets the play loop run every few ms
        self.follow()
        self.set_mode("mouse")
        self.loop()

    # ---- windows -------------------------------------------------------------------------------
    def _build_windows(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.report_callback_exception = self._on_error
        # catcher: almost invisible, receives clicks and keys. hud: draws the buttons.
        self.catcher, self.hud, self.bar = (tk.Toplevel(self.root) for _ in range(3))
        for window in (self.catcher, self.hud, self.bar):
            window.overrideredirect(True)
            window.attributes("-topmost", True)
            window.withdraw()
        self.catcher.attributes("-alpha", 0.01)
        self.catcher.configure(bg="black")
        self.hud.attributes("-transparentcolor", CLEAR)
        self.canvas = tk.Canvas(self.hud, bg=CLEAR, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        for widget in (self.catcher, self.canvas):
            widget.bind("<ButtonPress>", self.on_press)
            widget.bind("<ButtonRelease>", self.on_release)
            widget.bind("<B1-Motion>", self.on_drag)
            widget.bind("<MouseWheel>", self.on_wheel)
        self.root.bind_all("<KeyPress>", self.on_key)
        self.root.bind_all("<KeyRelease>", self.on_key_up)
        self.root.unbind_all("<<NextWindow>>")  # Tab is a game key here
        self.root.unbind_all("<<PrevWindow>>")

        self.settings = SettingsWindow(self)
        self.bar.configure(bg=DARK, padx=8, pady=5)
        top = tk.Frame(self.bar, bg=DARK)
        top.pack()
        tk.Label(top, text=self.game, bg=DARK, fg=ACCENT, font=("Segoe UI", 11, "bold")).pack(side="left", padx=(2, 8))
        self.mode_buttons = {
            "mouse": self._button(top, "Mouse", lambda: self.set_mode("mouse")),
            "edit": self._button(top, "Edit keys (F8)", lambda: self.set_mode("edit")),
            "play": self._button(top, "Play (F1)", lambda: self.set_mode("play")),
            "settings": self._button(top, "Settings (F7)", lambda: self.set_mode("settings"))}
        self.labels_button = self._button(top, "", self.toggle_labels)
        self.debug_button = self._button(top, "", self.toggle_debug)
        self._button(top, "Exit", self.close)
        self.tools = tk.Frame(top, bg=DARK)
        for name in MOUSE_KEYS.values():
            self._button(self.tools, name, lambda n=name: self.assign(n))
        self._button(self.tools, "Duplicate", self.duplicate_selected)
        self._button(self.tools, "Delete", self.delete_selected)
        self.status = tk.Label(self.bar, bg=DARK, fg="white", font=("Segoe UI", 11))
        self.status.pack(pady=(4, 0))

    def _button(self, parent, text, command):
        button = tk.Button(parent, text=text, command=command, takefocus=0, relief="flat", bg="#2b313a", fg="white",
                           activebackground=ACCENT, font=("Segoe UI", 10), padx=8, pady=2)
        button.pack(side="left", padx=3)
        return button

    def _on_error(self, kind, error, trace):
        if self.mode in PLAYING or isinstance(error, OSError):
            self.mapper.held.clear()
            self.mapper.pointer = None
            self.mapper.taps = []
            self.mapper.fingers.clear()
            self.mapper.stick = self.mapper.aim = None
            self.mode = "mouse"
            self.catcher.withdraw()
            self.hud.withdraw()
        sys.__excepthook__(kind, error, trace)
        self.log.write("error", f"{kind.__name__}: {error}")
        self.log.stop()
        text = "Phone disconnected. Check the cable, then open this again." if isinstance(error, OSError) else str(error)
        self.bar.deiconify()
        self.say(text)

    def toggle_debug(self):
        self.layout["test_log"] = not self.layout["test_log"]
        self.save()
        self.show_debug()
        self.say("Debug is on: the next play is also recorded as a video." if self.layout["test_log"]
                 else "Debug is off: no video. The text log is still saved.")

    def toggle_labels(self):
        """F6: show or hide the key labels on the phone picture. The keys work the same either way."""
        self.layout["labels"] = not self.layout["labels"]
        self.save()
        self.show_debug()
        self.show_labels()
        self.draw()
        if self.mode not in PLAYING:
            self.say("Key labels are shown while you play. F6 hides them." if self.layout["labels"]
                     else "Key labels are hidden while you play. The keys still work. F6 shows them.")

    def show_labels(self):
        """Without labels only the warning signs are left, and those must be easy to read."""
        plain = self.mode in PLAYING and self.layout["labels"]
        self.hud.attributes("-alpha", self.layout["label_opacity"] if plain else 0.85)

    def show_debug(self):
        self.labels_button.configure(text="Labels: shown (F6)" if self.layout["labels"] else "Labels: hidden (F6)")
        on = self.layout["test_log"]
        self.debug_button.configure(text="Debug video: on" if on else "Debug video: off", bg="#b3261e" if on else "#2b313a")

    def say(self, text):
        self.status.configure(text=text)
        self.place_bar()

    # ---- following the phone window --------------------------------------------------------------
    def follow(self):
        """Keep the overlay on the phone picture, and out of the way of other apps."""
        self.phone_window = user32.FindWindowW(None, WINDOW_TITLE)
        if not self.phone_window:
            return self.close()
        front = user32.GetForegroundWindow()
        in_front = window_pid(front) in (os.getpid(), window_pid(self.phone_window)) if front else self.visible
        in_front = in_front and not user32.IsIconic(self.phone_window)
        if in_front != self.visible:
            self.visible = in_front
            if not in_front and self.mode in PLAYING:
                self.set_mode("mouse")
            self.show_windows()
        if self.mode in PLAYING and front and window_pid(front) == window_pid(self.phone_window):
            self.catcher.focus_force()  # a click beside the picture must not take the keys away
        self.fit()
        self.root.after(300, self.follow)

    def fit(self):
        """Lay the overlay exactly over the phone picture."""
        client, origin = wintypes.RECT(), wintypes.POINT()
        user32.GetClientRect(self.phone_window, ctypes.byref(client))
        user32.ClientToScreen(self.phone_window, ctypes.byref(origin))
        self.client = origin.x, origin.y, client.right, client.bottom
        pw, ph = self.phone.size if self.phone.size[0] else (16, 9)
        scale = min(client.right / pw, client.bottom / ph)
        w, h = max(1, round(pw * scale)), max(1, round(ph * scale))
        rect = origin.x + (client.right - w) // 2, origin.y + (client.bottom - h) // 2, w, h
        if rect != self.rect:
            self.rect = rect
            for window in (self.catcher, self.hud):
                window.geometry(f"{w}x{h}+{rect[0]}+{rect[1]}")
            self.place_bar()
            self.draw()

    def place_bar(self):
        self.bar.update_idletasks()
        x, y, w, _ = self.client
        self.bar.geometry(f"+{x + (w - self.bar.winfo_reqwidth()) // 2}+{y + 4}")

    def show_windows(self):
        shown = {"mouse": (self.bar,), "edit": (self.catcher, self.hud, self.bar),
                 "play": (self.hud, self.catcher), "free": (self.hud, self.catcher),
                 "settings": (self.hud, self.bar, self.settings.window)}[self.mode] if self.visible else ()
        for window in (self.catcher, self.hud, self.bar, self.settings.window):
            if window not in shown:
                window.withdraw()
        for window in shown:  # last one ends up on top
            window.deiconify()
            window.lift()

    # ---- modes -------------------------------------------------------------------------------------
    def send(self, action, pointer, x, y):
        self.phone.touch(action, pointer, x, y)
        self.log.step(("down", "up", "move")[action], pointer, x, y)

    def note(self, kind, text):
        self.log.write(kind, text)
        if kind in ("press", "release"):
            self.log.held(sorted(self.mapper.held))

    def note_phone(self, when):
        """The phone's heat, in the background because the phone answers slowly."""
        def read():
            try:
                self.log.write("phone", f"{when}: {self.phone.heat()}")
            except (RuntimeError, OSError, subprocess.TimeoutExpired):
                pass  # only information; the touch link reports real problems
        threading.Thread(target=read, daemon=True).start()

    def set_mode(self, mode):
        self.close_turns()
        self.mapper.release_all()
        self.log.stop()
        self.drop_unfinished()
        if mode in ("edit", "play"):
            w, h = self.phone.refresh_size()
            self.fit()
            if w < h:
                mode = "mouse"
                self.say("Turn the phone sideways first: open the game, then try again.")
            self.layout["aspect"] = w / h
        self.mode, self.selected, self.drag = "free" if mode == "play" and not self.camera else mode, None, None
        for name, button in self.mode_buttons.items():
            button.configure(bg=ACCENT if name == mode else "#2b313a", fg="black" if name == mode else "white")
        self.show_debug()
        if mode == "edit":
            self.tools.pack(side="left", padx=(14, 0))
        else:
            self.tools.pack_forget()
        self.show_labels()
        self.catcher.configure(cursor={"play": "none", "free": "arrow"}.get(self.mode, "crosshair"))
        self.visible = True
        self.show_windows()
        self.draw()
        if mode == "mouse":
            if self.phone_window:
                user32.SetForegroundWindow(self.phone_window)
            if not self.status.cget("text").startswith("Turn"):
                self.say("The mouse works like a finger. F1 = play, F8 = edit keys.")
        elif mode == "settings":
            self.settings.open()
            self.say("Every change saves by itself. Close Settings or press Esc when you are done.")
        else:
            self.catcher.focus_force()
        if mode == "edit":
            self.say("Click a button and press a key. Click an empty spot to add one. Drag to move. Everything saves by itself.")
        if mode == "play":
            if self.camera:
                self.center_mouse()
            self.log.start(self.rect, (self.root.winfo_screenwidth(), self.root.winfo_screenheight()), self.layout["test_log"])
            self.log.write("settings", ", ".join(f"{k} {v}" for k, v in self.layout.items() if k not in ("buttons", "stick")))
            self.note_phone("heat at the start")
            self.moved, self.last_loop = [0, 0], time.perf_counter()

    def center_mouse(self):
        self.center = self.rect[0] + self.rect[2] // 2, self.rect[1] + self.rect[3] // 2
        user32.SetCursorPos(*self.center)
        self.raw.take()  # forget movement and clicks from before this moment
        self.raw.take_clicks()
        self.clicked = 0.0

    def toggle_lock(self):
        """F1 while playing: the mouse turns the camera, or it is a free pointer. Keys stay pressed through the switch."""
        self.mapper.release_mouse()
        self.mode = "free" if self.mode == "play" else "play"
        self.catcher.configure(cursor="none" if self.mode == "play" else "arrow")
        self.note("mouse", "locked to the camera (F1)" if self.mode == "play" else "unlocked (F1)")
        if self.mode == "play":
            self.center_mouse()
        self.draw()

    def _watch_run(self):
        """Tells the mapper whether auto-run is on, because the game then turns the camera at less than half speed."""
        while True:
            time.sleep(0.015 if self.mode in PLAYING else 0.2)
            button = next((b for b in self.layout["buttons"] if b["name"] == "Run"), None)
            if self.mode not in PLAYING or not self.visible or not button:
                self.mapper.auto_run = False
                continue
            on = runicon.is_on(self.rect, button)
            if on is not None and on != self.mapper.auto_run:
                self.mapper.auto_run = on
                self.log.write("run", "auto-run on" if on else "auto-run off")

    def _listen_hotkeys(self):
        for vk in HOTKEYS:
            if not user32.RegisterHotKey(None, vk, 0x4000, vk):
                print(f"F{vk - 111} is used by another program; use the buttons on the bar instead.")
        self.raw.attach()
        message = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
            if message.message == WM_INPUT:
                if self.mode == "play":
                    self.raw.read(message.lParam)
                user32.DefWindowProcW(message.hWnd, message.message, message.wParam, message.lParam)
            elif message.message == 0x0312:
                self.hotkeys.put(HOTKEYS[message.wParam])

    def loop(self):
        self.root.after(4 if self.mode in PLAYING else 40, self.loop)
        while not self.hotkeys.empty():
            mode = self.hotkeys.get()
            if mode == "labels":
                if self.visible:
                    self.toggle_labels()
            elif self.visible and mode == "play" and self.mode in PLAYING:
                if self.camera:
                    self.toggle_lock()
                else:
                    self.set_mode("mouse")
            elif self.visible:
                self.set_mode("mouse" if self.mode == mode else mode)
        if self.mode not in PLAYING:
            return
        now = time.perf_counter()
        if now - self.last_loop > 0.03:
            self.log.write("slow", f"the app itself paused for {(now - self.last_loop) * 1000:.0f} ms")
        self.last_loop = now
        if self.mode == "play":
            self.read_mouse()
            self.read_clicks()
        elif self.mapper.pointer and not user32.GetAsyncKeyState(1) & 0x8000:
            self.mapper.pointer_up()
        for key in list(self.mapper.held):  # never leave a key stuck if Windows ate its release
            if key.endswith("click") and now - self.clicked < 0.05:
                continue  # Windows may report a fresh click here a moment later than the mouse does
            if not user32.GetAsyncKeyState(KEY_VKS[key]) & 0x8000:
                self.mapper.key_up(key)
        self.mapper.tick(time.perf_counter())
        if any(self.moved) and now - self.last_moved > 0.1:
            aim = self.mapper.aim
            place = f"{self.mapper.aim_name()} finger at {aim['x']:.2f}, {aim['y']:.2f}" if aim else "aiming finger restarting"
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
            self.log.step("mouse", dx, dy)
            self.moved[0] += dx
            self.moved[1] += dy

    def read_clicks(self):
        """Clicks straight from the mouse: they count even when Windows gives the click to another window."""
        for text in self.raw.take_seen():
            self.log.write("button", text)
        for number, pressed in self.raw.take_clicks():
            if pressed:
                self.clicked = time.perf_counter()
                self.mapper.key_down(MOUSE_KEYS[number])
            else:
                self.mapper.key_up(MOUSE_KEYS[number])

    # ---- input --------------------------------------------------------------------------------------
    def on_key(self, event):
        if event.keycode in HOTKEYS:  # arrives here only when another program owns the hotkey
            self.hotkeys.put(HOTKEYS[event.keycode])
        elif self.mode in PLAYING:
            if event.keycode == VK_ESC:
                self.set_mode("mouse")
            elif event.keycode in VK_NAMES:
                self.mapper.key_down(VK_NAMES[event.keycode])
        elif self.mode == "edit":
            if event.keycode == VK_ESC:
                self.select(None)
            elif event.keycode == VK_DELETE:
                self.delete_selected()
            elif event.keycode in VK_NAMES:
                self.assign(VK_NAMES[event.keycode])
        elif self.mode == "settings":
            if event.keycode == VK_ESC:
                if not self.settings.cancel_capture():
                    self.set_mode("mouse")
            elif event.keycode in VK_NAMES:
                self.settings.captured(VK_NAMES[event.keycode])
        return "break"

    def on_key_up(self, event):
        if self.mode in PLAYING and event.keycode in VK_NAMES:
            self.mapper.key_up(VK_NAMES[event.keycode])
        return "break"

    def on_press(self, event):
        if self.mode in PLAYING:
            if self.mode == "free" and event.num == 1:
                self.mapper.pointer_down(*self.to_phone(event))
            elif event.num in MOUSE_KEYS and not (self.mode == "play" and self.raw.working):  # read_clicks() does these
                self.mapper.key_down(MOUSE_KEYS[event.num])
            return
        if self.mode != "edit" or event.num != 1:
            return
        self.catcher.focus_force()
        x, y = self.to_phone(event)
        item = self.item_at(x, y)
        if item is not self.selected:
            self.drop_unfinished()
        if item is None and event.y_root < self.bar.winfo_rooty() + self.bar.winfo_height() + 10:
            self.select(None)
            return self.say("That is too close to this bar to add a button. Click lower on the picture.")
        if item is None:
            item = {"name": "New", "key": "", "x": x, "y": y, "hold": False}
            self.layout["buttons"].append(item)
            self.save()
        self.drag = item, x - item["x"], y - item["y"], event.x_root, event.y_root, False
        self.select(item)

    def on_drag(self, event):
        if self.mode == "free":
            return self.mapper.pointer_move(*self.to_phone(event))
        if self.mode != "edit" or not self.drag:
            return
        item, ox, oy, sx, sy, moving = self.drag
        if not moving and abs(event.x_root - sx) + abs(event.y_root - sy) < 5:
            return
        self.drag = item, ox, oy, sx, sy, True
        x, y = self.to_phone(event)
        item["x"], item["y"] = min(0.995, max(0.005, x - ox)), min(0.99, max(0.01, y - oy))
        self.draw()

    def on_release(self, event):
        if self.mode in PLAYING:
            if event.num == 1:
                self.mapper.pointer_up()
            if event.num in MOUSE_KEYS and not (self.mode == "play" and self.raw.working):
                self.mapper.key_up(MOUSE_KEYS[event.num])
        elif self.drag and event.num == 1:
            if self.drag[5]:
                self.save()
            self.drag = None

    def on_wheel(self, event):
        stick = self.layout["stick"]
        if self.mode == "edit" and self.selected is stick:
            stick["radius"] = min(0.12, max(0.02, stick["radius"] + (0.004 if event.delta > 0 else -0.004)))
            self.save()
            self.draw()

    def to_phone(self, event):
        x, y, w, h = self.rect
        return (event.x_root - x) / w, (event.y_root - y) / h

    # ---- editing --------------------------------------------------------------------------------------
    def items(self):
        return [*self.layout["buttons"], *([self.layout["look"]] if self.camera else []), self.layout["stick"]]

    def radius(self, item):
        return item.get("radius", self.layout["label_size"])

    def item_at(self, x, y):
        aspect = self.rect[2] / self.rect[3]
        near = [(((x - i["x"]) ** 2 + ((y - i["y"]) / aspect) ** 2) ** 0.5 / self.radius(i), n)
                for n, i in enumerate(self.items())]
        distance, index = min(near)
        return self.items()[index] if distance <= 1 else None

    def select(self, item):
        self.selected, self.stick_step = item, 0
        if item is not None and self.turn_order(item):
            self.open_turns(item["key"])
        else:
            self.close_turns()
        if item is self.layout["stick"]:
            self.say(f"{item.get('name', 'Movement')}: press 4 keys in order: up, left, down, right. Mouse wheel changes its size.")
        elif item is self.layout["look"]:
            self.say("Mouse look starts here. Keep it on an empty place, in the middle of the right half.")
        elif item:
            self.say(f"{item['name']}: press a key, or choose a mouse button above. Duplicate copies it, Delete removes it.")
        self.draw()

    def turn_order(self, item):
        """'1st', '2nd', ... for a button that shares its key with a hold button; otherwise None."""
        key = item.get("key")
        buttons = [b for b in self.layout["buttons"] if b.get("key") == key]
        if not key or not any(b is item for b in buttons) or len(buttons) < 2 or not any(b.get("hold") for b in buttons):
            return None
        return ordinal(next(n for n, b in enumerate(buttons) if b is item) + 1)

    def open_turns(self, key):
        """Small panel: the order of the buttons on one key, and the delay between their turns."""
        self.close_turns()
        buttons = [b for b in self.layout["buttons"] if b.get("key") == key]
        win = tk.Toplevel(self.root, bg="#15181d", padx=12, pady=10)
        win.title(f"Key {key}: taking turns")
        win.attributes("-topmost", True)
        win.resizable(False, False)
        win.protocol("WM_DELETE_WINDOW", self.close_turns)
        tk.Label(win, text=f"Key {key}: one press does these in this order, with the delay between each.", bg="#15181d", fg="white",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        for n, button in enumerate(buttons):
            row = tk.Frame(win, bg="#15181d")
            row.pack(fill="x", pady=2)
            kind = "hold" if button.get("hold") else "tap"
            tk.Label(row, text=f"{ordinal(n + 1)}  {button['name']}  ({kind})", bg="#15181d", fg="white", width=34,
                     anchor="w", font=("Segoe UI", 10)).pack(side="left")
            tk.Button(row, text="up", width=5, command=lambda b=button: self.move_turn(key, b, -1)).pack(side="left", padx=2)
            tk.Button(row, text="down", width=5, command=lambda b=button: self.move_turn(key, b, 1)).pack(side="left")
        gap = self.layout.setdefault("turn_gap", {}).get(key, Mapper.TURN_GAP)
        row = tk.Frame(win, bg="#15181d")
        row.pack(fill="x", pady=(8, 2))
        tk.Label(row, text="Delay between each button (ms):", bg="#15181d", fg="white", font=("Segoe UI", 10)).pack(side="left")
        entry = tk.Entry(row, width=8, justify="right", font=("Segoe UI", 11, "bold"), bg="#2b313a", fg="white",
                         insertbackground="white", relief="flat")
        entry.insert(0, str(round(gap * 1000)))
        entry.pack(side="left", padx=6)
        message = tk.Label(win, text="Type any number of milliseconds, 0 or more. Press Enter to save.", bg="#15181d",
                           fg="#aab2bd", font=("Segoe UI", 9))
        message.pack(anchor="w")

        def apply(_=None):
            try:
                ms = int(entry.get().strip())
            except ValueError:
                ms = None
            if ms is None or ms < 0 or ms > 60000:
                message.configure(text="Type a whole number from 0 to 60000 (one minute).", fg="#ff3b30")
                return
            self.set_turn_gap(key, ms)
            message.configure(text=f"Saved: {ms} ms between each button.", fg="#aab2bd")

        entry.bind("<Return>", apply)
        entry.bind("<FocusOut>", apply)
        tk.Button(row, text="Save", command=apply, bg="#2b313a", fg="white", relief="flat").pack(side="left")
        win.geometry(f"+{self.rect[0] + 10}+{self.rect[1] + 70}")
        self.turns_window = win

    def close_turns(self):
        window = getattr(self, "turns_window", None)
        if window is not None:
            window.destroy()
        self.turns_window = None

    def set_turn_gap(self, key, milliseconds):
        self.layout.setdefault("turn_gap", {})[key] = round(float(milliseconds) / 1000, 3)
        self.save()

    def move_turn(self, key, button, step):
        """Swap this button with its neighbour on the same key: that changes which turn it has."""
        positions = [n for n, b in enumerate(self.layout["buttons"]) if b.get("key") == key]
        index = next(n for n, p in enumerate(positions) if self.layout["buttons"][p] is button)
        other = index + step
        if 0 <= other < len(positions):
            a, b = positions[index], positions[other]
            self.layout["buttons"][a], self.layout["buttons"][b] = self.layout["buttons"][b], self.layout["buttons"][a]
            self.save()
            self.draw()
            self.open_turns(key)

    def drop_unfinished(self):
        """Forget buttons that were added by a click but never given a key or a name."""
        kept = [b for b in self.layout["buttons"] if b["key"] or b["name"] != "New"]
        if len(kept) != len(self.layout["buttons"]):
            self.layout["buttons"] = kept
            self.save()

    def bind(self, item, key, direction=None):
        """Give key to a button, or to one movement direction. Returns the names of everything else that key presses too."""
        stick = self.layout["stick"]
        if item is stick:
            stick["keys"] = ["" if used == key else used for used in stick["keys"]]  # one key can't move two ways
            stick["keys"][direction] = key
        else:
            item["key"] = key
        self.save()
        self.draw()
        return " and ".join([b["name"] for b in self.layout["buttons"] if b["key"] == key and b is not item]
                            + ["Movement"] * (key in stick["keys"] and item is not stick))

    def assign(self, key):
        item = self.selected
        if not item or item is self.layout["look"]:
            return self.say("Click a button on the picture first.")
        if item is self.layout["stick"]:
            also = self.bind(item, key, self.stick_step)
            self.stick_step = (self.stick_step + 1) % 4
            text = f"Saved. Next: {DIRECTIONS[self.stick_step]}." if self.stick_step else "Movement keys saved."
        else:
            also = self.bind(item, key)
            text = f"{item['name']} = {key}. Saved."
        self.say(text + (f" {key} also presses {also}." if also else ""))

    def duplicate_selected(self):
        source = self.selected
        if not any(source is b for b in self.layout["buttons"]):
            return self.say("Click a button first, then Duplicate.")
        names, number = {b["name"] for b in self.layout["buttons"]}, 2
        while f"{source['name']} {number}" in names:
            number += 1
        step = 0.05 if source["x"] < 0.9 else -0.05
        copy = {**source, "name": f"{source['name']} {number}", "x": source["x"] + step}
        self.layout["buttons"].append(copy)
        self.save()
        self.select(copy)
        self.say(f"{copy['name']} added with the same key. Drag it into place, or press another key to change it.")

    def remove(self, item):
        self.layout["buttons"] = [b for b in self.layout["buttons"] if b is not item]
        self.save()
        self.draw()

    def delete_selected(self):
        if any(self.selected is b for b in self.layout["buttons"]):
            self.remove(self.selected)
            self.select(None)
            self.say("Button removed.")
        else:
            self.say("Click a button first. Movement and mouse look can't be removed.")

    def save(self):
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.layout, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.path)

    def draw(self):
        self.canvas.delete("all")
        if self.mode == "mouse":
            return
        _, _, w, h = self.rect
        if self.mode in PLAYING and self.layout["test_log"]:
            self.canvas.create_text(8, 8, text="REC", anchor="nw", fill="#ff3b30", font=("Segoe UI", 11, "bold"))
        if self.mode == "free" and self.camera:
            self.canvas.create_rectangle(w / 2 - 250, 56, w / 2 + 250, 96, fill="#b3261e", outline="white", width=2)
            self.canvas.create_text(w / 2, 76, text="MOUSE UNLOCKED: click does not fire. F1 = lock", fill="white",
                                    font=("Segoe UI", 13, "bold"))
        if self.mode in PLAYING and not self.layout["labels"]:
            return
        for item in self.items():
            x, y, r = item["x"] * w, item["y"] * h, self.radius(item) * w
            chosen = item is self.selected
            if item is self.layout["look"] and self.mode != "edit":
                continue
            stick = item is self.layout["stick"]
            self.canvas.create_oval(x - r, y - r, x + r, y + r, width=3 if chosen else 2,
                                    fill=ACCENT if chosen and not stick else "" if stick else DARK,
                                    outline=ACCENT if chosen or stick else "white")
            if stick:
                for key, dx, dy in zip(item["keys"], (0, -1, 0, 1), (-1, 0, 1, 0)):
                    cx, cy = x + dx * r * 0.65, y + dy * r * 0.65
                    self.canvas.create_rectangle(cx - 15, cy - 13, cx + 15, cy + 13, fill=DARK, outline="")
                    self.canvas.create_text(cx, cy, text=key or "?", fill="white", font=("Segoe UI", 12, "bold"))
                continue
            order = self.turn_order(item)
            if order:  # which turn this button has on its key: 1st, 2nd, 3rd
                self.canvas.create_text(x, y - r - 3, text=order, anchor="s", fill=ACCENT, font=("Segoe UI", 9, "bold"))
            label = "Look" if item is self.layout["look"] else item["key"].replace(" click", "\nclick") or "?"
            self.canvas.create_text(x, y, text=label, justify="center", fill="black" if chosen else "white",
                                    font=("Segoe UI", 8 if len(label) > 3 else 13, "bold"))

    def close(self):
        try:
            self.mapper.release_all()
        except OSError:
            pass  # the phone is already gone
        self.log.stop()  # the program ends only after the video is closed properly
        self.phone.close()
        self.root.destroy()


def wait_for_phone_window(options=()):
    """options are the layout's own "phone_screen" settings. They count only when the phone screen is opened here."""
    if user32.FindWindowW(None, WINDOW_TITLE):
        return
    subprocess.Popen(["cmd", "/c", str(HERE.parent / "Phone Screen.bat"), *options], creationflags=subprocess.CREATE_NEW_CONSOLE)
    for _ in range(60):
        time.sleep(0.5)
        if user32.FindWindowW(None, WINDOW_TITLE):
            return
    raise RuntimeError("The phone screen did not open. Check the cable and unlock the phone.")


def main():
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # real pixels, so buttons line up
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    running = kernel32.CreateMutexW(None, False, "PhoneKeysRunning")  # Windows frees it when this program ends
    if running and ctypes.get_last_error() == 183:  # it existed already
        return messagebox.showinfo("Phone keys", "The keys are already open for a game. Click Exit on that bar first, then start this one.")
    try:
        name = sys.argv[1] if len(sys.argv) > 1 else "free-fire"
        wait_for_phone_window(load_layout(HERE / "layouts" / f"{name}.json").get("phone_screen", ()))
        app = App(name)
    except Exception as error:
        messagebox.showerror("Phone keys", str(error))
        raise
    app.root.mainloop()


if __name__ == "__main__":
    main()
