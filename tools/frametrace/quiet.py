"""Timing on a PC that others use too: one browser slot for the whole run (cdp.slot), how busy the machine is, and runs that only count when it was quiet.
Import it from a timing tool: `from quiet import cdp, quiet, fair`."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cdp
_open, _have = cdp.Browser.__init__, []


def _init(self, *a, **k):   # (a tool that opens ten browsers in turn holds one slot, not ten)
    if not _have: _have.append(cdp.slot("chrome", 2, 1500))
    _open(self, *a, **k)


cdp.Browser.__init__ = _init


def quiet():
    """CPU busy share of the whole machine over half a second (GetSystemTimes): printed beside every run, so a noisy one is known."""
    import ctypes
    def t():
        v = [ctypes.c_ulonglong() for _ in range(3)]; ctypes.windll.kernel32.GetSystemTimes(*[ctypes.byref(x) for x in v]); return [x.value for x in v]
    a = t(); time.sleep(.5); b = t(); i, k, u = (y - x for x, y in zip(a, b))
    return round(100 * (1 - i / max(1, k + u)))


def load():
    """(CPU %, graphics card %) of the whole machine, over about two seconds."""
    import subprocess
    try:
        o = subprocess.run(["powershell", "-NoProfile", "-Command", r"((Get-Counter '\GPU Engine(*engtype_3D)\Utilization Percentage' -ErrorAction SilentlyContinue).CounterSamples | Measure-Object CookedValue -Sum).Sum"], capture_output=True, text=True, timeout=30).stdout
        g = round(float(o.strip().replace(",", ".") or 0))
    except Exception: g = -1
    return quiet(), g


def calm(cpu=45, gpu=55, most=1500):
    """Wait until others leave the machine alone (twice in a row), at most `most` seconds; what it was then. Whether a run counts is decided by this, never by its result."""
    t0, ok = time.time(), 0
    while True:
        c, g = load(); ok = ok + 1 if c <= cpu and g <= gpu else 0
        if ok >= 2 or time.time() - t0 > most: return {"cpu": c, "gpu": g, "waited": round(time.time() - t0), "calm": ok >= 2}
        time.sleep(3)


def fair(run, tries=4):
    """One run that counts: started on a quiet machine, and still quiet after it (our own Chrome is closed by then). Else again, at most `tries` times. The last
    one is kept whatever it was, with "fair" false."""
    for i in range(tries):
        a = calm(); r = run(); c, g = load(); r["machine"] = {"before": a, "after": [c, g]}; r["fair"] = a["calm"] and c <= 60
        if r["fair"]: break
    return r
