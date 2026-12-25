"""What a round costs the page itself, whatever else the PC is doing: CPU time of the page's main thread (not clock time) and the number
of layout and style passes. For telling two builds apart when gaps and long tasks drown in other programs' load.

  python tools/frametrace/cputime.py OUT.json before=8888 after=8887 [--runs 3] --jobs base:BOOK,base:BOOK [--size 1200x675] [--phone] [--rapid] [--secs N]

A new Chrome each run, builds take turns. A round is counted from the press until the bar rests again (+ 1 s), or for its first N seconds (one round a run then). Prints medians [low-high].
"""
import json, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[1:]
def opt(k, d=None, flag=False):
    if k not in A: return False if flag else d
    i = A.index(k); A.pop(i)
    return True if flag else A.pop(i)
RUNS = int(opt("--runs", "3")); PHONE = opt("--phone", flag=True); SIZE = opt("--size", "390x844" if PHONE else "1200x675"); RAPID = opt("--rapid", flag=True); SECS = float(opt("--secs", "0"))
JOBS = opt("--jobs", "base:1").split(",")
from quiet import cdp
OUT, BUILDS = A[0], [a.split("=") for a in A[1:]]; W, H = (int(v) for v in SIZE.split("x"))
PRE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trace.py"), encoding="utf-8").read().split('PRE = """', 1)[1].split('"""', 1)[0]
KEYS = ("TaskDuration", "ScriptDuration", "RecalcStyleDuration", "LayoutDuration", "RecalcStyleCount", "LayoutCount")
def once(port):
    u = f"http://127.0.0.1:{port}"; cdp.MOCK = u; b = cdp.Browser(W, H); ws = b.ws; out = {}
    try:
        if PHONE: ws.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=3, mobile=True); ws.call("Emulation.setTouchEmulationEnabled", enabled=True)
        ws.call("Performance.enable", timeDomain="threadTicks"); get = lambda: {m["name"]: m["value"] for m in ws.call("Performance.getMetrics")["metrics"]}
        b.preload(PRE); b.open(f"{u}/?sessionID={cdp.sid()}&rgs_url={u}", .3); b.wait("!!document.querySelector('.features.up')", 120, .1); time.sleep(1); cdp.enter_game(b); time.sleep(5)
        if RAPID: b.js("setRapid(true);1")
        for j in JOBS:
            m = get(); b.js(f"window.__done=0;__go('{j}',0).then(()=>{{window.__done=1}});1"); time.sleep(SECS) if SECS else (b.wait("window.__done", 400, .25), time.sleep(1)); n = get()
            out[j] = {k: (n[k] - m[k]) * (1000 if "Duration" in k else 1) for k in KEYS}; time.sleep(1)
        return out
    finally: b.close()
if __name__ == "__main__":
    res = {n: [] for n, _ in BUILDS}
    for i in range(RUNS):
        for n, p in (BUILDS if i % 2 == 0 else BUILDS[::-1]): res[n].append(once(p)); print(n, i, {j: round(v["TaskDuration"]) for j, v in res[n][-1].items()}, file=sys.stderr, flush=True)
        json.dump(res, open(OUT, "w"))
    print(f"{SIZE}, medians of {RUNS} [low-high]; ms of CPU time\n{'job':16s}{'build':9s}" + "".join(f"{t:>21s}" for t in ("all", "script", "style", "layout", "style passes", "layouts")))
    for j in JOBS:
        for n, _ in BUILDS:
            c = [[r[j][k] for r in res[n]] for k in KEYS]; print(f"{j:16s}{n:9s}" + "".join(f"{statistics.median(v):9.0f} {f'[{min(v):.0f}-{max(v):.0f}]':>11s}" for v in c))
