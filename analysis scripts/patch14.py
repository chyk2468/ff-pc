import sys
p=sys.argv[1]+"/v6/keymapper/testlog.py"; s=open(p,encoding="utf-8").read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('''import shutil
''','''import ctypes
import shutil
''')
r('''from pathlib import Path
''','''from ctypes import wintypes
from pathlib import Path
''')
r('''class TestLog:
''','''def end_with_this_program():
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
''')
r('''        self.lock = threading.Lock()
''','''        self.lock = threading.Lock()
        self.end_with_us = end_with_this_program()
''')
r('''                    creationflags=NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
''','''                    creationflags=NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            self.end_with_us(self.video)
''')
open(p,"w",encoding="utf-8",newline="\n").write(s)
