def sub(path, pairs):
    s=open(path,encoding="utf-8").read()
    for a,b in pairs:
        assert s.count(a)==1,(s.count(a),a)
        s=s.replace(a,b)
    open(path,"w",encoding="utf-8",newline="\n").write(s)
sub("keymapper/keymapper.py",[
('from settings import','from rawmouse import WM_INPUT, RawMouse\nfrom settings import'),
('"fire_y": 0.7,\n','"fire_y": 0.7, "raw_mouse": True,\n'),
('''        self.hotkeys = queue.Queue()
''','''        self.hotkeys = queue.Queue()
        self.raw = RawMouse()
'''),
('''        message = wintypes.MSG()
        while''','''        self.raw.attach()
        message = wintypes.MSG()
        while'''),
('''            if message.message == 0x0312:
''','''            if message.message == WM_INPUT:
                if self.mode == "play":
                    self.raw.read(message.lParam)
                user32.DefWindowProcW(message.hWnd, message.message, message.wParam, message.lParam)
            elif message.message == 0x0312:
'''),
('''            user32.SetCursorPos(*self.center)
            self.mapper.mouse_move(dx''','''            user32.SetCursorPos(*self.center)
        if self.layout["raw_mouse"] and self.raw.working:
            dx, dy = self.raw.take()
        if dx or dy:
            self.mapper.mouse_move(dx'''),
('''            user32.SetCursorPos(*self.center)

    def _listen''','''            user32.SetCursorPos(*self.center)
            self.raw.take()  # forget movement from before play started

    def _listen'''),
('''user32.SetWindowLongW''','''user32.SetWindowLongW''') if False else ('''MOUSE_KEYS = {1:''','''user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]

MOUSE_KEYS = {1:'''),
])
sub("keymapper/settings.py",[('''"Drag the fire button with the mouse")
''','''"Drag the fire button with the mouse")
        self._switch(camera, layout, "raw_mouse", "Steady mouse (ignore Windows acceleration)")
''')])
