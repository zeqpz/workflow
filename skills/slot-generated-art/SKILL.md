---
name: slot-generated-art
description: Make generated slot art (OpenRouter, Gemini 3 Pro Image) that ships unstretched and does not read as AI - the size and aspect table, keying a flat magenta background, lengthening a banner or number plate by repeating its own middle, replacing a plate's sky without breaking the layers cut from it, a handwriting font traced from a generated sheet, and the style calls owners made (one art family across a win ladder, plain poster art for buy cards). Use when generating or installing backgrounds, frames, banners, win splashes, number plates, menu cards, paper or lettering for a slot.
---

# Generated slot art that ships

Learned on Slay Ride (zeqpz/slayride, 2026-12-17, ~$14 of images). The working code is public in that repo:
`tools/slayride/orgen.py` (jobs), `install_win_art.py` (keying, lengthening, papers), `install_boxes.py` (banner),
`sky_normal.py` (sky swap with registration), `hand_font.py` (handwriting font), `install_wood_frames.py` (frames).

**No budget, or the art "lacks detail"?** First see whether a later pass flattened paintings you already own: `slot-painted-detail`.

## Rule 0: never stretch
Owners notice a stretched picture at once ("we should never stretch the resolution of the image or sizing").
- Generate each picture at the shape it is shown at, then only key, crop, pad with transparency and scale DOWN by one
  factor for both axes. Never set `background-size: 100% 100%` or a border-image on generated art. Show it with
  `contain` and give its box the picture's own `aspect-ratio`.
- A frame's opening is drawn to the board's glass shape, so the board's box takes the picture's shape. The old frames
  were pulled from 1536x1024 to 1978x1855, then ~11% wider again by the box.
- When one picture must fit several shapes (a number plate under 1-digit and 9-digit figures), make a few lengths
  (below) and let the page pick the nearest by the measured aspect (`numPlate()` in Slay Ride's index.html).

## Generating (OpenRouter -> google/gemini-3-pro-image)
- **Output sizes:**

  | Res | 21:9 | 16:9 | 3:2 | 1:1 | 4:5 |
  |---|---|---|---|---|---|
  | 2K | 3168x1344 | 2752x1536 | 2528x1696 | 2048x2048 | 1856x2304 |
  | 4K | | 5504x3072 | | | |

  Cost: ~$0.14 per 2K image, ~$0.245 per 4K image.
- Keep the key in a file only the tools read, never in a prompt, a log or the repo. Strip local paths from provenance
  logs before committing: refs were logged as absolute temp and AppData paths.
- No transparency: ask for "a flat, even, pure magenta #FF00FF background, no shadow or glow on the magenta".
- A reference image holds a style far better than words. "Redraw the reference's splash, EXACTLY the same style and
  colours, but reshaped to 3:2" gave a matching rounder copy in one try.
- A safety refusal is final: never reword a prompt to get past it.
- **Say the price before you spend, and the running total while you do.** "How did u use all the credits ???" came after a day of spending nobody had announced. `GET /api/v1/credits` says what is left. A logo cost four takes, $0.29.
- HTTP 402 is an empty balance, 401 a dead key. Neither is worth a retry: carry on with what can be made from the art you have, and tell the owner.
- Count fingers, straps, buttons and lamps on every output, and check which hand it is, before cutting it up.
- Edit the KEPT picture for its variants (moving things out, all lights off, ground redrawn round the feet) instead of asking for a new one: the
  edits line up with it, and the difference between the two is your mask.
- Ask for the frame of a world at 87 % size when it must land on an existing opening: it leaves room for horns and icicles instead of cutting them.
- Check every output before installing it. Bad outputs seen:
  - two overlapping sheets of paper for "one sheet": say "ONE single, whole sheet - not two, no pieces sticking out";
  - a pink cast from the magenta: say "evenly cream all over, no coloured light on it";
  - painted rain or snow streaks in a sky that must animate: ask for none, the page draws the weather.

## Keying the magenta
- Read the key colour off the picture's own border (median of the 8 px edge rows). The "pure magenta" came back
  anywhere from (253,2,249) to a lighter (241,55,223).
- Alpha from the distance to that colour (ramp ~38 -> 120 in RGB distance). Un-premultiply the edge pixels:
  `fg = (a - (1 - al) * bg) / al`.
- Fill holes inside the drawing (a purple centre can sit close to magenta), but only enclosed gaps that are mostly
  NOT key-coloured. Leave a gap that touches the picture's edge, or whose mean distance from the key is under ~60,
  keyed. Slime drips reaching the edge split the background into pockets, and a plain flood-fill from the corner
  turned them into a solid magenta box.
- Drop specks (components under ~0.2% of the biggest one), trim to the alpha box plus a few px, and scale down evenly.

## Lengthening a banner or plate by its own middle
To make a sign longer without stretching:
- Search for the run `[st, st+L)` of its middle whose two ends look most alike (mean absolute difference of the
  overlap columns).
- Repeat that run m times with cross-faded joins (overlap 8-40 px). The total width
  `W + m*L - sum(overlaps) = target` sets the overlaps exactly.
- Keep both drawn ends as they are.

Slay Ride's banner: one run repeated 6 more times, join cost 8 on 0-255, no visible seams. The number plate (drawn
at 2.36:1) was made at 3.3, 4.3 and 5.6 wide this way.

## Swapping a plate's sky without breaking its cut layers
Layers (roof, trees, lights) are often cut from the plate itself, so a fully redrawn plate no longer lines them up.
- Ask Gemini (4K, the plate as the reference) for the same picture with a new sky.
- Scale the result evenly to the plate's width. Register it with ORB features on the foreground (6000 features)
  -> `estimateAffinePartial2D` with RANSAC -> `warpAffine`. This gave scale 1.0000, shift (-0.1, 8.9) px, 1339 of
  1500 matches.
- Composite only the sky mask (dilated 5x5, Gaussian blur 1.6) over the original. Every other pixel stays the
  plate's own.
- The mask needs care:
  - hue/saturation ranges for the old sky;
  - keep the components seeded where the sky is;
  - fill small holes;
  - also take small sky-coloured bits seen between branches (centroid in the upper middle).
- Drifting cloud sprites cut from the old sky keep its colour on their rims. Recolour them by luminance (dark rims
  to ink, light to the new sky's tint) rather than regenerating them.
- Bonus plates that have no cut layers can simply be the new drawing, cover-cropped evenly.

## Lettering and handwriting
- **Handwriting font from a generated sheet** (`hand_font.py`):
  - **Sheets:** generate one sheet of capitals and digits and one of lowercase and punctuation, in fixed rows.
  - **Finding the glyphs:** blur, threshold, find connected marks. Group marks into rows by their centre-y gaps
    (row profiles merge rows that have descenders), then into characters by centre-x gaps.
  - **Baseline:** the median bottom of each row's non-descender glyphs. A row of punctuation only (`.,!?`) needs
    the colon allowed, or its baseline comes out NaN.
  - **Tracing:** trace with `findContours` RETR_CCOMP at 2x, `approxPolyDP` ~1.6, outer contours clockwise.
  - **Building:** build with fontTools `FontBuilder`, scaled to cap height and x-height.
  - **Quotes:** a drawn `'` is an opening mark. Add a half-turned `.close` copy, and map typed `'` and `"` and
    U+2019/201D to the closing form, U+2018/201C to the opening one.
  - **Output:** WOFF, since brotli is not installed for WOFF2: 80 glyphs, 9 KB.
- **Fitting text to a drawn sheet:** measure the plain writing area (low saturation, bright, inside the torn edge) and
  set it as insets. Flow the text round a corner decoration with a float of its size. A list item next to a float
  needs `display: flow-root`, or its absolutely placed number lands under the holly. Fit the size by halving
  (`scrollHeight <= clientHeight`). Its floor must reach ~4-5 px, or the 400x225 pop-out cuts the list.
- Lettering images that load late grow a column after it was fitted. Re-fit on a `ResizeObserver` of the column. A
  `scale` fit never changes the column's own size, so this cannot loop.

- **"Make it look handwritten" may mean the font you have.** A script font was sent back: "use this font ... we already have it and then edit it to look like it blends with the paper". Ink the game's own letters:
  - Bake each letter once as brush ink (rough edge, dry strokes, the paper showing through, three versions of every digit) in its final colours. No live mask on anything that moves or counts. 260 KB for four sheets. Script: `tools/ink_letters.py` in zeqpz/gojojuic.
  - Lay the pieces over the live text and make the text transparent: it keeps the width and a screen reader still reads it. A sign the sheets lack shows as live text in the ink's colour.
  - Choose the digit's version, tilt and offset by its PLACE, so nothing shakes while a figure counts.
  - Small print and headings stay live text under a tile of ink grain. A CSS mask clips to the element's box: put padding round a heading whose underline hangs out.
- **Free display fonts have empty letters.** One listed 655 characters and drew 149; pound, yen, percent and dashes came out as nothing, and no fallback started, because the font claims to have them. `python tools/empty_glyphs.py FONT --need "0123456789$,.£€¥%"` (this
  repo) lists them and prints the `unicode-range` for `@font-face`, so the next font fills the gaps. Test every currency.

## Style calls owners made
- **A win ladder is one family.** Per-tier splashes in each lettering's colours (BIG red, MEGA gold, EPIC purple and
  lime) read as "way too random ... don't even match". The owner wanted every tier on TOTAL WIN's ice: "get rid of
  the color idea make them all have the same color / background". Keep the lettering, keep one splash, and give a
  two-line title a rounder copy of the same splash.
- **The headline never overlaps the figure.** Put it wholly above the figure. A tall splash moves the figure down
  rather than leaving the screen.
- **Buy-menu cards "look too much like AI".** Redraw them plain: flat colours, bold even outlines, one subject on a
  flat ground with a few flakes, like a screen print, no glossy over-detail. Keep the titles.
- **Owners notice where a picture stops.** One sky per scene, with no stacked or split backgrounds. Ring or spiral skies
  were called "weird and obnoxious": use a normal sky and animate it with weather.
- **Every background moves:** live weather (snow bands, wind streaks drawn as pre-smeared dashes), and intro screens
  laid over the live scene rather than a still picture.

## A new name late in the game (Slay Ride -> Holly Haze, 2026-12-24)
- **Order**: the owner picks from four names that seem free; then the logo; then every place that says it.
- **Places**: page title, logo picture and its alt text, the sign in the scene, rules, the loading screen, the replay card, Engine's Settings > Game name, the 3:4 tile. Folder, repo, slug, code names and storage keys stay as they are.
  Search the built page for the old name at the end, in every spelling.
- **One line beats two** on a wide sign: the letters are as tall as the stacked ones' and nothing covers them.
- **Letters made of things** (a wreath as an O) come back too dark to read as letters. Lift them until the word reads at 400x225.
- **The new logo has another shape** (1200x447 for 1200x400). Look at every place it sits, the smallest phone first: a card at 320x568 lost its last line to it.

## Installing and QA
- **Locked files on Windows:** a file the local server is serving can refuse a write (Errno 22). Write
  `path + ".tmp"`, then `os.replace` with a few retries. The same goes for a big `index.html` edited by script.
- **Pictures carry notes.** Blender writes the .blend's full path, user folder and all, into each PNG; other tools log prompts and paths. Before a push:
  `python tools/private_words.py origin/main..HEAD` (this repo); `--files ... --fix-png` cleans without touching a pixel.
- **Check every size the reviewers use:** 1200x675, 400x225 and a 375x812 phone, with the late-load queue finished
  (see stake-approval-checklist). A missing glacier letter or blank paper in a capture was the queue, not the art.
- **Lettering in an image hides its text:** a picture's alt text never shows, so a missing image looks like missing
  letters ("SPINS O FI E SS"). Grep the page for every `assets/...` path and check each file exists after renames.
  A stylesheet fallback still named a deleted splash and logged a 404.

## When the owner says "don't modify the art" (Mr. & Mrs. Claus, 2026-12-22)
"dont modify art and replace it with script art" came after four streams had recoloured and painted. Ask before the first stream starts: may drawings be changed, may new ones be made, by what means, is there credit?
- **What you may do with a drawing you must not change**: place, scale, crop, mask, cut out along its ink, take apart into layers, mirror, light with a soft layer in the page, animate. That was enough for frames, signs, win lettering taken apart into letters, labels, a present's lid, falling sweets.
- **Hold the rule with a script**: `tools/art_guard.py BRANCH --base COMMIT` fails when a shipped picture changed or an added one has no row "path | source drawing | what was done".
- **Prove a cut**: lay the pieces back together and compare with the drawing, every pixel, before scaling.
- **Purple or magenta rims** beside black ink are left from the key colour the drawing was once cut out of. Take them out in the cutting tool, so the next cut has none either; look at every edge on dark *and* light ground at 2x.
- **Stretch only straight runs.** A card becomes a frame, a sign or a counter by scaling the straight pieces between corners and running snow on with its own next piece mirrored. Paper sheets and tags keep the drawing's own proportions.
- **Don't fake what is missing.** List it for the day there is credit: name, size, what it shows, what stands in for it now.
- **If new things are allowed**, they are for what the game does not have, never in place of a drawing: ink weight measured on the drawings, colours sampled from them, one shade, one light, judged side by side at 1x and 2x.
- **The service may refuse with credit left**: HTTP 402 because it sets a call's highest possible price aside first. Try one call, then stop and tell the owner.
