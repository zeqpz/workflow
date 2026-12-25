# frametrace: what stops the picture, by name

Python standard library and a local headless Chrome (`tools/cdp.py`). Windows for `quiet.py`'s processor and graphics card load.

| tool | answers |
|---|---|
| `slowlink.py` | serves one or more builds side by side, each on its own port, over a line you choose (`--mbps 20 --rtt 60`), wallet calls passed on to your mock RGS. HTTP/1.1, cacheable, with a log of every request (`/__log`). Sees what Web Workers fetch, which Chrome's own throttle misses |
| `trace.py` | what a moment costs and what held its frames up, one build beside another. `--why`: what every thread did in each gap. `--shaders`: every graphics program that had to be built and which paint asked for it |
| `paints.py` | from traces kept with `--keep`: the dearest programs and where they were first wanted |
| `cputime.py` | CPU time of the page's own thread in a round, which other programs cannot add to |
| `quiet.py` | imported by the others: one browser slot for a whole run, waits for a quiet moment, says whether a run was a fair one |

```
python tools\frametrace\slowlink.py --api 8861 8894=C:\game\front 8895=C:\before\front
python tools\frametrace\trace.py out.json spin:base:BOOK before=8895 after=8894 --runs 3
python tools\frametrace\trace.py out.json spin:base:BOOK:8 now=8894 --runs 1 --shaders --keep raw.json
python tools\frametrace\paints.py raw.json
python tools\frametrace\trace.py out.json spin:bonus:BOOK now=8894 --from 20 --secs 10 --why --size 400x225
python tools\frametrace\cputime.py cpu.json before=8895 after=8894 --jobs base:BOOK --secs 20
```

- Serve builds with `slowlink.py`, not from the mock itself: the tools ask it for `/__link`, and a mock that redirects `/` ends in a 404.
- The builds take turns (A B, B A). Every run is a new browser profile, so programs are built as for a new visitor.
- With `--shaders` the columns `busy`, `script` and `long` are empty or low: those trace categories are off to keep the file small. Take timings in a run without it.
- A run keeps a frame loop of its own going: figures for a game at rest are too high.
- Trace at 1200x675, 400x225 and `--phone` (390x844 at 3x). The programs are not the same ones.

**What they expect of the page** (our shared slot skeleton; adapt `enter()` and `PRE` in `trace.py` for another game): `playRound(mode)`, `state.playing`, `state.skip`, `setRapid()`, `RGS.state.authenticated`, a `.features.up` screen that a click leaves,
`#replayPlay` with `data-phase` for `replay:`, and a mock that takes `POST /mock/force {sessionID, mode, event}` to fix the next book.
`SLOT_SPINS` holds the books of the scene `spins`. `SLOT_LOCKS` is the folder of the browser slots (default `~/.slotlocks`): give every session on the PC the same one.
