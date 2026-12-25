"""Which graphics programs do these moments of the game have to build, and what does each cost? A kind of paint is worth painting early only if a round
needs its program. Reads the raw traces trace.py keeps.

  python tools/frametrace/trace.py OUT.json spin:base:BOOK x=PORT --runs 1 --shaders --keep raw_a.json     (serve a copy with your early painting off, for the whole list)
  python tools/frametrace/paints.py raw_a.json [raw_b.json ...]

Prints: ms to build (one worker thread; programs of one frame are built side by side), the program, and where in which trace it was first wanted.
"""
import collections, json, os, sys
short = lambda d: d.replace("RP((BGRA8+D16 x1).rgba) + ", "").replace("LocalMatrix", "LM").replace("RenderStep", "").replace("CoordNormalize", "CN").replace("BlendCompose[SolidColor, Passthrough, PorterDuffBlender]", "SHADOW").strip()
cost, need = collections.defaultdict(float), collections.defaultdict(list)
for f in sys.argv[1:]:
    ev = json.load(open(f)); a = next(e["ts"] for e in ev if e["name"] == "AAA")
    for e in ev:
        if e["name"] == "CreatePipelineAsyncEvent::InitializeImpl": k = short(e["args"].get("label", "?")); cost[k] = max(cost[k], e.get("dur", 0) / 1000)
        elif e["name"] == "createGraphicsPipeline" and e["ts"] >= a: need[short(e["args"]["desc"])].append(f"{os.path.basename(f).rsplit('.', 1)[0]} {(e['ts'] - a) / 1000:.0f} ms")
print(f"{len(need)} programs, {sum(cost[k] for k in need):.0f} ms")
for k in sorted(need, key=lambda k: -cost[k]): print(f"{cost[k]:6.0f}  {k}   ({'; '.join(need[k][:3])})")
