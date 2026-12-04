"""Which files does a round ask the server for, and how often? (iPhone 12 profile; Q_DESKTOP=1 for desktop)

    python tools/memprobe/reqs.py <base> [mode=premium] [book=52] [extra query]

Loads the game, waits 30 s at rest, then plays two rounds of `mode` on a fixed book and prints, per round, the request
count by folder and the most-asked files. Found a request storm on High Peaks (2026-12): a phone tier that stopped
holding its preloaded pictures made every counting digit a fresh <img>, ~820 requests for assets/num/*.webp in ONE
bonus (v14 made 21). The mock RGS answers no-store, so it shows the worst case; whatever Engine's CDN sends, keep the
pictures a counter draws from held. Needs the shared skeleton (playRound, state, .fhit; see memlib.enter_game) and
memlib's FORCE hook (window.__force.push([mode, book])) in the mock."""
import collections, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memlib import Browser, IPHONE_UA, FORCE, INTRO_GONE, FEATURES_UP

base = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else "premium"; book = int(sys.argv[3]) if len(sys.argv) > 3 else 52
extra = sys.argv[4] if len(sys.argv) > 4 else ""
desk = bool(os.environ.get("Q_DESKTOP"))
b = Browser(1600, 900, 1, ua=None, mobile=False) if desk else Browser(390, 664, 3, ua=IPHONE_UA, mobile=True)
if not desk:
    b.ws.call("Emulation.setDeviceMetricsOverride", width=390, height=664, deviceScaleFactor=3, mobile=True, screenWidth=390, screenHeight=844)
b.ws.call("Page.addScriptToEvaluateOnNewDocument", source="window.__errs = []; addEventListener('error', e => window.__errs.push(String(e.message)));" + FORCE)
b.ws.call("Network.enable")
NEXT = ("(() => { const e = document.querySelector('.bonusintro.up, .totalwin .twcont'); if (e && getComputedStyle(e).opacity > .5) "
        "{ (document.querySelector('.bonusintro') || document.querySelector('.totalwin')).click(); return true; } return false; })()")


def urls():
    return [m["params"]["request"]["url"].split("/", 3)[-1].split("?")[0] for m in b.ws.events if m.get("method") == "Network.requestWillBeSent"]


try:
    b.open(f"{base}/index.html?sessionID=rq{int(time.time())}&rgs_url={base}&lang=en&device={'desktop' if desk else 'mobile'}{extra}", .3)
    b.wait(f"({INTRO_GONE}) && {FEATURES_UP}", 150)
    time.sleep(1.5)
    b.js("document.querySelector('.fhit').click()")
    time.sleep(30)
    n0 = len(urls())
    print("MOBILE", b.js("!!window.MOBILE"), "| requests through load and 30 s at rest:", n0, "| pictures held:", b.js("heldPics.length"))
    for rnd in (1, 2):
        b.js(f"window.__force.push(['{mode}', {book}]); 1")
        b.js("void playRound(%s); 1" % json.dumps(mode))
        b.wait("state.playing", 6)
        t1 = time.time()
        while b.js("!!state.playing") and time.time() - t1 < 300:
            b.js(NEXT); time.sleep(.4)
        time.sleep(1)
        u = urls()[n0:]; n0 += len(u)
        c = collections.Counter(u)
        groups = collections.Counter()
        for k, v in c.items():
            groups[k.rsplit("/", 1)[0] if "/" in k else k] += v
        print(f"\nround {rnd} ({mode} book {book}): {len(u)} requests, {len(c)} different files")
        print("  by folder:", dict(groups.most_common(12)))
        print("  most asked:", c.most_common(14))
    print("errors:", b.js("window.__errs"))
finally:
    b.close()
