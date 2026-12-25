"""Minimal headless-Chrome driver over the DevTools protocol, stdlib only (review tooling).

Used by tools/social_check.py and tools/review/sizes.py. Starts its own Chrome on a debug port the OS picks
(launch_chrome) with a throwaway profile and kills only that process on close(). A script that is killed (a timeout, a
stopped task) never reaches close(): its Chrome then ends with it (tie_to_us), but its profile folder stays in Temp, some
45 MB each. 645 of them filled a disk on 2026-12-24, and Chrome answered with ERR_INSUFFICIENT_RESOURCES. Look now and then:

    python tools/cdp.py leftovers                list the profile folders no Chrome is using, and their size
    python tools/cdp.py leftovers --delete       delete those that are more than an hour old
"""
import base64, ctypes, glob, json, os, random, shutil, socket, struct, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
MOCK = os.environ.get("SLOT_MOCK", "http://localhost:8755")   # the game's mock RGS (it also serves the front end)


def tie_to_us(proc):
    """Windows: when this script ends, however it ends, so does the Chrome it started (a job object that closes with us)."""
    if os.name != "nt":
        return
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = ctypes.c_void_p
    job = tie_to_us.job = getattr(tie_to_us, "job", None) or k.CreateJobObjectW(None, None)
    info = (ctypes.c_byte * 144)()                                   # JOBOBJECT_EXTENDED_LIMIT_INFORMATION (64 bit)
    struct.pack_into("<I", info, 16, 0x2000)                         # LimitFlags = KILL_ON_JOB_CLOSE
    k.SetInformationJobObject(ctypes.c_void_p(job), 9, info, 144)
    k.AssignProcessToJobObject(ctypes.c_void_p(job), ctypes.c_void_p(int(proc._handle)))


def leftovers(delete=False, root=None, hours=1):
    """Throwaway profiles in Temp that no Chrome has open (a running one holds a `lockfile` in its profile)."""
    free = total = n = 0
    for d in sorted(p for k in ("review_chrome_*", "memprobe_*") for p in glob.glob(os.path.join(root or tempfile.gettempdir(), k))):
        if not os.path.isdir(d):
            continue
        size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs if os.path.exists(os.path.join(r, f)))
        age, used = (time.time() - os.path.getmtime(d)) / 3600, os.path.exists(os.path.join(d, "lockfile"))
        n += 1; total += size
        gone = delete and not used and age > hours
        if gone:
            shutil.rmtree(d, ignore_errors=True); gone = not os.path.exists(d); free += size if gone else 0
        print(f"{size / 1e6:8.1f} MB  {age:6.1f} h  {'in use' if used else 'deleted' if gone else 'left over'}  {os.path.basename(d)}")
    print(f"{n} folders, {total / 1e6:.0f} MB" + (f", {free / 1e6:.0f} MB freed" if delete else ""))


def launch_chrome(prof, flags, timeout=30):
    """Start headless Chrome with profile `prof` on a debug port the OS picks; return (process, port).

    --remote-debugging-port=0 lets the OS choose a free port and Chrome writes it to <prof>/DevToolsActivePort.
    The old way (a random port in 9400-9800) let two tools started at once land on the same Chrome: the second one
    then drove the first one's browser and both runs were garbage (seen 2026-12-01)."""
    proc = subprocess.Popen([CHROME, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={prof}", *flags],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tie_to_us(proc)
    f, t0 = Path(prof) / "DevToolsActivePort", time.time()
    while time.time() - t0 < timeout:
        try:
            port = int(f.read_text().split()[0])
            urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2).read()
            return proc, port
        except Exception:
            if proc.poll() is not None:
                raise RuntimeError("Chrome exited before it opened its debug port")
            time.sleep(.1)
    proc.kill()
    raise RuntimeError("Chrome did not report its debug port")


def slot(kind="chrome", n=2, wait=240):
    """Take one of n machine-wide slots, freed when this process ends: several agents or sessions on one PC then never run more than n
    browsers (or, with kind="blender", n=1, more than one Blender) at a time. A slot is a file with the owner's process id under ~/.slotlocks
    (SLOT_LOCKS for another folder); one left by a process that died is taken over. Not used by Browser() itself: call it first."""
    import atexit, ctypes
    root = Path(os.environ.get("SLOT_LOCKS") or Path.home() / ".slotlocks"); root.mkdir(parents=True, exist_ok=True); t0 = time.time()
    def alive(pid):
        if os.name != "nt":
            try: os.kill(pid, 0); return True
            except OSError: return False
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
        if not h: return False
        code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)); ctypes.windll.kernel32.CloseHandle(h)
        return code.value == 259
    while time.time() - t0 < wait:
        for i in range(n):
            f = root / f"{kind}{i}"
            try:
                if f.exists() and not alive(int(f.read_text() or 0)): f.unlink()
                with open(f, "x") as fh: fh.write(str(os.getpid()))
                atexit.register(lambda: f.unlink(missing_ok=True)); return f
            except (FileExistsError, PermissionError, ValueError): pass
        time.sleep(1)
    raise RuntimeError(f"no {kind} slot came free in {wait} s")


class WS:
    def __init__(self, url):
        host, rest = url[5:].split("/", 1)
        h, p = host.split(":")
        self.s = socket.create_connection((h, int(p)))
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET /{rest} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
        self.id = 0
        self.events = []

    def _recv(self, n):
        while len(self.buf) < n:
            c = self.s.recv(1 << 20)
            if not c:
                raise EOFError
            self.buf += c
        d, self.buf = self.buf[:n], self.buf[n:]
        return d

    def send(self, obj):
        data = json.dumps(obj).encode()
        hdr = bytearray([0x81])
        n = len(data)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack(">H", n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack(">Q", n)
        mask = os.urandom(4)
        self.s.sendall(bytes(hdr) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def recv(self):
        msg = b""
        while True:
            b0, b1 = self._recv(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._recv(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._recv(8))[0]
            msg += self._recv(n)
            if b0 & 0x80:
                return json.loads(msg)

    def call(self, method, **params):
        self.id += 1
        self.send({"id": self.id, "method": method, "params": params})
        while True:
            m = self.recv()
            if m.get("id") == self.id:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m.get("result", {})
            if "method" in m:
                self.events.append(m)


class Browser:
    def __init__(self, w=1200, h=675):
        self.prof = tempfile.mkdtemp(prefix="review_chrome_")
        self.proc, self.port = launch_chrome(self.prof, [
            f"--window-size={w},{h}", "--no-first-run", "--hide-scrollbars", "--mute-audio",
            "--autoplay-policy=no-user-gesture-required", "about:blank"])
        tabs = None
        for _ in range(150):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json"))
                break
            except Exception:
                time.sleep(.2)
        page = next(t for t in tabs if t["type"] == "page")
        self.ws = WS(page["webSocketDebuggerUrl"])
        self.ws.call("Page.enable"); self.ws.call("Runtime.enable"); self.ws.call("Log.enable")
        self.size(w, h)

    def size(self, w, h):
        self.w, self.h = w, h
        self.ws.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=w < h)

    def open(self, url, settle=1.0):
        self.ws.events.clear()
        self.ws.call("Page.navigate", url=url)
        time.sleep(settle)

    def preload(self, source):
        """Run `source` in every page before its own scripts (returns an id for unpreload)."""
        return self.ws.call("Page.addScriptToEvaluateOnNewDocument", source=source)["identifier"]

    def unpreload(self, ident):
        self.ws.call("Page.removeScriptToEvaluateOnNewDocument", identifier=ident)

    def js(self, expr, await_=True):
        r = self.ws.call("Runtime.evaluate", expression=expr, awaitPromise=await_, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:900])
        return r["result"].get("value")

    def wait(self, expr, timeout=90, step=.25):
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                if self.js(expr):
                    return True
            except RuntimeError:
                pass
            time.sleep(step)
        return False

    def shot(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        d = self.ws.call("Page.captureScreenshot", format="png")
        path.write_bytes(base64.b64decode(d["data"]))
        return path

    def console(self):
        """Console errors / warnings / failed requests seen since the last open()."""
        out = []
        for m in self.ws.events:
            if m["method"] == "Runtime.consoleAPICalled" and m["params"]["type"] in ("error", "warning"):
                out.append(m["params"]["type"] + ": " + " ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"])[:300])
            elif m["method"] == "Runtime.exceptionThrown":
                out.append("exception: " + json.dumps(m["params"]["exceptionDetails"])[:400])
            elif m["method"] == "Log.entryAdded" and m["params"]["entry"]["level"] in ("error", "warning"):
                out.append("log: " + m["params"]["entry"]["text"][:300])
        return out

    def close(self):
        try:
            self.ws.call("Browser.close")
        except Exception:
            pass
        try:
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()
        shutil.rmtree(self.prof, ignore_errors=True)


def sid(tag="rv"):
    """A session of our own on the mock (wallets are per session id there)."""
    return f"{tag}{random.randint(100000, 999999)}"


def game_url(session=None, social=False, currency=None, extra=""):
    s = session or sid()
    if currency and currency != "USD":
        s += "@" + currency          # the mock pins the wallet's currency from the session suffix
    u = f"{MOCK}/?sessionID={s}&rgs_url={MOCK}"
    if social:
        u += "&social=true"
    if currency:
        u += "&currency=" + currency
    return u + extra


def replay_url(mode="base", event=844, amount=1000000, currency="USD", social=False, rgs=MOCK, extra=""):
    u = f"{MOCK}/?replay=true&game=test&version=1&mode={mode}&event={event}&rgs_url={rgs}"
    if amount is not None:
        u += f"&amount={amount}"
    if currency:
        u += "&currency=" + currency
    if social:
        u += "&social=true"
    return u + extra


INTRO_GONE = "!document.getElementById('intro') || document.getElementById('intro').classList.contains('gone')"
FEATURES_UP = "(() => { const f = document.querySelector('.fhit'); return !!(f && f.getBoundingClientRect().width > 0); })()"


def enter_game(b, timeout=120):
    """Wait out the loader, then close the feature intro ("Click to play")."""
    if not b.wait(f"({INTRO_GONE}) && {FEATURES_UP}", timeout):
        raise RuntimeError("feature intro never came up")
    time.sleep(.8)
    b.js("document.querySelector('.fhit').click()")
    b.wait("!document.body.classList.contains('features-up') && typeof RGS !== 'undefined' && RGS.state.authenticated", 30)
    time.sleep(1.5)


# What the live RGS answers for a social-casino GC wallet, as the reviewer saw it (2026-11-15): every
# gameModes[].maxBet is 0, the wallet holds 1,000 GC and the bet ladder runs far above it. The mock
# does not know this shape, so the page's own fetch is wrapped and the authenticate answer rewritten.
XGC_AUTH = """
(() => {
  const real = window.fetch, U = 1000000;
  window.fetch = async (url, opt) => {
    const res = await real(url, opt);
    if (!String(url).includes('/wallet/authenticate')) return res;
    const d = await res.clone().json();
    d.balance = { amount: 1000 * U, currency: 'XGC' };
    const c = d.config;
    c.betLevels = [100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000].map(v => v * U);
    c.minBet = c.betLevels[0]; c.maxBet = c.betLevels[c.betLevels.length - 1]; c.stepBet = c.minBet;
    c.defaultBetLevel = 10000 * U;
    for (const m of c.gameModes) m.maxBet = 0;
    __JURIS__
    return new Response(JSON.stringify(d), { status: 200, headers: { 'Content-Type': 'application/json' } });
  };
})();
"""


def xgc_auth(jurisdiction_social=False):
    return XGC_AUTH.replace("__JURIS__", "c.jurisdiction.socialCasino = true;" if jurisdiction_social else "")


if __name__ == "__main__":
    if sys.argv[1:2] != ["leftovers"]:
        sys.exit(__doc__)
    leftovers("--delete" in sys.argv)
