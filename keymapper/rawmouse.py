"""Mouse movement straight from the mouse, without Windows pointer speed or acceleration."""
import ctypes
import queue
import struct
import threading
import time
from ctypes import wintypes

WM_INPUT, RID_INPUT, RIDEV_INPUTSINK = 0x00FF, 0x10000003, 0x00000100
HEADER_SIZE = 24  # RAWINPUTHEADER on 64-bit Windows
BUTTONS = {0x01: (1, True), 0x02: (1, False), 0x04: (3, True), 0x08: (3, False), 0x10: (2, True), 0x20: (2, False)}
GAIN = 3.0        # raw steps to screen pixels, so speeds stay close to what a fast Windows pointer gives


class _Device(ctypes.Structure):
    _fields_ = [("page", wintypes.USHORT), ("usage", wintypes.USHORT), ("flags", wintypes.DWORD), ("window", wintypes.HWND)]


class RawMouse:
    """Call attach() and then read() from the thread that runs a message loop; take() from any thread."""

    def __init__(self):
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.user32.CreateWindowExW.restype = wintypes.HWND
        self.user32.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
                                                *[ctypes.c_int] * 4, wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
        self.user32.GetRawInputData.argtypes = [wintypes.HANDLE, wintypes.UINT, wintypes.LPVOID,
                                                ctypes.POINTER(wintypes.UINT), wintypes.UINT]
        self.lock = threading.Lock()
        self.x = self.y = 0
        self.working = False  # becomes True with the first real movement
        self.seen = queue.SimpleQueue()  # for the test log: what each button really did, side buttons too
        self.pressed = {}
        self.clicks = queue.SimpleQueue()  # (button number as in tkinter, pressed)

    def attach(self):
        self.window = self.user32.CreateWindowExW(0, "STATIC", None, 0, 0, 0, 0, 0, wintypes.HWND(-3), None, None, None)
        device = _Device(1, 2, RIDEV_INPUTSINK, self.window)  # generic desktop page, mouse
        self.user32.RegisterRawInputDevices(ctypes.byref(device), 1, ctypes.sizeof(device))

    def read(self, handle):
        size = wintypes.UINT(64)
        data = ctypes.create_string_buffer(64)
        if self.user32.GetRawInputData(handle, RID_INPUT, data, ctypes.byref(size), HEADER_SIZE) < 44:
            return
        flags, = struct.unpack_from("<H", data, HEADER_SIZE)
        changed, = struct.unpack_from("<H", data, HEADER_SIZE + 4)
        x, y = struct.unpack_from("<ii", data, HEADER_SIZE + 12)
        for bit, click in BUTTONS.items():
            if changed & bit:
                self.clicks.put(click)
                self._see(("left", "wheel", "right")[click[0] - 1], click[1])
        if changed & 0xC0:
            side, = struct.unpack_from("<H", data, HEADER_SIZE + 6)
            self._see(f"side {side}", bool(changed & 0x40))
        if flags & 1 or not (x or y):
            return  # a position (remote desktop, tablet) instead of a movement, or only a button
        with self.lock:
            self.x += x
            self.y += y
            self.working = True

    def _see(self, name, down):
        now = time.perf_counter()
        if down:
            self.pressed[name] = now
            self.seen.put(f"{name} button down")
        else:
            self.seen.put(f"{name} button up after {(now - self.pressed.pop(name, now)) * 1000:.0f} ms")

    def take_seen(self):
        seen = []
        while not self.seen.empty():
            seen.append(self.seen.get())
        return seen

    def take_clicks(self):
        clicks = []
        while not self.clicks.empty():
            clicks.append(self.clicks.get())
        return clicks

    def take(self):
        """Movement since the last call, in pixels."""
        with self.lock:
            x, y, self.x, self.y = self.x, self.y, 0, 0
        return x * GAIN, y * GAIN
