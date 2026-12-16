"""The Settings window: camera speed, joystick, labels and every key in one place."""
import tkinter as tk

BG, CARD, FIELD, TEXT, MUTED, ACCENT = "#15181d", "#1e232a", "#2b313a", "#ffffff", "#aab2bd", "#ffb800"
MOUSE_KEYS = {1: "Left click", 2: "Middle click", 3: "Right click"}



def speed(number, low, high):
    return f"{number:.2f}"


def percent(number, low, high):
    return f"{(number - low) / (high - low):.0%}"


def milliseconds(number, low, high):
    return f"{number * 1000:.0f} ms"


# layout name, label, lowest, highest, step, how the value is shown
CAMERA = [("speed_x", "Camera left / right (X)", 0.02, 2.0, 0.01, speed), ("speed_y", "Camera up / down (Y)", 0.02, 2.0, 0.01, speed)]
STICK = [("radius", "Joystick size", 0.02, 0.12, 0.002, percent)]
DISPLAY = [("glide", "Joystick glide time", 0.0, 0.2, 0.01, milliseconds),
           ("label_opacity", "Key label strength", 0.0, 1.0, 0.05, percent),
           ("label_size", "Key label size", 0.008, 0.035, 0.001, percent)]


class SettingsWindow:
    def __init__(self, app):
        self.app = app
        self.capture = None  # (item, direction, key box) waiting for a key
        self.window = tk.Toplevel(app.root, bg=BG, padx=16, pady=12)
        self.window.title(f"{app.game} - Settings")
        self.window.attributes("-topmost", True)
        self.window.resizable(False, False)
        self.window.protocol("WM_DELETE_WINDOW", lambda: app.set_mode("mouse"))
        self.window.withdraw()
        self.body = None

    def open(self):
        self.build()
        self.window.update_idletasks()
        x, y, w, h = self.app.client
        width, height = self.window.winfo_reqwidth(), self.window.winfo_reqheight()
        # keep the whole window on the screen even when the phone window is small or at an edge
        left = min(max(0, x + (w - width) // 2), max(0, self.window.winfo_screenwidth() - width))
        top = min(max(0, y + (h - height) // 2), max(0, self.window.winfo_screenheight() - height - 80))
        self.window.geometry(f"+{left}+{top}")
        self.window.focus_force()

    def build(self):
        self.capture = None
        if self.body:
            self.body.destroy()
        self.body = tk.Frame(self.window, bg=BG)
        self.body.pack()
        layout = self.app.layout
        top = tk.Frame(self.body, bg=BG)
        top.pack(fill="x")
        if self.app.camera:
            camera = self._card(top, "Mouse speed", "Lower is slower. The same speed is used everywhere, also while firing.")
            for row in CAMERA:
                self._slider(camera, layout, *row)
            self._switch(camera, layout, "raw_mouse", "Steady mouse (ignore Windows acceleration)")
        display = self._card(top, "Movement and labels", "Glide: 0 is instant, higher turns more smoothly.")
        for row in STICK:
            self._slider(display, layout["stick"], *row)
        for row in DISPLAY:
            self._slider(display, layout, *row)
        self._switch(display, layout, "labels", "Show key labels while playing (F6)")
        self._switch(display, layout, "test_log", "Debug: also record a video while playing (the text log is always saved)")

        keys = self._card(self.body, "Keys", "Click a key box, then press the new key or mouse button. Click a name to rename it.")
        grid = tk.Frame(keys, bg=CARD)
        grid.pack(anchor="w")
        rows = [(layout["stick"], n, f"{layout['stick'].get('name', 'Move')} {name}") for n, name in enumerate(("up", "left", "down", "right"))]
        rows += [(button, None, button["name"]) for button in layout["buttons"]]
        per_column = max(8, -(-len(rows) // 3))
        for n, (item, direction, name) in enumerate(rows):
            self._key_row(grid, n % per_column, n // per_column, item, direction, name)
        self.note = tk.Label(self.body, bg=BG, fg=ACCENT, font=("Segoe UI", 10),
                             text="To add, move or duplicate a button, use Edit keys (F8) on the phone picture.")
        self.note.pack(pady=(8, 0))

    def _card(self, parent, title, hint):
        card = tk.Frame(parent, bg=CARD, padx=14, pady=10)
        card.pack(side="left" if parent is not self.body else "top", fill="both", expand=True, padx=4, pady=4)
        tk.Label(card, text=title, bg=CARD, fg=TEXT, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(card, text=hint, bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 6))
        return card

    def _switch(self, parent, target, name, label):
        value = tk.BooleanVar(value=target[name])

        def changed():
            target[name] = value.get()
            self.app.save()
            self.app.show_debug()

        switch = tk.Checkbutton(parent, text=label, variable=value, command=changed, bg=CARD, fg=TEXT, selectcolor=FIELD,
                                activebackground=CARD, activeforeground=TEXT, font=("Segoe UI", 10), takefocus=0)
        switch.variable = value  # tkinter forgets the value without a reference
        switch.pack(anchor="w", pady=(4, 0))

    def _slider(self, parent, target, name, label, low, high, step, show):
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, bg=CARD, fg=TEXT, width=23, anchor="w", font=("Segoe UI", 10)).pack(side="left")
        value = tk.DoubleVar(value=target[name])
        shown = tk.Label(row, bg=CARD, fg=ACCENT, width=6, font=("Segoe UI", 11, "bold"))

        def changed(_=None):
            number = round(min(high, max(low, value.get())), 4)
            shown.configure(text=show(number, low, high))
            if number != target[name]:
                target[name] = number
                self.app.save()
                self.app.hud.attributes("-alpha", self.app.layout["label_opacity"])
                self.app.draw()

        def nudge(direction):
            value.set(min(high, max(low, value.get() + direction * step)))
            changed()

        self._button(row, "-", lambda: nudge(-1), repeat=True).pack(side="left")
        tk.Scale(row, variable=value, from_=low, to=high, resolution=step, orient="horizontal", showvalue=False, length=190,
                 command=changed, bg=ACCENT, troughcolor=FIELD, activebackground=ACCENT, highlightthickness=0, bd=0,
                 sliderrelief="flat", takefocus=0).pack(side="left", padx=6)
        self._button(row, "+", lambda: nudge(1), repeat=True).pack(side="left")
        shown.pack(side="left", padx=(8, 0))
        changed()

    def _button(self, parent, text, command, repeat=False, **style):
        options = {"bg": FIELD, "fg": TEXT, "activebackground": ACCENT, "relief": "flat", "bd": 0, "takefocus": 0,
                   "font": ("Segoe UI", 10, "bold"), "padx": 8, **style}
        if repeat:  # hold the button to keep changing
            options.update(repeatdelay=350, repeatinterval=60)
        return tk.Button(parent, text=text, command=command, **options)

    def _key_row(self, grid, row, column, item, direction, name):
        line = tk.Frame(grid, bg=CARD)
        line.grid(row=row, column=column, sticky="w", padx=(0, 22), pady=2)
        if direction is None:
            title = tk.Entry(line, bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat", width=16, font=("Segoe UI", 10),
                             highlightthickness=1, highlightbackground=CARD, highlightcolor=ACCENT)
            title.insert(0, name)
            title.bind("<KeyRelease>", lambda _: self._rename(item, title.get()))
        else:
            title = tk.Label(line, text=name, bg=CARD, fg=TEXT, width=16, anchor="w", font=("Segoe UI", 10))
        title.pack(side="left")
        key = self.app.layout["stick"]["keys"][direction] if direction is not None else item["key"]
        box = tk.Label(line, text=key or "None", bg=FIELD, fg=TEXT if key else ACCENT, width=11, pady=3, cursor="hand2",
                       font=("Segoe UI", 10, "bold"))
        box.pack(side="left", padx=6)
        box.bind("<ButtonPress>", lambda event: self._box_clicked(event, item, direction, box))
        if self.app.camera and direction is None and item["x"] >= 0.5 and not item.get("aim"):
            # the camera stands still while a button on the right half is held, so a short tap is the normal way
            press = self._button(line, "hold" if item.get("hold") else "tap", lambda: self._tap_or_hold(item, press), bg=CARD, width=3,
                                 fg=ACCENT if item.get("hold") else MUTED)
            press.pack(side="left")
        if direction is None:
            self._button(line, "x", lambda: self._remove(item), bg=CARD, fg=MUTED).pack(side="left")

    def _rename(self, item, name):
        if name.strip() and name.strip() != item["name"]:
            item["name"] = name.strip()
            self.app.save()

    def _tap_or_hold(self, item, press):
        item["hold"] = not item.get("hold")
        press.configure(text="hold" if item["hold"] else "tap", fg=ACCENT if item["hold"] else MUTED)
        self.app.save()
        self.note.configure(text=f"{item['name']}: " + ("stays pressed while you hold the key and the mouse aims it. Let go to use it."
                                                         if item["hold"] else "a short tap, so the camera keeps following the mouse."))

    def _remove(self, item):
        self.app.remove(item)
        self.build()
        self.note.configure(text=f"{item['name']} removed.")

    def _box_clicked(self, event, item, direction, box):
        if self.capture and self.capture[2] is box:
            if event.num in MOUSE_KEYS:
                self.captured(MOUSE_KEYS[event.num])
            return
        self.cancel_capture()
        self.capture = item, direction, box, box.cget("text"), box.cget("fg")
        box.configure(text="Press a key", bg=ACCENT, fg="black")
        self.note.configure(text="Press a key now, or click the yellow box with the mouse button you want. Esc cancels.")
        self.window.focus_set()  # so a name field doesn't also receive the key

    def cancel_capture(self):
        if not self.capture:
            return False
        _, _, box, text, colour = self.capture
        box.configure(text=text, bg=FIELD, fg=colour)
        self.capture = None
        self.note.configure(text="Key not changed.")
        return True

    def captured(self, key):
        if not self.capture:
            return
        item, direction = self.capture[:2]
        also = self.app.bind(item, key, direction)
        self.build()
        self.note.configure(text=f"Saved: {key}." + (f" It also presses {also}." if also else ""))
