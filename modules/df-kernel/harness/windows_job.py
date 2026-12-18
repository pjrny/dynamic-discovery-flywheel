"""Windows host guard for reviewed scripts. It does not remove network or file access."""
import ctypes as c
from ctypes import wintypes as w
import subprocess
import sys

kernel = c.WinDLL("kernel32", use_last_error=True)
size = c.c_size_t


class Basic(c.Structure):
    _fields_ = [
        ("process_time", c.c_longlong), ("job_time", c.c_longlong), ("flags", w.DWORD),
        ("low", size), ("high", size), ("process_count", w.DWORD), ("affinity", size),
        ("priority", w.DWORD), ("schedule", w.DWORD)
    ]


class Extended(c.Structure):
    _fields_ = [
        ("basic", Basic), ("io", c.c_ulonglong * 6),
        ("process_memory", size), ("job_memory", size),
        ("peak_process", size), ("peak_job", size)
    ]


class Memory(c.Structure):
    _fields_ = [
        ("cb", w.DWORD), ("faults", w.DWORD), ("peak", size), ("rss", size),
        ("other", size * 6)
    ]


def api(name, result, *params):
    fn = getattr(kernel, name)
    fn.argtypes, fn.restype = params, result
    return fn


def supervise(mebibytes, args):
    job = api("CreateJobObjectW", w.HANDLE, c.c_void_p, w.LPCWSTR)(None, None)
    if not job:
        return 120
    limits = Extended()
    limits.basic.flags = 0x2000 | 0x200 | 0x8  # Kill on close, job memory, active processes
    limits.basic.process_count = 8
    limits.job_memory = mebibytes * 1024 * 1024
    configure = api("SetInformationJobObject", w.BOOL, w.HANDLE, c.c_int, c.c_void_p, w.DWORD)
    attach = api("AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)
    current = api("GetCurrentProcess", w.HANDLE)
    memory = api("K32GetProcessMemoryInfo", w.BOOL, w.HANDLE, c.c_void_p, w.DWORD)
    # Join before creating any children. The supervisor is the only holder of
    # the non-inheritable handle. Terminating it closes the entire job.
    if not configure(job, 9, c.byref(limits), c.sizeof(limits)) or not attach(job, current()):
        return 120
    proc = subprocess.Popen(args, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr, close_fds=True)
    stats = Memory()
    stats.cb = c.sizeof(stats)
    while True:
        try:
            return proc.wait(timeout=0.025)
        except subprocess.TimeoutExpired:
            if not memory(int(proc._handle), c.byref(stats), stats.cb):
                return proc.poll() if proc.poll() is not None else 120
            if stats.rss > limits.job_memory:
                return 121


if __name__ == "__main__":
    sys.exit(supervise(int(sys.argv[1]), sys.argv[2:]))
