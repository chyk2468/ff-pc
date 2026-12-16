import re,sys
def sub(path, pairs):
    s=open(path,encoding="utf-8").read()
    for a,b in pairs:
        assert s.count(a)==1,(s.count(a),a)
        s=s.replace(a,b)
    open(path,"w",encoding="utf-8",newline="\n").write(s)
sub("keymapper/touch.py",[('''        speed = self.layout["sensitivity"]
        self.pending[0] += dx * speed
        self.pending[1] += dy * speed * self.layout["aspect"]''','''        self.pending[0] += dx * self.layout["speed_x"]
        self.pending[1] += dy * self.layout["speed_y"] * self.layout["aspect"]''')])
sub("keymapper/keymapper.py",[
('from touch import Mapper, Phone\n','from settings import SettingsWindow\nfrom touch import Mapper, Phone\n'),
('for n in range(1, 8)}}','for n in range(1, 7)}}'),
('HOTKEYS = {119: "edit", 120: "play"}  # F8, F9','HOTKEYS = {118: "settings", 119: "edit", 120: "play"}  # F7, F8, F9\nDIRECTIONS = ("up", "left", "down", "right")'),
('''def window_pid(hwnd):''','''def load_layout(path):
    layout = json.loads(path.read_text(encoding="utf-8"))
    old_speed = layout.pop("sensitivity", 0.4)  # layouts saved before X and Y were separate
    for name, value in {"speed_x": old_speed, "speed_y": old_speed, "label_opacity": 0.45, "label_size": 0.019}.items():
        layout.setdefault(name, value)
    return layout


def window_pid(hwnd):'''),
('self.layout = json.loads(self.path.read_text(encoding="utf-8"))','self.layout = load_layout(self.path)'),
('''        self.bar.configure(bg=DARK, padx=8, pady=5)''','''        self.settings = SettingsWindow(self)
        self.bar.configure(bg=DARK, padx=8, pady=5)'''),
('''            "play": self._button(top, "Play (F9)", lambda: self.set_mode("play"))}''','''            "play": self._button(top, "Play (F9)", lambda: self.set_mode("play")),
            "settings": self._button(top, "Settings (F7)", lambda: self.set_mode("settings"))}'''),
('''        self._button(self.tools, "Mouse speed -", lambda: self.change_speed(-0.1))
        self._button(self.tools, "Mouse speed +", lambda: self.change_speed(0.1))
''',''),
('''                 "play": (self.hud, self.catcher)}[self.mode] if self.visible else ()
        for window in (self.catcher, self.hud, self.bar):''','''                 "play": (self.hud, self.catcher),
                 "settings": (self.hud, self.bar, self.settings.window)}[self.mode] if self.visible else ()
        for window in (self.catcher, self.hud, self.bar, self.settings.window):'''),
('''        if mode != "mouse":
            w, h''','''        if mode in ("edit", "play"):
            w, h'''),
('''        self.hud.attributes("-alpha", 0.45 if mode == "play" else 0.85)
''','''        self.hud.attributes("-alpha", 0.85 if mode == "edit" else self.layout["label_opacity"])
'''),
('''        else:
            self.catcher.focus_force()
        if mode == "edit":''','''        elif mode == "settings":
            self.settings.open()
            self.say("Every change saves by itself. Close Settings or press Esc when you are done.")
        else:
            self.catcher.focus_force()
        if mode == "edit":'''),
('''                self.assign(VK_NAMES[event.keycode])
        return "break"''','''                self.assign(VK_NAMES[event.keycode])
        elif self.mode == "settings":
            if event.keycode == VK_ESC:
                if not self.settings.cancel_capture():
                    self.set_mode("mouse")
            elif event.keycode in VK_NAMES:
                self.settings.captured(VK_NAMES[event.keycode])
        return "break"'''),
('''        if event.num != 1:
            return
        self.catcher''','''        if self.mode != "edit" or event.num != 1:
            return
        self.catcher'''),
('return item.get("radius", 0.019)','return item.get("radius", self.layout["label_size"])'),
('''            self.say(f"{item['name']}: press a key''','''            self.say(f"{item['name']}: press a key'''),
])
s=open("keymapper/keymapper.py",encoding="utf-8").read()
a=s.index("    def assign(self, key):"); b=s.index("    def delete_selected(self):")
s=s[:a]+'''    def bind(self, item, key, direction=None):
        """Give key to a button, or to one movement direction. Returns what lost it, since a key does one thing."""
        stick, lost = self.layout["stick"], None
        for button in self.layout["buttons"]:
            if button["key"] == key and button is not item:
                button["key"], lost = "", button["name"]
        for n, used in enumerate(stick["keys"]):
            if used == key and not (item is stick and n == direction):
                stick["keys"][n], lost = "", f"Move {DIRECTIONS[n]}"
        if item is stick:
            stick["keys"][direction] = key
        else:
            item["key"] = key
        self.save()
        self.draw()
        return lost

    def assign(self, key):
        item = self.selected
        if not item or item is self.layout["look"]:
            return self.say("Click a button on the picture first.")
        if item is self.layout["stick"]:
            lost = self.bind(item, key, self.stick_step)
            self.stick_step = (self.stick_step + 1) % 4
            text = f"Saved. Next: {DIRECTIONS[self.stick_step]}." if self.stick_step else "Movement keys saved."
        else:
            lost = self.bind(item, key)
            text = f"{item['name']} = {key}. Saved."
        self.say(text + (f" {lost} has no key now." if lost else ""))

    def remove(self, item):
        self.layout["buttons"] = [b for b in self.layout["buttons"] if b is not item]
        self.save()
        self.draw()

'''+s[b:]
a=s.index("        if self.selected in self.layout"); b=s.index("    def save(self):")
s=s[:a]+'''        if any(self.selected is b for b in self.layout["buttons"]):
            self.remove(self.selected)
            self.select(None)
            self.say("Button removed.")
        else:
            self.say("Click a button first. Movement and mouse look can't be removed.")

'''+s[b:]
s=s.replace('if item is self.layout["look"] and self.mode == "play":','if item is self.layout["look"] and self.mode != "edit":')
open("keymapper/keymapper.py","w",encoding="utf-8",newline="\n").write(s)
