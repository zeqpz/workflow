# High Peaks: the iPhone 12 reload and crash (Engine live test, 2026-11-30): fixed in front v15

Repo `zeqpz/skiiresort`, commit 5670905. Published as front v15 on 2026-12-01, awaiting the reviewer's re-test.
Reviewer's words, on front v14: "on an iPhone 12 the game page refreshed on its own and then crashed".

## Cause
High Peaks was forked from Falcos **before** Falcos got its phone tier. `window.MOBILE` was read in three places and
**never set**, so a phone ran the whole desktop scene:
- the layered mountain with its will-change layers;
- the weather canvas;
- the yeti's WebGL rig;
- a 3D-tilted stage (its `perspective` alone made a 48 MB layer);
- every symbol's idle, win and exit clip;
- five music cues, all decoded.

That came to about five times what the sister games that pass on the same iPhone hold.

**Lesson for any fork:** grep the flag. Reads of `window.MOBILE` mean nothing if nothing sets it. Check
`document.documentElement.classList.contains('mob')` in the phone profile before measuring anything.

## Numbers
### WebKit memory model
Measured with `tools/memprobe` (`tools/highpeaks/qa/phone_mem.py` in the game repo): headless Chrome made up as an
iPhone 12, with a 390x664 window on a 390x844 screen at 3x, touch and Safari's UA. One session on fixed books: spins, a
big win, the Bonus panel, all five bought modes and a jackpot round.

| | v14 | v15 |
|---|---|---|
| held at rest on the board | 337 MB + 102 MB decoded sound | 69 + 21 |
| held at rest after each step | 367-403 | 67-72 (95 with the Bonus panel open) |
| worst moment of the session | 526 (658 with sound) | 112 (133) |
| composited layers, worst | 299 | 39 |
| Chrome's own total, renderer + GPU OS private bytes, worst | 1563 | 898 |

### The harness the sister games were calibrated in
This is Falcos `tools/falcos/qa/mem_trace.js`: Playwright Chromium, renderer + GPU private bytes. **This is the budget
yardstick.** Power Outage passes on Engine's iPhone 12 at these numbers.

| | v14 | v15 (3 runs) | Power Outage (passes) | Falcos (fixed) |
|---|---|---|---|---|
| board | 522 | 288 / 279 / 291 | ~298 | 292 |
| Bonus panel open | 600 | 301 / 316 / 304 | ~309 | 304 |
| bonus, peak | 769 | 411 / 414 / 405 | ~397 | 384 |

Run-to-run spread is about ±10 MB, because the harness spins at random. Run it from the Falcos repo with Playwright at
`ClaudeRoblox/.tools/pw/node_modules/playwright` and `BUY=3 BUYSEL="#bonusWrap .bcbtn"` for a game whose buy panel
uses those selectors.

## What the phone tier does (a DOM/CSS + canvas game; desktop byte-identical)
- **Scene:** its one still plate plus three still corner pieces. `layers.js` builds nothing else. `skyfx.js`,
  `scenefx.js`, `charrig.js` and `yeti.js` are written into the page with `document.write` on desktop only, so a phone
  never fetches or parses them.
- **Motion:**
  - no 3D lean, camera moves, board pop, thud or lean-in, and nothing animating at idle;
  - no filters, backdrop blurs or blend modes;
  - the banner, bar, rail, menus and opening screens cut instead of animating as whole-screen layers.
- **Symbols:** no idle clips. Every win and exit clip is held at 60% size, which took textures from 87 to 25 MB. All 36
  are held, and every clip played (208/208 win, 445/445 exit).
- **Sound:**
  - music streams through ONE `<audio>` element and is never decoded: a short fade instead of a cross-fade, looping by
    a seek;
  - the 222 effects are mono at 32 kHz, decoded one at a time by a pump;
  - decoded sound went from 102 to 21 MB.
- **Canvases:**
  - no burst kits cut ahead;
  - the burst canvas is made lazily, at screen density, and freed (`width = 0`) between bursts;
  - the tile canvas is capped at 2x DPR;
  - the 39 MB win-burst sprite sheet is never fetched.
- **Pictures:**
  - fully transparent "sign patch" overlays (a Falcos leftover, 5.8 MB decoded each) are not drawn;
  - big preloaded pictures are released once the game is in;
  - **the numerals and win lettering stay held** (see the request-storm trap below).

## Traps found (each one cost a run)
1. **An animation the phone tier switches off never fires `animationend`.**
   - What happened: `hudBack()` added `.back` (which carries `pointer-events: none`) and waited for `animationend` to
     remove it. `html.mob .bottom.back { animation: none !important }` meant it never ended, so after the first win
     screen the whole bar stopped taking touches.
   - Why tests missed it: every `.click()` test passed. Only a real touch (`Input.dispatchTouchEvent`), or
     `elementFromPoint`, sees it.
   - Fix: every `animationend`/`transitionend` waiter needs a phone path, or a timeout.
   - **Falcos has the same code and likely the same live bug** (read from the code, not reproduced there).
2. **An on-demand clip queue that evicts by "least used" evicts the clip that just arrived.**
   - What happened: Falcos 88fb532 holds 8 clips. A new one arrives with `used = 0`, sorts first and is released, so
     after the first 8 nothing new animates, and every request re-fetches and re-uploads.
   - Reproduced in High Peaks: 59 of 134 win clips played.
   - Fix: hold them all at 60% size (about +14 MB) instead.
3. **Release preloaded pictures, and a counter becomes a request storm.**
   - What happened: with `heldPics.length = 0` on phones (Falcos 24d9831), every counting digit is a fresh `<img>`.
     That made about 820 requests for `assets/num/*.webp` in one bonus wherever answers aren't cacheable (v14 made 21,
     v15 makes 28).
   - Fix: keep the numerals and lettering held.
   - `tools/memprobe/reqs.py` counts requests per round by folder.
4. **Two CDP tools started at once picked the same random debug port**, and one drove the other's Chrome. This is fixed
   in `tools/cdp.py` (`launch_chrome`, port 0 read back from `DevToolsActivePort`).
5. **The local mock answers no Range requests.** Safari needs them for `<audio>`, so streamed music from the mock may be
   silent on a real iPhone. That is the mock, not the game: Engine's CDN must answer ranges, and Falcos relies on the
   same.

## Checks run on the final build
- **Touch play** (`tools/highpeaks/qa/phone_play.py`): the game played by touch in portrait (68 checks) and landscape.
  It covered spin, big win, Bonus panel, all five modes bought and played to the end, music cue changes, clips and
  errors.
- **Desktop A/B against v14:** the same scripts in the same order, the same layers, weather canvas, yeti, 72 clip
  sheets, 222 effects at 48 kHz stereo and 88 MB of textures.
- **`social_check.py`:** clean.
- **`gc_wallet_check.py`:** PASS.

## Not verified
- No real iPhone was used: headless Chrome has no jetsam and its own layer rules, so the model is a lower bound.
- Nobody has listened to the streamed music or the mono effects.
- Desktop still draws the transparent 2560x1440 `signpatch_*.webp` (14.7 MB decoded): a free cut, left alone because
  the brief was "desktop exactly as it is".
