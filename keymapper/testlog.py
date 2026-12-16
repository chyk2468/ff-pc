"""Test log: while you play, everything you press always goes into log.txt. With Debug on, the phone picture also goes into video.mp4.

Each play session gets its own folder. movement.csv has every touch and every mouse step. video.srt shows the pressed keys as subtitles on the video.
Nothing leaves this PC.
"""
import ctypes
import shutil
import subprocess
import threading
import time
from ctypes import wintypes
from pathlib import Path

NO_WINDOW = subprocess.CREATE_NO_WINDOW
KEEP_BYTES = 2_000_000_000  # the oldest sessions are deleted above this


def end_with_this_program():
    """A Windows job: whatever is added to it is ended by Windows when this program ends, even in a crash.

    Without it the screen recorder would go on recording the PC screen."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD]
    kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    job = kernel32.CreateJobObjectW(None, None)
    limits = ctypes.create_string_buffer(144)  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION on 64-bit Windows
    ctypes.c_uint32.from_buffer(limits, 16).value = 0x2000  # LimitFlags: end everything when the job is closed
    if not job or not kernel32.SetInformationJobObject(job, 9, limits, len(limits)):
        raise ctypes.WinError(ctypes.get_last_error())

    def add(process):
        if not kernel32.AssignProcessToJobObject(job, int(process._handle)):
            process.kill()
            raise ctypes.WinError(ctypes.get_last_error())
    return add


class TestLog:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.file = self.video = None
        self.lock = threading.Lock()
        self.end_with_us = end_with_this_program()
        self.finishing = None

    def start(self, rect, screen, video=True):
        """rect is the phone picture on the PC screen: x, y, w, h. The text log is always written, the video only if asked."""
        self.stop()
        self._make_room()
        self.session = self.folder / time.strftime("%Y-%m-%d %H-%M-%S")
        self.session.mkdir(parents=True, exist_ok=True)
        self.file = (self.session / "log.txt").open("w", encoding="utf-8")
        self.steps = (self.session / "movement.csv").open("w", encoding="utf-8")
        self.steps.write("seconds,what,finger or right,x or down,y\n")
        self.start_time = self.flushed = time.perf_counter()
        self.keys = []  # (time, keys held down)
        self.write("session", time.strftime("Play started %d %B %Y %H:%M:%S"))
        x, y, w, h = rect
        self.video = None
        if not video:
            self.write("session", "No video: Debug is off")
        elif not shutil.which("ffmpeg"):
            self.write("session", "No video: ffmpeg was not found")
        elif x < 0 or y < 0 or x + w > screen[0] or y + h > screen[1]:
            self.write("session", "No video: the phone window is not fully on the main screen")
        else:
            source = (f"ddagrab=framerate=30:draw_mouse=0:video_size={w // 2 * 2}x{h // 2 * 2}:offset_x={x}:offset_y={y},"
                      f"hwdownload,format=bgra,scale=1280:-2,format=nv12")
            with (self.session / "video problems.txt").open("wb") as problems:
                self.video = subprocess.Popen(
                    ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "lavfi", "-i", source, "-c:v", "h264_qsv",
                     "-b:v", "4M", "-g", "30", "-movflags", "+frag_keyframe+empty_moov", str(self.session / "video.mp4")],
                    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=problems,
                    creationflags=NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            self.end_with_us(self.video)

    def write(self, kind, text):
        with self.lock:
            if not self.file:
                return
            now = time.perf_counter()
            self.file.write(f"{now - self.start_time:9.3f}  {kind:<9}{text}\n")
            if now - self.flushed > 1:
                self.file.flush()
                self.flushed = now

    def step(self, what, *values):
        """One touch or one mouse step, with its exact time."""
        with self.lock:
            if self.file:
                self.steps.write(f"{time.perf_counter() - self.start_time:.4f},{what}," + ",".join(f"{v:.4f}".rstrip("0").rstrip(".") for v in values) + "\n")

    def held(self, keys):
        """Remember which keys are down, for the subtitles."""
        if self.file:
            self.keys.append((time.perf_counter() - self.start_time, " + ".join(keys)))

    def stop(self):
        if not self.file:
            return
        self.write("session", "Play stopped")
        with self.lock:
            self.file.close()
            self.steps.close()
            self.file = None
        if self.video:
            self.finishing = threading.Thread(target=self._finish, args=(self.video, self.session, self.start_time, self.keys))
            self.finishing.start()
            self.video = None

    def _finish(self, video, session, start_time, keys):
        """Close the video, then work out when it began, so its clock can be matched to the log's clock."""
        ended = time.perf_counter() - start_time
        try:
            video.communicate(b"q", timeout=10)
        except (subprocess.TimeoutExpired, OSError):
            video.kill()
        try:
            found = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                                    "stream=nb_read_packets", "-of", "csv=p=0", str(session / "video.mp4")], capture_output=True, text=True, creationflags=NO_WINDOW)
            began = max(0.0, ended - int(found.stdout) / 30)
        except (OSError, ValueError):
            with (session / "log.txt").open("a", encoding="utf-8") as log:
                log.write('The video could not be recorded; see "video problems.txt".\n')
            return
        problems = session / "video problems.txt"
        if not problems.stat().st_size:
            problems.unlink()
        with (session / "log.txt").open("a", encoding="utf-8") as log:
            log.write(f"The video began at {began:.2f} in this log, so video time = log time - {began:.2f}\n")
        rows = []
        for n, (at, text) in enumerate(keys):
            until = keys[n + 1][0] if n + 1 < len(keys) else ended
            if text and until > began and until - at > 0.01:
                rows.append(f"{len(rows) + 1}\n{self._clock(at - began)} --> {self._clock(until - began)}\n{text}\n")
        (session / "video.srt").write_text("\n".join(rows), encoding="utf-8")

    @staticmethod
    def _clock(seconds):
        ms = max(0, round(seconds * 1000))
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

    def _make_room(self):
        sessions = sorted(self.folder.glob("????-??-?? ??-??-??"))
        sizes = [sum(f.stat().st_size for f in s.iterdir()) for s in sessions]
        while sessions and sum(sizes) > KEEP_BYTES:
            shutil.rmtree(sessions.pop(0), ignore_errors=True)
            sizes.pop(0)
