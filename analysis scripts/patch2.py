def sub(path, pairs):
    s=open(path,encoding="utf-8").read()
    for a,b in pairs:
        assert s.count(a)==1,(s.count(a),a)
        s=s.replace(a,b)
    open(path,"w",encoding="utf-8",newline="\n").write(s)
sub("keymapper/touch.py",[
('''        found = re.search(r"\\bcur=(\\d+)x(\\d+)", self._run("-s", self.serial, "shell", "dumpsys", "window", "displays"))
''','''        # Display 0 is the real screen. scrcpy adds its own display with the video's size, and that one can be listed first.
        displays = self._run("-s", self.serial, "shell", "dumpsys", "window", "displays")
        found = re.search(r"mDisplayId=0\\b.*?\\bcur=(\\d+)x(\\d+)", displays, re.DOTALL)
''')])
sub("keymapper/keymapper.py",[
('''        self.drag = None
        self.visible = True
''','''        self.drag = None
        self.asked = None          # a key waiting for a second press, because another button uses it
        self.visible = True
'''),
('''        self.mapper.release_all()
        if mode in''','''        self.mapper.release_all()
        self.drop_unfinished()
        if mode in'''),
('''        item = self.item_at(x, y)
        if item is None:
''','''        item = self.item_at(x, y)
        if item is not self.selected:
            self.drop_unfinished()
        if item is None and event.y_root < self.bar.winfo_rooty() + self.bar.winfo_height() + 10:
            self.select(None)
            return self.say("That is too close to this bar to add a button. Click lower on the picture.")
        if item is None:
'''),
('''    def bind(self, item, key, direction=None):''','''    def drop_unfinished(self):
        """Forget buttons that were added by a click but never given a key or a name."""
        kept = [b for b in self.layout["buttons"] if b["key"] or b["name"] != "New"]
        if len(kept) != len(self.layout["buttons"]):
            self.layout["buttons"] = kept
            self.save()

    def needs_second_press(self, item, key, direction=None):
        """The name of the button already using key, the first time it is asked for; None when it is fine to go on."""
        stick, owner = self.layout["stick"], None
        for button in self.layout["buttons"]:
            if button["key"] == key and button is not item:
                owner = button["name"]
        for n, used in enumerate(stick["keys"]):
            if used == key and not (item is stick and n == direction):
                owner = f"Move {DIRECTIONS[n]}"
        request = id(item), key, direction
        if owner is None or self.asked == request:
            self.asked = None
            return None
        self.asked = request
        return owner

    def bind(self, item, key, direction=None):'''),
('''            return self.say("Click a button on the picture first.")
''','''            return self.say("Click a button on the picture first.")
        owner = self.needs_second_press(item, key, self.stick_step if item is self.layout["stick"] else None)
        if owner:
            return self.say(f"{key} is already used by {owner}. Press it again to move it here, or choose another key.")
'''),
('''        self.selected, self.stick_step = item, 0
''','''        self.selected, self.stick_step, self.asked = item, 0, None
'''),
])
sub("keymapper/settings.py",[
('''        item, direction = self.capture[:2]
''','''        item, direction = self.capture[:2]
        owner = self.app.needs_second_press(item, key, direction)
        if owner:
            return self.note.configure(text=f"{key} is already used by {owner}. Press it again to move it here, or Esc to cancel.")
'''),
('''        self.cancel_capture()
        self.capture = item''','''        self.cancel_capture()
        self.app.asked = None
        self.capture = item'''),
])
