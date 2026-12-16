"""Is auto-run on? Reads the colour of the game's own Run icon from the phone picture on this PC: yellow = on, white = off."""
import ctypes
from ctypes import wintypes

# Points on the runner figure, from the middle of the Run key: fractions of the picture's width and height.
POINTS = ((-0.0168, -0.0270), (-0.0129, -0.0096), (-0.0145, 0.0113), (-0.0168, 0.0218), (-0.0113, -0.0009))
YELLOW = 28  # how much less blue than red and green. In seven recordings: white under 20, yellow over 30


class _Header(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("width", wintypes.LONG), ("height", wintypes.LONG), ("planes", wintypes.WORD),
                ("bits", wintypes.WORD), ("compression", wintypes.DWORD), ("image", wintypes.DWORD), ("xppm", wintypes.LONG),
                ("yppm", wintypes.LONG), ("used", wintypes.DWORD), ("important", wintypes.DWORD)]


def grab(x, y, w, h):
    """A piece of the screen as bytes: blue, green, red, unused for each pixel, from the top left."""
    user32, gdi32 = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    for function in (user32.GetDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap, gdi32.SelectObject):
        function.restype = wintypes.HANDLE
    gdi32.CreateCompatibleDC.argtypes = gdi32.DeleteDC.argtypes = gdi32.DeleteObject.argtypes = [wintypes.HANDLE]
    gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_int]
    gdi32.SelectObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    gdi32.BitBlt.argtypes = [wintypes.HANDLE, *[ctypes.c_int] * 4, wintypes.HANDLE, ctypes.c_int, ctypes.c_int, wintypes.DWORD]
    gdi32.GetDIBits.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
    user32.GetDC.argtypes, user32.ReleaseDC.argtypes = [wintypes.HWND], [wintypes.HWND, wintypes.HANDLE]
    screen = user32.GetDC(None)
    memory = gdi32.CreateCompatibleDC(screen)
    bitmap = gdi32.CreateCompatibleBitmap(screen, w, h)
    data = ctypes.create_string_buffer(w * h * 4)
    try:
        old = gdi32.SelectObject(memory, bitmap)
        done = gdi32.BitBlt(memory, 0, 0, w, h, screen, x, y, 0x00CC0020)
        gdi32.SelectObject(memory, old)
        header = _Header(ctypes.sizeof(_Header), w, -h, 1, 32)
        done = done and gdi32.GetDIBits(memory, bitmap, 0, h, data, ctypes.byref(header), 0)
    finally:
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(memory)
        user32.ReleaseDC(None, screen)
    return data.raw if done else None


def is_on(rect, button, read=grab):
    """rect is the phone picture on the screen, button the Run key. None when the screen can't be read."""
    left, top, width, height = rect
    spots = [(left + (button["x"] + x) * width, top + (button["y"] + y) * height) for x, y in POINTS]
    x0, y0 = int(min(x for x, _ in spots)) - 2, int(min(y for _, y in spots)) - 2
    w, h = int(max(x for x, _ in spots)) + 3 - x0, int(max(y for _, y in spots)) + 3 - y0
    data = read(x0, y0, w, h)
    if not data:
        return None
    found = []
    for x, y in spots:
        blue = green = red = 0
        for row in range(int(y) - y0 - 1, int(y) - y0 + 2):
            for column in range(int(x) - x0 - 1, int(x) - x0 + 2):
                at = (row * w + column) * 4
                blue, green, red = blue + data[at], green + data[at + 1], red + data[at + 2]
        found.append((min(green, red) - blue) / 9)
    return sorted(found)[len(found) // 2] > YELLOW
