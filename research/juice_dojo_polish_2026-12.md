# Juice Dojo polish pass (2026-12-13 to 12-18): what we learned

Juice Dojo (`zeqpz/gojojuic`, branch `polish/slowmo-visual-pass`) is a canvas-2D, Fruit-Ninja-style slot. This pass shipped Engine front v9 to v12. This note keeps the numbers and the traps; the short rules are in `skills/slot-animation-pipeline` and `skills/stake-engine-publish`.

## 1. Fruit thrown in: solve the throw backwards
Owner: "instead of them unrealistically just getting pushed into the middle so they are all lined up just predict exactly where every fruits should come from for them to all be tossed differently from the sides slightly then all line up perfectly naturally with good trajectory predictions".

- **Old way:** fruit fell or rose and were eased sideways onto their columns. That sideways slide is what reads as fake.
- **New way:** each fruit is a real projectile, so position is a closed form of time and no stepping is needed.
  - **Physics:** gravity plus light linear drag.
    - vertical: `y(t) = y0 + (g/c)t + (v0 - g/c)(1 - e^-ct)/c`
    - sideways: `x(t) = x0 + vx0(1 - e^-kt)/k`
  - **Solve backwards from the cell:**
    - Pick the flight time T so that the apex is the cell at the line-up moment. The rise for apex time T is `h = (g/c)((e^cT - 1)/c - T)`. Bisect for T (44 iterations on [0, 8] s), then `v0 = (g/c)(1 - e^cT)`.
    - The launch x comes from a side offset; then `vx0 = (cellX - x0)k / (1 - e^-kT)`.
  - **Constants:** vertical drag c = .3, sideways drag k = 1.7. Per-fruit jitter: g ±3%, c 0.8-1.2x, k 0.9-1.1x.
  - **Gravity per wave:** solved so the top row's throw takes `1.05 s / pace`. Lower rows have shorter throws, so they leave later and everything meets at once.
- **Cap the side offset by flight time:** `lim = .6 S (e^kT - 1)/k`. Otherwise long throws still drift fast at the apex; we saw 307 px/s before the cap and 70 px/s after.
- **Measured:** 144 arrivals in base:225, 0 px error at every frame rate, vy = 0 at the apex, flights of 0.65-1.14 s.
- **Hold the formation with an exact critically damped spring:** `e(t) = (e0 + (v0 + w e0)t)e^-wt`, with w = 9, solved over dt and applied on both axes. Knocks from flying halves then settle back in line. Before that, held rows spread 0.43 of a cell; after it, 0.14-0.16 of a cell, briefly.
- **Kept on the old drop from above** (WRONG in the end: the owner had all three removed on 2026-12-24, "make sure our fruits never fall straight down"; see `juice_dojo_rework_2026-12.md`):
  - bomb waves (their own choreography);
  - rounds with Skip pressed;
  - reduced motion.
- **Check it with an overlay:** a `--pre` script draws every fruit's path. The arcs should come up from under the bottom edge, lean in slightly from the sides, and end exactly on their cells.

## 2. A book's pace ramp can make a bonus unwatchable
Owner: "the bonus goes way to fast like its unwatchable and obnixious also it doesnt have the new throw animations".

- **The cause:** the book's per-wave `pace` climbs 0.025 a wave. The front end ran waves at `min(1.7, pace * 1.1)` in a frenzy, and gravity scales with pace².
  - So by wave 22 the frenzy ran at 1.7x speed with 2.9x gravity, and every throw was over in about half a second.
  - The throws were there. They were just too fast to read, so the owner reported them as missing.
- **The fix:**
  - Frenzy pace is `min(1.12, 1 + (pace - 1) * .3)`.
  - The apex time is `1.1 s / pace`.
  - The frenzy holds (first-cut zoom, big-hit hold, line lock) were brought close to the base game's.
- **Result:** all 50 Xtreme waves throw in 0.6-1.1 s, the same as the base game. A frenzy now runs longer: the 50-wave Xtreme replay takes about 4.5 minutes.
- **Rule:** cap a book-driven speed ramp in the front end, and check the LAST waves of the longest bonus, not the first.

## 3. Juice splashes as Blender liquid simulations
(Replaced on 2026-12-22 by live particles, and the wall residue removed on the owner's word: `juice_dojo_rework_2026-12.md`, sections 1 and 2. The Blender part still holds for liquid that is filmed.)

Owner: "render the splashes in blender as liquid splashes ... very dynamic and all types of different splashes ... explode and start from the fruit then leave residue on the back wall with a watery reflection".

The OpenRouter photo splashes they replaced were 3-frame flipbooks per juice, 3.8 MB in total. The owner said they "don't blend well, overlap weird and don't look realistic".

### Building them (`tools/blender/build_juice.py`, about 40 min on an RTX 3070 Ti)
- **Simulation:** Mantaflow FLIP at real scale: one fruit's worth of juice (r = 5 cm, g = 9.81 m/s²), made of blobs that each get their own starting velocity.
  - Resolution 160 is a bit lumpy, and the blob splashes stretch more than they tear. Higher resolution costs render time.
  - The viscosity solver was about 20x slower, so pulpy juice uses surface tension instead.
- **Render:** Cycles on the GPU (OptiX).
  - Front-on orthographic camera, transparent film, motion blur, OIDN denoising.
  - Material: a glossy surface (IOR 1.34) over a random-walk subsurface body.
  - The back light goes in its own light group, so the packer can find thin sheets and make them half see-through.
- **Frames:** keep 12 frames of the first 0.18 s. Frame 0 is the juice still inside the fruit, so the splash starts from the fruit.
- **Types:** 15 rendered, 14 used: radial bursts; fans at 0, 45 and 90 degrees (mirroring covers 135); a sheet that tears into a web; heavy pulpy bursts; fine spray; glossy blobs.
  - A ring-shaped sheet was dropped: it stayed a clean hoop and read as a shock wave.
- **Wall residue:**
  - The wall is the simulation's back border, and a depth pass gives how thick the juice stands.
  - Every splat and drip is rendered twice, lit from the left and from the right. The game slides its highlight between the two as the camera moves, and that is what reads as wet.
- **Run headless:** `blender -b --python`, never with `--factory-startup` (it drops add-ons). In `-b`, enable Cycles if only EEVEE is listed.
- **Raw output:** renders and caches are 753 MB, kept in `art/raw/` (gitignored).

### Shipping them
- **One neutral grey atlas for every juice:**
  - Each splash is coloured at draw time on a small scratch canvas. Fill with the juice colour, `hard-light` the grey over it, then `destination-in` the grey to cut it back to its shape.
  - Highlights stay white, and memory is one atlas instead of ten.
  - Download fell from 2.9 to 1.7 MB on desktop and from 1.07 to 0.88 MB on phones.
- **Cost:** mean frame time is unchanged; p95 is +0.25 ms and p99 +0.9 ms, all from the tint pass.
- **Choosing a splash:** by juice, cut power, slow motion and how many cuts land at once, never the same one twice in a row.
  - Fans are turned to the stroke.
  - Splashes play on the game's timescale, so slow motion slows them.
  - Splash count stays capped, and crowds are thinned (after the third cut in the same instant, each splash is smaller and fainter).
- **Replays must repeat:** seed the dice by cut order, juice and power, not by screen position.
- **Tone it down by eye before shipping:**
  - Coconut milk drawn twice came out as opaque white sheets over the board. It is now drawn once at 78% opacity and 15% smaller.
  - The wall stains were much louder than before. They are now 17% smaller and about a third fainter (pale juices fainter still), with drips at 50% instead of 70%.
  - A slowed-down headless capture (6x CPU throttle) is the way to photograph splashes in flight.

## 4. Real cut faces on 3D-rendered fruit
The star fruit's cut halves were flat glowing stars. The fix:
- One generated cut-face picture ($0.16) was warped onto the exact outline of the Blender model's cut cap.
- It was rendered as the cap material with the same model, camera and lights.
- All 104 frames were re-rendered into the existing sheets.
- **Keep the sheet layout byte-compatible:** same frames, clips and bounding box, so only the pictures change and the frame cost and GPU memory stay the same. The fruit meta changed only in its byte counts; the sheet added 54 KB.
- **Check that the re-rendered whole-fruit frames match the shipped ones:** identical alpha, mean RGB difference 2.6/255.

## 5. Sound effects that don't sound synthetic
Owner: "The sound effects are bad and need to be redone sound muffled and do synthetic especially the multipler hits".

- **Why they were muffled:** the old generated takes were 24 kHz, with nothing above about 12 kHz, and a saturation exciter faked the top end.
- **The fix:** regenerate every effect from recordings of real sources at 44.1 kHz.
  - The multiplier hit is a taiko, a bronze bell and a crash cymbal layered in time.
  - Sets the game never played were deleted.
- **Check it with numbers:**
  - energy above 12 kHz is non-zero (slice 1.9%, bomb tick 4.1%);
  - peaks sit around -1.3 to -1.8 dBFS;
  - every listed file exists.
- **Then listen,** because numbers can't tell whether it sounds good.
- **Cost:** about $1-3 for 94 files (1.7 MB).

## 6. Small things owners remove
- A diagonal sheen that swept part of the board as each wave landed: "its stupid and doesnt cover the screen". Don't sweep a highlight over part of the play area.
- Side meters (wave track, bomb-chance gauge) on the left during the bonus: removed on request.
  - Before deleting markup, check that every script touching it returns early when the element is missing (`if (!el) return`). Here they did, so only the HTML had to go.

## 7. Process: several Claude sessions, one checkout, a usage limit
- **Running workers in parallel:**
  - Sound, splash art and toss/pace ran in parallel sessions against one working tree.
  - Reserve files by message ("I'm taking the splash and stain code in fxkit.js; don't edit it"), and have each worker report its exact file list when done. That made the combined commit easy to check.
  - Give each worker its own mock port and its own isolated copy for A/B tests. A peer reused one test copy and clobbered it. The live tree also carried a peer's half-done code that threw errors, which were not the tester's.
- **When the usage limit hits:**
  - A background agent died mid-port with an HTTP 429 (5-hour limit). Its work stayed in the tree.
  - After the reset, resume it with SendMessage rather than starting a new agent; it continues with its context.
  - One Blender pass cost an agent about 360k tokens.
  - Owner rule: at 98% plan usage, commit and push the work in progress so nothing is lost. Check usage at each milestone.
- **Measuring speed on a loaded machine:** wall-clock A/B gave p95 509 vs 525 ms, too noisy to call. Thread CPU per frame from a trace (main thread 2.42 -> 1.68 ms) gave a clear answer.

## 8. QA harness traps (headless replay of a real book)
- **Error capture:** hook `error`, `unhandledrejection` and `console.error` before the page runs. Probe the end state (timescale back to 1, camera zoom 1, not playing): that catches slow motion left stuck after a Skip.
- **Skip mid-animation:** a skip that fires only on probe or shot ticks needs a small `--every`, or it lands late.
- **Timing the shots:** shot times are wall-clock. A slowed or lengthened round ends at a different time, and shots landed on the end screen. Find the moment with a probe first.
- **Shared files:** fetching code from a working tree that a peer is editing can 404 or throw. Test on your own copy.
