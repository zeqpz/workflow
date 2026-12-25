---
name: slot-painted-detail
description: Give a slot's art real detail without buying new pictures, and make its layers stop colliding - why art reads as "pixelated" or "script made" (palette snapping, hard masks, code-drawn flat fills), going back to the untouched masters, a painter for form, material, contact and line, towns modelled in Blender and inked, symbols lit in the rig by normal and material maps, live light split from a lit and a dark master, layering and spacing rules with numbers, the score and checks. Use when an owner or reviewer says the art lacks detail, looks pixelated, flat or script made, objects overlap or the layering makes no sense, or when a background, frame, sign or symbol set must be raised to a painted look.
---

# Painted detail, and layers that make sense

Learned on Broadway on Nashville (zeqpz/broadway, 2026-12-24: a bar, two rooftops, 13 symbols, frames and menus in one night, no art bought). Code is
public there: `tools/broadway/v5/`. The owner's words: "everything is lacking detail and looks to pixelated obviously script made", "make sure nothing
overlapping and the layering all makes sense". Numbers and rejected takes: `research/broadway_rework_2026-12.md`.

## 1. Find out why it looks script made, before painting anything
Put the shipped picture beside its source at 1:1. It is nearly always one of these:

| What you see | Cause | Cure |
|---|---|---|
| stair-stepped edges, flat patches, no grain | a pass that snapped a painting to a few inks with thresholded masks | throw the pass away, go back to the untouched master |
| even wobbling outline, one hard shadow step on everything | scenery drawn in code as flat fills | cut the real thing out of an old painting, or model and render it |
| blur where detail should be | "out of focus" people, props, clouds | sharp, held darker, with a lit edge |
| blocks in soft areas | a square-window Kuwahara or a small height grid blown up | round windows, true Gaussians |
| even speckle, scratches all over | noise laid over everything | few marks, each with a cause |

**Sharpening a flat drawing does not help** (scored 4 of 10: sharper flat colour is still flat colour). Look for masters first: paid paintings in the repo's
source folder usually hold far more than what ships.

## 2. What every visible object needs
1. **Form**: soft gradients that follow its shape; no area over about 60 px (of a 4K plate) in one flat colour.
2. **Material**: wood has grain, knots, worn edges; brass and chrome a sharp highlight, a dark core, a reflected edge; glass a rim you see through; brick
   differs brick by brick; skin is warm in the light and cooler in the shade.
3. **Contact**: a soft dark where it stands, hangs or leans. Nothing floats.
4. **Light with a source**: warm pools under bulbs, neon on what stands beside it, reflections in a polished floor. All shaded sides agree.
5. **Line**: dark, warm, heavier outside and away from the light, thinner inside, coloured where light falls on it, anti-aliased.
6. **Small stories**: scratch, sticker, stain, screw. Few, each with a cause.

Quiet beside and behind the board: darker, calmer, less contrast. The board always wins.

## 3. Ways to make it, cheapest first
- **Cut from an old painting.** Trace a little outside the ink, then walk inward until the ink line is met: the cut runs down the outside of the line. Drop the
  painted sky, make holes between posts, then relight: find every painted lamp by its colour and let it light what is round it.
- **A painter over existing drawings** (`v5/paint.py`). Every fill becomes a height (a sum of blurs, so no ridge down the middle), a fill inside a shape is
  paint ON that shape, a material is picked by colour, then key, bounce, rim, contact and line. Old placement and animation stay; only the look changes.
- **Relief for flat things** (frames, signs, counters; `v5/frame/relief.py`). Seen straight on, a height per pixel says it all: bevels, screws, shadows from one piece
  on the next, metal reflections. No Blender, no waiting. The line comes from part numbers and a distance field, so it is smooth at any size.
- **Model and ink for depth** (streets, roofs, bridges; `v5/roof/town.py`, `town_ink.py`). Simple houses with painted fronts (colour and lit windows apart, every window its own),
  Cycles, plus passes for object number, depth and normal. The ink is drawn from those passes; haze grows with depth. A code-drawn skyline scored 5, this 9.
- **Symbols: paint the surface, let the rig light it.** Per symbol a painted colour map, a normal map from the painter's heights and a map of metal / gloss / how much shade it
  takes. The rig's material turns light and reflections with the bones. Light painted into the colour scored 6: it goes along when the bull bucks.
  Metals look up one small picture of a room by the direction they face, so a glint stays where the lamp is.
- **Live light out of two masters.** Have the same picture lit and with its lights out, aligned to the pixel. Lit minus dark, split among its sources (each sign,
  groups of bulbs), gives the layers the page may breathe; plate plus all layers at rest must give the lit painting back. Move a sign: cut its layer again.
- Buying pictures comes last, priced first, with the owner's yes (`slot-generated-art`).

Keep outlines, boxes, frame counts and file names: then the page needs no change and old and new compare one to one.

## 4. Layering rules (check them on every screenshot)
- **Clear or clearly.** Two things stand apart with a gap one can see (24 px at 4K), or one covers at least a fifth of the other, darker-edged, with a contact shadow. Edges
  never just touch and never run along each other.
- Nothing long and thin (stand, pole, wire) crosses the main feature of another object. Nothing readable, no word and no face, sits behind something.
- Nothing is cut by the frame, sign, bar or a button unless it plainly goes on behind it. A sign or lamp is whole in sight or gone.
- One depth order: sky, far, near, room, people, frame, sign, HUD. A light belongs to its own depth: a light canvas screened over people makes them see-through.
- **Write down where the fixed things are first**: frame, bar, sign, buttons, counter as x, y, w, h in the plate's px, for 16:9, and what the screen's edge hides.
- **The cure for crowding is taking away.** On the rooftop a grill, buckets, par cans, a water tower, a second lamp, one sign and the crowd in front of the bar stools went. Half of the bar's
  twenty wall and floor stories went. It reads as MORE detailed afterwards.
- Things hang from things: chains go on up behind the frame (repeat a tile), light strings end on a post, cars run on the bridge's deck, a sign over the board stands on posts.
- Neon over neon does not read. One sign to a stretch of wall.
- A pane layer over a canvas: let the canvas end 12 px inside it, or a hairline shows at its edge.

## 5. Phones and small windows
- Photograph the finished scene for the phone without moving people, vehicles or half a firework: a still freezes them for good.
- Upright is its own composition, not a crop: two parts of the room side by side over one floor, joined at a post or curtain, one gain for all colours.
- Small windows need larger signs, not the same ones: at 400x225 the words must keep 3 real px from the figure and clear of the rim. Take the room from the chain above.

## 6. How to work and judge
- One object at a time: build, put it into the running game, photograph it, look at full size AND at a 1:1 crop. Two or three rounds each.
- Score 0-2: form and material | light and contact | line | layering | belongs with the paintings. Under 8 is redone. Symbols also: clear at 76 px, all of them told apart.
- If old and new side by side at 1200x675 do not differ clearly, it is not better.
- Rank through materials: high symbols carry three to five, low ones one or two.
- **Compare numerically where the eye tires**: first and last picture of a win, last of a landing, against the rest pose (mean difference under about 2 of 255; the bad ones were 7 to 10).
- Report honestly: what was judged on a sheet only, what never showed up in a photograph.

## 7. Price of detail (measured)
- Symbol sheets grew 6 to 10 %, engraving on one of them 17 to 35 %. First screen: desktop 12.37 -> 12.71 MB, phone 12.23 -> 12.41.
- Scenes went both ways: the bar's plate 981 -> 704 KB, the two rooftops together 2.8 -> 3.8 MB (fetched only when a bonus is won).
- Frame time did not rise (roof 0.62 -> 0.50 ms, big win 0.90 -> 0.77): fewer objects, same number of layers.
- WebP `method=5` packs our sheets about 45 times faster than `method=6` for 1.7 % more bytes. Use 6 never or last.
- A 4K painting pass in float32 takes 1 to 3 GB. Work in crops or half size and one scene at a time.

## 8. Before pushing
Blender writes the full path of the .blend, user folder and all, into every PNG. `python tools/private_words.py origin/main..HEAD` finds it, `--files ... --fix-png` takes it
out without touching a pixel. Set `scene.render.use_stamp_filename = False`.
