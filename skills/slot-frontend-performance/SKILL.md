---
name: slot-frontend-performance
description: Make an HTML5 slot frontend (PixiJS v8 / Spine / CSS+canvas, Stake Engine iframe) run smoothly on mid phones, iPhones (WebKit) and high-refresh screens - renderer settings, batching, masks/filters, text, texture upload and GC, DOM/CSS compositor traps, a light MOBILE tier for iOS (zoom-fit, no character/live background), a fast loading screen, and a measurement workflow (CDP traces, frames presented, iPhone emulation + WebKit memory model, throttled cold loads, interleaved A/B). Use when the game lags, hitches at spin start / big win / bonus, reloads or lags on iPhone, loads slowly, drains battery, or before shipping a build.
---

# Slot frontend performance

Sources: PixiJS v8 docs (performance-tips, render-groups, cache-as-texture, garbage-collection, particle-container), Esoteric spine-pixi docs, engine.io Discord 2025-2026, four profiling passes on our own Stake games on this machine (2026-10), and the iOS reviews of Tipsy Harvest and Voodoo on Bourbon (2026-11, `research/mobile_tier_and_loading_2026-11.md`). Full research: `research/web_frontend_perf.md`, `research/discord/digest_*.md`. Measuring tools: `tools/memprobe/` in this repo.

## Rule 0: measure first, and measure the right thing
- This machine: 2560x1440 **165 Hz** AMD iGPU (Chrome renders there). Anything uncapped runs 165/s. The Claude browser pane competes for the same GPU: single runs swing 2x, so run **interleaved A/B with medians**.
- rAF fps UNDERSTATES compositor animations. Judge smoothness by frames presented: trace `--cats=-*,viz,devtools.timeline` and count `Display::DrawAndSwap`.
- Use replay mode (`?replay=true&...&event=<id>`) so every run plays the same round.
- Headless `--headless=new` Chrome over a stdlib Python CDP client gets the real GPU (check UNMASKED_RENDERER). Long tasks -> attribute to function@line. Composite failures -> trace `blink.animations`, read `compositeFailed` bits (Chrome 155: 1<<17 no visible change, 1<<18 important property, 1<<6 incompatible).
- Real devices: `chrome://inspect` (Android), Safari Web Inspector (iPhone). CPU throttling won't show fill-rate limits; render at DPR 3 to approximate.
- Ship an in-game `?perf=1` HUD (frame-time p50/p95/p99, frames > 20 ms per spin) - the only easy metric on iOS.
- Spector.js for draw calls (aim < 30-50 on mid phones), @pixi/devtools for scene/textures.

## Renderer setup (Pixi v8)
```ts
await app.init({ preference: 'webgl', resolution: Math.min(devicePixelRatio, 2), autoDensity: true,
                 antialias: false, powerPreference: 'high-performance', backgroundAlpha: 1 });
app.ticker.maxFPS = 63;   // NOT 60: Pixi floors frame delta to whole ms, 60 drops frames on a 60 Hz panel
app.ticker.minFPS = 30;
```
- Force WebGL: WebGPU caused iOS flicker (Discord) and Safari 26.x has open WebGPU bugs; Pixi labels WebGPU experimental.
- Every ticker must be capped: spine-pixi `autoUpdate` runs on `Ticker.shared` (uncapped) unless the Spine gets `ticker: app.ticker`. Drive GSAP from the same ticker.
- Handle `webglcontextlost/restored`; rebuild generated textures/gradients (white canvas after tab switch).
- Mipmaps (linear-mipmap-linear) instead of brute resolution against pixelation.

## Draw-call and fill-rate rules
- Atlases: few pages so sprites batch (16 textures/batch). Pages <= 2048 for low tier, never 4096x4096 on old iOS (crashes).
- Group by blend mode: all additive glows in ONE container above symbols, not interleaved.
- Masks: rectangle (scissor) << Graphics (stencil) << sprite masks (filter). Reel windows = rectangle masks.
- Filters/blur/glow live = biggest phone killer. Bake glow into art; `cacheAsTexture` static filtered layers (wrap in parent); set `filterArea`.
- RenderGroups for background / reels / HUD. `cacheAsTexture` for static frame, paytable; never toggle per frame.
- BitmapText for anything that changes (win counter, balance). `Text` re-rasterises + re-uploads on each change.
- ParticleContainer (v8) for coins/sparks/smoke: one FX atlas, only position dynamic, set `boundsArea`/`filterArea`. Measured: 2,000 smoke sprites + AlphaFilter 4.9 ms -> 1.15 ms.
- `interactiveChildren = false` on reels/FX; fixed `hitArea` on buttons. Cull only tall strips/off-screen layers.

## Hitches (spin start / big win / bonus)
- First use of a texture mid-spin = decode + upload stall. Load bundles (`load`, `base`, background `bonus`), then `renderer.prepare.upload(...)` / render once at alpha 0 before the scene shows.
- Texture GC evicts textures idle 3600 frames (~60 s): bonus art re-uploads next bonus. Raise `textureGCMaxIdle` or manage the bundle.
- Shader compile on first use (filters, Spine darkTint renderer): warm every path in the loader.
- Resizing a shared WebGL canvas mid-animation = GPU queue stall (we saw 50-400 ms at every spin start).
- `getImageData`/`toDataURL` on a GPU canvas = `ReadbackImagePixels` stall (~14 ms each). Do it at build time or `{willReadFrequently:true}`; warm one item per idle slot.
- Big allocations per frame -> GC pauses 10-50 ms on phones. Pool tweens/particles/points; no closures/spreads in the ticker.
- Audio: never HTML `<audio>` for SFX (lag after ~30 s, Discord). Howler sprites decoded at load; long music `html5: true`.

## DOM / CSS over the canvas
- Chrome samples every running Web Animation on the main thread each frame, scaled by keyframe count (105 idle wanders x 193 keyframes = ~9 ms/frame; 49 keyframes -> ~5 ms). Keep idle CSS animations short and few; pause off-screen ones.
- Animate only transform/opacity. A declared transform/opacity `transition` on an element can make its keyframe animations fail compositing even when idle - remove it. No box-shadow inside transform keyframes (move to ::after opacity). Cancel overlapping WAAPI animations on the same element.
- Never read layout (offsetWidth, getComputedStyle, animation getters) in a frame loop; batch DOM writes per rAF. Avoid `filter`/`backdrop-filter` over the animating canvas; animated `mask-position` repaints the layer every frame.
- Hundreds of per-element layers saturate the compositor; prefer one canvas for many moving pieces.

- **A menu that blurs the game behind it**: one small picture per scene, blurred beforehand and stretched over the window, fades in. Never a live `backdrop-filter`. Owners like the character, board and bar to fade out meanwhile,
  so nothing under the menu has to be drawn at all (Holly Haze, 2026-12-22).

## Budgets (starting points, not standards)
iOS crashes come from ONE oversized atlas/texture, not total size. Nobody knows if the Engine CDN compresses - assume raw transfer. Load audio after the game starts; lazy-load extras but never visibly in menus.
JS+CSS <= ~2 MB; first playable 8-15 MB; total 10-20 MB (35-40 MB called too big for mobile); peak GPU textures <= ~150 MB on iOS; 15-30 animated skeletons on screen; idle symbols static.

## Workflow
1. Reproduce with replay + fixed event, capped device profile.
2. Trace; find the top long task / composite failure / frames-presented gap.
3. Change one thing; interleaved A/B >= 5 runs each; report medians and worst frame.
4. Keep the before/after numbers in the commit message.

## iPhone / WebKit: the MOBILE tier
The causes of iPhone reloads, the tier's detection code, what it drops and how to measure without a device are in the
`slot-ios-webkit-memory` skill - read it first. What the LAG side added (zeqpz/orleans 2ef6d35, "the mobile version is
very laggy on the iPhone"):
- **Results (iPhone 12 390x844 @3, 4x CPU throttle, same books, `tools/memprobe/lag.py`):** frame p95 idle 54.5 -> 12 ms,
  pops 79 -> 18, big win 103 -> 24 (worst 473 -> 73), bonus 73 -> 18 (frames > 33 ms 1122 -> 111). The CPU profile's top
  costs before were the character rig's skinning, layout reads, `getKeyframes` sampling of idle wanders (25 Multi slots
  + the frame), a star canvas and a candle flame. The zoom fit alone took the WebKit model at boot 647 -> 395 MB.
- **A background made for the phone, not the desktop plate cropped:** a 2:3 portrait painting composed for an upright
  screen (sky/moon above the board, a calm middle, simple dark ground under the bar) plus the 16:9 still for a phone on
  its side, ~0.4 MB WebP each. Two stacked paintings (16:9 above the board + a stretched one behind) read as "two split
  backgrounds" to the owner.
- **The preloader must be tier-aware.** A loader that collects every `url()` in the stylesheet fetches and holds art from
  rules that never apply - the 4K desktop plate (33 MB decoded) on a phone, the phone art on desktop. Filter by tier.
- **A canvas under a zoomed ancestor:** a `ResizeObserver` does NOT fire when only an ancestor's zoom changes, so a
  canvas sized before the fit stays tiny (a live candle flame drew 14 px for a 47 px box). Re-check
  `getBoundingClientRect() x DPR` against its buffer a couple of times a second in its draw loop.
- **Owner's call, overriding "no backdrop-filter on phones":** keep the frosted blur behind the bonus shop, the rules
  panel and the HUD pop-ups (one `backdrop-filter` layer while the game is at rest behind it); kill it everywhere else.
  A small signature effect (the skull candle's flame) can come back at 30 fps once it is sized right.
- On an upright phone, lay the bonus shop's cards out as wide rows (art | name, pips, words | price, button) instead of
  tall columns (131x315 -> 336x89 px) - "make the bonus boxes for mobile less vertical".

## The loading screen (measured 2026-11)
"The loading screen is bugged and takes forever" was two bugs: it waited for EVERY animated clip of every symbol (24-63 MB by screen), and the progress bar counted that whole download as ONE step of ~300, so it raced to 99.6% and sat there for 13 s.
- Wait only for what the first screen shows: pictures, sounds, fonts, the symbols' LANDING clips. Stream the hit / Multi / idle clips and the music preload AFTER the loader (a gate promise the loader resolves; replay mode opens it at once; a 25 s fallback). A clip that is not in yet must have a fallback (hold the rest pose).
- Weight the bar by bytes, not by count. Careful with `array.map(one)` when `one(promise, weight)` gains a second parameter: map passes the index as the weight.
- Cap it: `Promise.race([all, 30 s])` - nothing may hold the game shut; everything has a fallback.
- Log it: `?loadlog=1` prints when each piece came in (`[load] symbol landings 8256 ms`).
- Result, cold load at 20 Mbps / 60 ms (`tools/memprobe/loadtime.py`): phone 22.1 -> 9.6 s, desktop 22.2 -> 10.5 s.
- Measuring trap: sheets fetched inside a Web Worker escape BOTH the CDP network throttle and `performance.getEntriesByType('resource')` - a throttled test then looks fast. Give the worker path an off switch (`?sheetworker=0`) for measurement.

## Measuring tools in this repo (`tools/memprobe/`, stdlib CDP + headless Chrome; see its README)
`lag.py` frame times + CPU profile per scenario; `iosprobe3.py` the WebKit memory model through a boot or a replayed
round; `who.py` who owns the canvases and textures; `loadtime.py` a throttled cold load (bar over time, MB by kind);
`wkprobe.py` a replayed round in real WebKit. Probe gotchas: `memlib.console()` keeps only errors and warnings; a
features screen's body class can be set before it shows (wait for `#intro` gone instead); pass a desktop UA explicitly
for desktop runs; A/B against the committed build by serving it as `index_before.html` beside the new one.

## A CSS + canvas game's lag pass (Slay Ride, 2026-12-17)
Medians of at least 5 interleaved runs in headless Chrome (~240 Hz) on a machine saturated by other jobs. Single runs
there are noise. Code: zeqpz/slayride `frontend/frameloop.js` and `warmpaint.js`.
- **First-use GPU compiles freeze the first feature rounds.** The first paint of a CSS effect (a card, a multiplier's
  glow and badge, a fire box) builds a GPU pipeline:
  - 3-5 freezes of 350-575 ms per run; worst frame median 517 ms;
  - in the same session a second time the worst is 54-75 ms;
  - a GPU trace shows compile time in the GPU process while the page's own thread is idle.

  Fix: paint each effect once at ~0.4% opacity for ~1.2 s during a transition (`warmpaint.js`). Worst frame
  517 -> 79 ms; 0 frames >= 250 ms in 5 of 5 runs. It moves a 0.7-0.9 s GPU stall to the intro hand-over, so hide it
  under a transition. The first big win (150-350 ms) has the same cause: warm it too.
- **One frame clock for every always-on loop.** Each loop's own `requestAnimationFrame` asks for EVERY refresh. Each
  refresh is a full main-thread frame in which every running CSS animation is restyled. Nine loops did that: sky,
  layers, scene sheets, smoke, board, symbol clips, the rig's Pixi ticker, and Pixi's own `system` ticker (a pointer
  poll; stop it where the canvas takes no pointer).

  `FrameLoop.raf(cb, wait)` ticks on a fixed 63/s grid and sleeps on a timer between ticks. Slower loops say when they
  are next due; a clip says when its next frame flips. On screens of about 90 Hz or less it asks for each refresh as
  before.
  - Idle on a quiet machine: 215 -> 62 frames/s, main thread 408 -> 186 ms/s, style recalc 208 -> 62 ms/s.
  - Spins: board render p95 65 -> 55 ms.
  - Moving the spin button's turning arrows onto it cut spin-time thread work by 16%.
  - Move the small drift loops too (pieces of an intro, bonus plates floating): one loop per element at 240 Hz adds up.
- **Size a canvas to the density it is shown at.** A burst canvas supersampled at DPR 2 was 3344x2892 (39 MB),
  cleared and redrawn every burst frame. At shown density it is 2063x1784, and 2D canvases total 113 -> 87 MB.
- **One throw kills a canvas loop.** `arc()` with a negative radius throws `IndexSizeError`, and the loop's next
  frame is never asked for: coins froze in mid-air. A rAF timestamp can be earlier than the `performance.now()`
  taken when the effect started, so clamp the progress: `u = Math.max(0, (now - t0) / life)`.
- **What didn't help:** keeping a fit routine from forcing layout (32 -> 0 ms/s in its own frames) changed nothing
  in total, because other code forces the same layout in that frame. Measure the whole frame, not the function.
- **Still open there:**
  - the snow pile's main-thread frame at the intro and bonus hand-overs (0.3-3 s);
  - DPR-2 symbol-sheet uploads (300+ MB) overlapping the first rounds (400-770 ms frames);
  - per-cell style reads on phones (up to 99 ms/s during spins).

## Second pass on the same game (2026-12-22): load, first use, steady cost
Tools, all in zeqpz/slayride `tools/slayride/qa/`: `slowlink.py` (serves two builds side by side on a throttled line), `load_perf.py`, `late_perf.py`
(what arrives after its screen opened), `trace_perf.py --shaders` (names the paint that built a GPU program), `soak.py` (60 rounds, leaks),
`fallcheck.py`, `orphans.py` (shipped files nothing names). Medians of 3 interleaved runs, new profile each time.

| | before | after |
|---|---|---|
| first picture, desktop, 20 Mbps | 3.69 s | 0.49 s |
| features screen can be left, desktop / phone | 7.51 / 6.63 s | 5.78 / 4.69 s |
| fetched by then, phone | 15.1 MB | 6.6 MB |
| longest gap after START, base 68 / 28457 | 1,172 / 1,236 ms | 48 / 56 ms |
| main thread in a spin | 385 ms/s | 288 ms/s |

- **First picture in the first kilobytes**: the ident's letters as inline paths and CSS colours, before Pixi and the script; no script blocks paint.
- **One ranked queue for every picture** (FIRST, PLAY, REST) instead of 250 requests at once. The bar counts bytes, not files.
- **Warm by kind of paint, not by picture.** The freeze is Chrome building a program the first time it meets a blend, a gradient's interpolation, a
  blur's width or a clip (10-860 ms each). Paint one swatch of every kind at .004 opacity ON TOP of everything: what an opaque card covers is
  never drawn. A few looks only warm in their real place and scale (a held column's light had to be warmed on the board itself).
- **Warm from the book**: a replay, a resumed round and a bought bonus are known early, so decode exactly what they will show, then let go of it.
- **Reading computed styles of moving cells is the hidden cost of a spin.** 35 invisible DOM cells drove a canvas: 70 animated styles worked out 60
  times a second. Leave an empty animation for the clock and events and compute the fall from the same keyframes in the canvas.
- **Variables animated by script restyle every child.** Drift a title with `translate` / `rotate` keyframes on the compositor instead.
- **Share of time spent in late frames** compares two builds fairly when their loops run at different rates; p95 of frame gaps does not.
- **What stayed out of reach**: p95 under 24 ms at 4x CPU (37-45 ms). No single large piece was left, only drawing less.
- The price of no hitches is time before START (a replay's card came 1.6 s later on a first visit). Spend it while nothing moves, and say so.
- **iPhone model**: SNOWED IN 587 -> 334 MB, by one density of each picture, one full-screen layer at a time and releasing title art after use.

## Third game (Broadway on Nashville, 2026-12-23/24): a living room that costs less than the still one
Code and logs: zeqpz/broadway, `docs/rework/log/speed.md`, `fx.md`, `room.md`; tools `tools/broadway/v4/fx/perf.py`, `qa/load_profile.py`.

| base 88, 1600x900, old and new in turn | old | new |
|---|---|---|
| main thread per frame, the drop / a win of seven / break and refill | 9.1 / 9.7 / 9.7 ms | 3.7 / 2.7 / 3.8 ms |
| time spent in late frames | 8.2 / 14.8 / 6.6 % | 0 |
| first big win of a session, longest stops | 224, 255, 115 ms | none over 35 |

- **A `box-shadow` with blur on a fade is redrawn at every step**: 45-220 ms each in the graphics process, just as the scatters landed. Bake it as ONE picture that snaps on.
  A nine-slice and a fade each had to build a program of their own first (70-80 ms).
- **`createImageBitmap` with a resize scales on the calling thread** (50-150 ms a plane). Do it in a worker and pass the bitmap back.
- **A tiny test draw does not warm a picture.** Chrome uploads a copy the size of the draw: 4x4 px warms 4x4 px. Lay each picture whole on a canvas of its own, one every 60 ms.
- **Prepare what this round will show**: the bonus's scene while the board is still being dealt, only the win signs this win reaches, one piece every 90 ms.
- **Thirty blended CSS layers cost 118 ms of main thread a second with everything frozen.** One black canvas with every lamp and beam on it, screened over the room once, replaced
  them. The whole room (traffic, bartender, guests, lights) is 0.6-0.7 ms of script a frame.
- **A rehearsal must let go of what it borrowed.** The faint first showing of the big win shared the real one's canvas; a win that opened at its last step came up without sign and
  figures. Ask "has the real one started?" before each step AND right before taking the canvas. Test it by opening the real thing at the first, a middle and the last step and in
  each faint frame (`warm_race.py`): the old build failed one of six.
- **Springs need small steps.** On one slow frame the springs of a neck and a hat ran away and threw the head out of the picture. Split a long frame into small steps, and start again
  from rest if a value ever leaves its range.
- **`long-animation-frame` names the script; when it names none, the time is the graphics process.** Take a trace (`gpu`, `cc`, `devtools.timeline`), then play the same round with one
  style rule off at a time.

**When to measure.** At 80-90 % processor load the same checks failed for the old and the new build alike, the old one more often (up to 164 ms). At 15-25 % both passed 16 of 16. A single red
result on a busy PC says nothing: run old and new in turn, print the load beside each run, and repeat on a quiet machine before calling it slower or faster.

**Count downloads at the server.** The page's own resource list misses what workers fetch.

**Reduced motion and "nothing moves" checks** compare pictures of canvases. Compare only the canvases of the scene in question: another scene that lies hidden and finishes loading a few
seconds later reads as movement.

## Fourth game (Juice Dojo, a canvas slot, 2026-12-22 to 24)
| | before | after |
|---|---|---|
| first picture / start plates, 10 Mbit | 3.5 / 18.9 s | 0.16 / 13.0 s |
| first load | 19.0 MB | 10.2 MB |
| bar at rest, style recalculations a second | 153 | 0 |
| longest stop on the way into the two bonuses | 272 / 440 ms | 95 / 105 ms |

- **The loader is in the page itself** (48 KB of pictures written into it): no request before the first picture. Its ring fills by the bytes that came in.
- **A stop on a transition is work done in one frame.** One plane of the new place a frame, before the stroke; the torn-edge clip rehearsed as a thumbnail while the hall is quiet; the rest while the bonus card stands. If a picture is late, keep the OLD place (4 s at most): opening on
  the wrong room for a second was seen on film and in no number.
- **A screen warmed unseen must not take presses.** `pointer-events: none` on the parent is undone by a child that sets `auto`: the menu's tabs swallowed taps meant for the bar. Test with `elementFromPoint` over every key while it warms.
- **A rehearsal needs a budget** and must be skipped in a tab that draws no frames.

## Name the graphics program, then leave the blur out (Mr. & Mrs. Claus, 2026-12-24)
A DOM, CSS and canvas cluster game. Stories and the full table: `research/mrs_claus_rework_2026-12.md`. Tools: `tools/frametrace/` (its README says what each answers).
First picture 5.6 -> 1.1 s, features screen 9.9 -> 5.5 s, longest stop in the first win 346 -> 115 ms (the last pass took off another third), in an avalanche 376 -> 55.

**Kinds of paint, once more, now with names.** `trace.py --shaders` lists every graphics program a moment had to build and which paint asked for it.
- **A blur, gradient or glow that runs to nothing in a quick move costs a program for each step of its width.** Leave it out (fade, scale, brightness are enough) before you paint it early. Painting six such
  blurs early only moved 1.0 to 1.9 s into the loading screen.
- **The width counts on the screen, not in the stylesheet.** The same move took 57 ms at 1200x675 and 1.8 s at 400x225. Trace the pop-out and a 3x phone too: dense screens enlarge pictures with a smoothing no desktop at 1x uses.
- **A stand-in must be the real thing**: the real class, turned *and* level, moving as the round moves it. Standing still the same styles take other programs; three guesses failed for that.
- **Small dressings count.** A gradient strip hiding a hairline under a picture joint cost 394 ms at the first win. A slice of the picture itself as a data URI costs nothing.
- Fractional pixels change the program (a board well, a flash box). Warm all of them, or put the box on whole pixels.
- Order: what every spin needs behind the studio ident; what wins and bonuses need in the first still moment after the features screen has landed. All of it behind the ident made everybody wait 3.3 s longer.

**Bursts.** Hundreds of small elements with an animation each are hundreds of layers the browser walks on every frame (1,460 in one avalanche: 41 stops over 100 ms). Draw them on one canvas: 0. Measure the board once per burst, not once per piece.
Give that canvas the pixels that are shown (15.1 -> 4.8 MB on a phone). With a density under 1, divide the wiped area by it, or old pieces stay at the right edge. Cut the pieces' sheet on the CPU: painted on the graphics card its blurs cost 0.4 s.

**Things that hold on.** An endless `element.animate()` keeps its element, and the whole removed scene round it, alive. Cancel it before the scene goes. Only a soak of 40 rounds with every bonus shows this (count nodes, canvases, their pixels and running timers after a garbage collection).

**The shared clock may sleep, at rest only.** Between two of its frames it need not wake on every refresh: 328 -> 199 ms of main thread a second on a 165 Hz screen, 803 -> 351 on a phone at 4x. In a round the sleep made more late frames.

**Loading.** Fonts as WOFF2 (318 -> 168 KB). Big JSON tables gzipped and unpacked in the page (1.6 -> 0.5 MB), with a check that refuses an old copy. A heavy canvas picture (a neon tube, a candy cane) drawn once by a worker with a context of its own. No `toDataURL` on a
graphics-card canvas on the way into a bonus (0.3 s a tile): draw in main memory, write it off the thread, long before. Don't ask a shader program whether it is ready with a call that waits for it: use `KHR_parallel_shader_compile`.

**Tried and not kept** (each looked certain in the profiler): asking for styles once per spin instead of per cell; measuring a square once per frame instead of a hundred times; reading places first and writing after; one paint after the other instead of all in one frame (1.3 s slower);
a small picture in place of the whole word for its blur (other programs). The profiler charges its own work to calls made often. Judge by `cputime.py` or by frames, never by the profile.

**Measuring on a PC that others use.**
- One browser at a time, builds in turn (A B, B A), at least 3 runs, medians with lowest and highest. `quiet.py` waits for a quiet moment and says whether a run was a fair one.
- Late share and p95 swing with the PC (1 to 22 % for one build). Longest stop, programs built, MB, and the CPU time of the page's thread (`cputime.py`) do not.
- **Measure again after the last merge**, all sizes, whole rounds. The worst new stop came from a polish stream's stylesheet, not from the speed stream. To find it, serve copies with one commit taken out.
- A probe with its own `requestAnimationFrame` loop keeps the page awake: its figures for a game at rest are too high.
- An emulated phone on a 165 Hz screen serves 165 refreshes a second: 4x CPU looks worse than a real 60 Hz phone.
- Screen off (Windows log, Kernel-Power 506 / 507) = throw the numbers away.
- When it is not proven, write "not proven". That sentence led to every fault above.

## Coconuts (PixiJS 8, pixel art, 2026-12): more motion for less work
Medians of 3 interleaved runs: main thread at rest 385 -> 240 ms/s, in a big win 373 -> 262; on an imitated slow phone the time in frames over
25 ms in a big win 47 % -> 13 %. What changed (the parts were not timed one by one):
- **Symbols rest.** At most four of thirty are awake (`slot-animation-pipeline`); before, 30 skinned meshes moved every frame.
- **Drawn once, moved by the compositor.** The bar is rastered once; a change of world only eases colours and opacity. Menus lie on one
  blurred still.
- **One-byte sprites coloured in the shader** (`slot-pixel-art`): three lights for the price of one page.
- **Soft light in four tiny passes** over the finished picture, none while no light is on. No live filter anywhere.
- **Look for the atlas nobody draws from any more.** After the new scenery went in, 8.5 MB of old backdrops stayed on the card.
- What stayed heavy: the feature hit, 73 % late on the slow phone (94 % before).

### Loading
- **The first picture needs no file.** Letters, style and a small script of the studio ident inside `index.html`, and a stylesheet that does not
  hold up the first paint: first letter 0.88 -> 0.19 s at 20 Mbps.
- **Ask again.** One lost answer left the loading bar standing for ever. Every game file is asked for up to four times, with growing pauses
  (Pixi: `loadOptions = { strategy: "retry", retryCount: 3 }`), then a message to tap. Test it: lose every file once; lose one for good.
- A world's atlas that never arrives must not hold a round: after 4 s at most the round goes on without it.
- **Throttle at the socket** (`tools/frametrace/slowlink.py`). The browser's own throttle misses what Pixi fetches in its worker (.02 MB of pictures
  counted instead of .26), so loads look fast.
- Traps on Windows: `localhost` tries IPv6 first (about .25 s per connection, use `127.0.0.1`); short sleeps round up to 15.6 ms; Python's stock
  HTTP server refuses the sixth waiting connection and the page hangs now and then (`request_queue_size = 128`).

### Fair timing on a busy machine
- A build or a film running next door turned 6 s of loading into 13. Throw such a set away.
- Turn about, old first then new first, medians, and the same book. A shorter pass of 3 runs had p95 12.5 -> 18.1, the longer one of 6 runs
  15.1 -> 12.3: that p95 was noise, so claim neither.
- Compare round LENGTH too (within 6 %), and count display objects after passes 1-4 of the same rounds: the number may not grow.
- Measure a build from its own folder and port. Another session rebuilding the shared `dist` mid-run spoils it without a word.
