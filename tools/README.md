# tools

Python standard library unless noted. They drive a local headless Chrome over the DevTools protocol, so nothing
leaves the machine except what you point them at (your mock RGS, and engine.io for the upload).

## memprobe/ - measure a slot front end the way an iPhone sees it
The model, what each number means and how to drive it are in [memprobe/README.md](memprobe/README.md); the causes and
the fix are in the `slot-ios-webkit-memory` skill. `instr.js` (injected before the page) and `webkit_model.js` (one
sample of the layer census, no game names) also work from any CDP or Playwright driver of your own.

Needs the game's mock RGS running (it also serves the front end) and Chrome at the default Windows path
(`tools/cdp.py: CHROME`). Pillow for `memlib.py` (picture sizes).

```
set SLOT_MOCK=http://localhost:8755
set SLOT_FRONTEND=C:\path\to\game\frontend
python tools\memprobe\lag.py out.json --throttle 4 --profile      # frame times per scenario + top CPU functions
python tools\memprobe\iosprobe3.py out.json --boot                # WebKit memory model through a boot
python tools\memprobe\iosprobe3.py out.json --mode base --event 94  # ... through a replayed round
python tools\memprobe\iosprobe3.py out.json --boot --extra "&mobile=0"   # the desktop path on the same build (A/B)
python tools\memprobe\who.py                                      # who owns the canvases and WebGL textures
python tools\memprobe\loadtime.py --mbps 20 [--desktop] [--page index_before.html] [--extra "&sheetworker=0"]
python tools\memprobe\reqs.py http://localhost:8755 premium 52    # requests per round by folder (request storms)
python tools\memprobe\soak.py http://localhost:8755 12 3          # which renderer allocator grows with play
```
- Each tool's Chrome gets a debug port from the OS (`cdp.launch_chrome`), so several can run at once.
- `memlib.Browser.tap(sel)` is a real touch with an `elementFromPoint` check. Use it, not `.click()`, for phone
  controls.

- `lag.py` scenario book ids (pops 844, cork 1, big win 94, bonus 8) are Tipsy Harvest's / Voodoo on Bourbon's 5x5
  books: pick your own for another game.
- They assume the shared slot skeleton: `playRound(mode)`, `state`, a `.fhit` "click to play" features screen,
  `#intro` for the studio ident, `RGS.state`. Adapt `enter_game` in `memlib.py` for a different game.
- `loadtime.py`: a fetch made inside a Web Worker escapes the network throttle and the resource log - give the game a
  switch to fetch on the main thread while measuring.
- `wkprobe.py` plays a replay in real WebKit (Playwright's Windows build). Throwaway venv:
  `uv venv X && uv pip install --python X playwright psutil && set PLAYWRIGHT_BROWSERS_PATH=Y && X\Scripts\python -m playwright install webkit`.

## qa_shots.py - photograph the game while it moves
An agent's embedded browser pane often reports `document.hidden`: animations are frozen in its screenshots and the game
fast-forwards its holds. This starts a headless Chrome of its own (`cdp.py`) and takes a burst of shots through the
moment, so you see the middle of a drop, not its end.

```
set SLOT_MOCK=http://localhost:8755
python tools\qa_shots.py OUT scene                 # the game at rest
python tools\qa_shots.py OUT replay:base:369       # a real book, a shot every .6 s for 15 s
python tools\qa_shots.py OUT js:fake_event.js 390x844   # run a snippet, then 7 shots over 2.6 s
```

It prints the page's uncaught errors. Look at the pictures too: a clean console has passed a visibly broken effect.

## empty_glyphs.py - does this font really draw what it lists?
Free display fonts often list characters without a drawing. The browser then shows nothing and does not fall back to the next font. Prints the empty ones and a `unicode-range` of the rest; `--need "0123$,.£%"` exits 1 when one is missing. Needs fontTools (brotli for .woff2).

## popout_probe.js - Engine's window sizes, headless, with numbers for what is cut off (Node + Playwright)
Engine's Popout S (400x225) and Popout L (800x450) are a small iframe on a desktop page, so this uses plain desktop
viewports. A phone emulation (including the Claude browser pane's `resize_window` below 768 px wide) puts the game in
its phone tier instead. It runs the loading screen, the intro cards and the bonus-buy panel through eight sizes. The
bonus panel is checked at the first bet, the top bet and with a card armed. The JSON report lists, for each:
- what is cut off or overlapping (a card part outside its card, a card over the bar, the title or the button);
- the panel's scale;
- the px the words are read at.

```
set PLAYWRIGHT=C:\path\to\node_modules\playwright
node tools\popout_probe.js OUT http://localhost:8866 popS,popL > report.json
```

- `SEL` at the top holds Shark Drift's selectors (the Screamware-derived skeleton). Sister games name their bonus cards
  differently: check `SEL` first.
- The currency comes from the mock's session suffix (`@CNY` by default, for long figures; `PROBE_CUR=XSC` or the
  `popS_social` size for social mode).
- 2-4 px of "foot overflow" on an armed card is its breathing CONFIRM key: `scrollWidth` counts transformed overflow.

## engine_upload/github_upload_tab.js - Engine uploads from a pushed commit (Route A, the normal one)
Runs inside the logged-in `studio.engine.io/teams/<team>/games/<slug>/files` tab: reads the commit from public GitHub,
MD5-diffs every file against the scratch listing, uploads what differs and verifies it. Set `CFG.team/game/repo/commit`
and `partsToDo`, dry-run first. Steps, stale-file deletion, publish and lobby art: the `stake-engine-publish` skill.

### engine_upload/bundle_sha.py - is every file on Engine the commit's?
One fingerprint over the whole bundle from git, and the snippet that works out the same number from Engine's listing in the logged-in tab. Downloads nothing, answers yes or no.

```
python tools\engine_upload\bundle_sha.py C:\path\to\game <commit> front=frontend/ --since <last published commit>    # the list for CFG.only
python tools\engine_upload\bundle_sha.py C:\path\to\game <commit> front=frontend/ --team TEAM --game SLUG            # fingerprint and snippet
```

## money_check.py - is every amount on the screen the true one?
Reads the balance, WIN, board figures, win screen and bonus counter on every frame of a real round and compares them with the book in exact decimals: balance 2 decimals, wins up to 4, never cut on the way. Ends with 1 when one is wrong.

```
set SLOT_MOCK=http://localhost:8901
python tools\money_check.py format                         # 24 currencies x every bet level x 40 payouts
python tools\money_check.py replay:base:2209:10000          # a book at a one-cent bet; add :JPY for another currency
python tools\money_check.py live:10000:4 --mobile --social
```
`FIGURES` at the top names each place the game writes money: set it for your game first. A figure that is not listed is not checked.

## private_words.py - before pushing a public repo
Looks inside every file version a push would publish, not only the last one, for this computer's user folder name and any `--word` you add, in plain text, UTF-16 and the compressed notes of PNGs. Prints file names, never the
words; ends with 1 when it finds something.

```
python tools\private_words.py origin/main..HEAD
python tools\private_words.py --files art\*.png --fix-png      # takes the notes out, pixels stay byte for byte
```

It found 39 rendered pictures whose "File" note held the full path of the Blender file, after a search through the text files had come up empty.

## stake_upload.py - Engine uploads from disk (Route B: unpushed work, math books too big for GitHub)
See the `stake-engine-publish` skill. Set `STAKE_TEAM`, `STAKE_GAME`, `STAKE_FRONT`, `STAKE_MATH`. It never sees your
login: the presigned URLs are minted in your logged-in dashboard tab. Claude in Chrome won't hand a presigned URL back
out of the tab. For a few small files, use the skill's Route C instead: the tab uploads the file itself, from a file
input.

## frametrace/ - what stops the picture, by name
Traces of the same moment in two builds, the graphics programs each had to build and which paint asked for them, what every thread did in a gap, the page's own CPU time, and a server that puts builds side by side on a slow line.
See [frametrace/README.md](frametrace/README.md); how to read the results: `slot-frontend-performance`.

## art_guard.py - was a drawing changed that should not be?
For an owner who says "don't modify the art". Fails when a picture that shipped before the rework is changed, renamed or deleted, or an added one has no row `| path | source drawing | what was done |` in the logs.

```
python tools\art_guard.py rework/worlds --base <commit before the rework> --repo C:\path\to\game
```

## engine_upload/disk_pack.py + disk_upload_tab.js - a whole build from a local commit (Route D)
For a repo that is private or must not be pushed. The first packs what Engine still needs into parts under 9 MB, the second checks and uploads them from the logged-in tab. `--folder` takes a finished build that is not in git. Steps: the `stake-engine-publish` skill.

## cdp.py leftovers - test browsers' folders in Temp
`python tools\cdp.py leftovers` lists the profile folders no Chrome has open, with size and age; `--delete` removes those older than an hour. Chrome started by `cdp.py` ends with its script on Windows, also when that is killed; the folder it used stays.

## cdp.slot() - n browsers for the whole PC
`cdp.slot("chrome", 2)` before you open a browser, `cdp.slot("blender", 1)` before a render: agents and other sessions wait their turn by themselves. A place left by a process that died is taken over.
