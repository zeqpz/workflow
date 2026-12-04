"""Does the renderer grow with play, and WHERE? N rounds on one fixed book, Chrome's memory-infra dump every K rounds.

    python tools/memprobe/soak.py <base> [rounds=12] [every=3] [extra query] [book=61] [mode=base]

iPhone 12 profile (390x664 window on a 390x844 screen at 3x, touch, Safari UA). Per dump: renderer and GPU private
footprint plus the renderer's allocators (blink_gc, partition_alloc buffer/fast_malloc/array_buffer, malloc, cc, v8,
media, web_cache). At the end: the allocators that grew most, then after 20 s idle + GC, the Blink object types whose
count grew. Use it when the WebKit model (iosprobe3.py) is flat but Chrome's own total climbs: it names the allocator.
Needs the shared skeleton (playRound, state, #spinBtn, .fhit) and memlib's FORCE hook in the mock."""
import base64, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memlib import Browser, IPHONE_UA, FORCE, INTRO_GONE, FEATURES_UP

base = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 12
K = int(sys.argv[3]) if len(sys.argv) > 3 else 3
extra = sys.argv[4] if len(sys.argv) > 4 else ""
book = int(sys.argv[5]) if len(sys.argv) > 5 else 61
mode = sys.argv[6] if len(sys.argv) > 6 else "base"
MB = 1e6


def memdump(b):
    b.ws.call("Tracing.start", transferMode="ReturnAsStream", traceConfig={
        "recordMode": "recordUntilFull", "includedCategories": ["disabled-by-default-memory-infra"], "excludedCategories": ["*"],
        "memoryDumpConfig": {"triggers": []}})
    time.sleep(.6)
    b.ws.call("Tracing.requestMemoryDump", levelOfDetail="detailed")
    b.ws.call("Tracing.end")
    ev = b.wait_event("Tracing.tracingComplete", 60)
    h, buf = ev["params"]["stream"], []
    while True:
        d = b.ws.call("IO.read", handle=h, size=1 << 22)
        buf.append(base64.b64decode(d["data"]) if d.get("base64Encoded") else d["data"].encode())
        if d.get("eof"):
            break
    b.ws.call("IO.close", handle=h)
    trace = json.loads(b"".join(buf))
    evs = trace["traceEvents"] if isinstance(trace, dict) else trace
    names, out = {}, {}
    for e in evs:
        if e.get("ph") == "M" and e.get("name") == "process_name":
            names[e["pid"]] = e["args"]["name"]
    for e in evs:
        if e.get("ph") != "v":
            continue
        d = e.get("args", {}).get("dumps", {})
        P = out.setdefault(e["pid"], {"pmf": 0, "alloc": {}, "objs": {}})
        pt = d.get("process_totals") or {}
        if pt.get("private_footprint_bytes"):
            P["pmf"] = max(P["pmf"], int(pt["private_footprint_bytes"], 16))
        for k, v in (d.get("allocators") or {}).items():
            at = v.get("attrs", {})
            oc = at.get("object_count")
            if oc and k.startswith("blink_objects/"):
                P["objs"][k[14:]] = int(oc["value"], 16)
            if k.count("/") > 3:
                continue
            s_ = at.get("size") or at.get("effective_size")
            if s_:
                P["alloc"][k] = max(P["alloc"].get(k, 0), int(s_["value"], 16))
    rend = max((v for pid, v in out.items() if names.get(pid, "").startswith("Renderer")), key=lambda v: v["pmf"])
    gpu = next((v for pid, v in out.items() if names.get(pid, "").startswith("GPU")), {"pmf": 0, "alloc": {}})
    return rend, gpu


b = Browser(390, 664, 3, ua=IPHONE_UA, mobile=True)
b.ws.call("Emulation.setDeviceMetricsOverride", width=390, height=664, deviceScaleFactor=3, mobile=True, screenWidth=390, screenHeight=844)
b.ws.call("Page.addScriptToEvaluateOnNewDocument", source="window.__errs = []; addEventListener('error', e => window.__errs.push(String(e.message)));" + FORCE)
b.ws.call("Network.enable")
NEXT = ("(() => { const e = document.querySelector('.bonusintro.up, .totalwin .twcont'); if (e && getComputedStyle(e).opacity > .5) "
        "{ (document.querySelector('.bonusintro') || document.querySelector('.totalwin')).click(); return true; } return false; })()")
rows = []
try:
    b.open(f"{base}/index.html?sessionID=sk{int(time.time())}&rgs_url={base}&lang=en&device=mobile{extra}", .3)
    b.wait(f"({INTRO_GONE}) && {FEATURES_UP}", 150)
    time.sleep(1.5)
    r = json.loads(b.js("JSON.stringify(document.querySelector('.fhit').getBoundingClientRect())"))
    b.ws.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": r["left"] + r["width"] / 2, "y": r["top"] + r["height"] / 2}])
    b.ws.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])
    time.sleep(.6)
    if b.js("document.body.classList.contains('features-up')"):
        b.js("document.querySelector('.fhit').click()")
    time.sleep(28)   # every sound decoded

    def read(tag):
        b.gc(); time.sleep(.5); b.gc(); time.sleep(.3)
        rend, gpu = memdump(b)
        nreq = sum(1 for m in b.ws.events if m.get("method") == "Network.requestWillBeSent")
        st = b.js("({ nodes: document.getElementsByTagName('*').length, anims: document.getAnimations().length, heap: Math.round(performance.memory.usedJSHeapSize / 1e6), mob: !!window.MOBILE, imgs: document.images.length })")
        row = {"tag": tag, "R": round(rend["pmf"] / MB), "G": round(gpu["pmf"] / MB), "alloc": rend["alloc"], "objs": rend["objs"], "req": nreq, "st": st}
        rows.append(row)
        A = rend["alloc"]; g = lambda k: round(A.get(k, 0) / MB, 1)
        print(f"{tag:10s} renderer {row['R']:4d}  GPU {row['G']:4d} | blink_gc {g('blink_gc')}  partition_alloc {g('partition_alloc')} (buffer {g('partition_alloc/partitions/buffer')}, fast_malloc {g('partition_alloc/partitions/fast_malloc')}, array_buffer {g('partition_alloc/partitions/array_buffer')})  malloc {g('malloc')}  cc {g('cc')}  v8 {g('v8')}  media {g('media')}  web_cache {g('web_cache')}  | requests so far {nreq}  {json.dumps(st)}", flush=True)

    read("board")
    for i in range(1, N + 1):
        b.js(f"window.__force.push(['{mode}', {book}]); 1")
        if mode == "base":
            b.js("document.getElementById('spinBtn').click(); 1")
        else:
            b.js("void playRound(%s); 1" % json.dumps(mode))
        b.wait("state.playing", 6)
        t1 = time.time()
        while b.js("!!state.playing") and time.time() - t1 < 300:
            b.js(NEXT); time.sleep(.4)
        time.sleep(.8)
        if i % K == 0:
            read(f"round {i}")
    a, z = rows[0], rows[-1]
    print("\ngrew most (renderer allocators, MB):")
    keys = sorted(set(a["alloc"]) | set(z["alloc"]), key=lambda k: -(z["alloc"].get(k, 0) - a["alloc"].get(k, 0)))
    for k in keys[:16]:
        print(f"   {(z['alloc'].get(k, 0) - a['alloc'].get(k, 0)) / MB:+8.1f}   {k:64s} {a['alloc'].get(k, 0) / MB:7.1f} -> {z['alloc'].get(k, 0) / MB:7.1f}")
    time.sleep(20)
    for _ in range(3):
        b.gc(); time.sleep(1.5)
    read("idle 20s+gc")
    z = rows[-1]
    a2 = next((r for r in rows if any(k.startswith("blink_gc/main/") for k in r["objs"])), a)
    print("object counts, from", a2["tag"], "to", z["tag"], "(grew by more than 25):")
    for k, v in sorted(z["objs"].items(), key=lambda kv: -(kv[1] - a2["objs"].get(kv[0], 0))):
        d = v - a2["objs"].get(k, 0)
        if d > 60:
            print(f"   {d:+7d}   {k:60s} {a2['objs'].get(k, 0)} -> {v}")
    print("errors:", b.js("window.__errs"))
finally:
    b.close()
