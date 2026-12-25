---
name: slot-pixel-art
description: Build a pixel-art slot that looks drawn and not generated - one pixel size on every window, scenery and characters made with code and Blender at native size (no art credit), one model lit for day, sunset and night, soft light and motion blur laid over hard pixels, one-byte palette sprites, new faces and acts on an existing character rig, pixel typefaces, a stepped or a smooth bet bar. Use when a slot's art is pixel art, when art must be made without paid image calls, or when a pixel game looks blurry, mixed in scale or "AI made".
---

# Pixel-art slots

From the Coconuts rework (2026-12-23/24): a 6x5 cluster game drawn at 480x270 (portrait 270x480), symbols 32 px in 36 px cells. No paid
image call was made in the whole rework. Scores and stories: `research/coconuts_rework_2026-12.md`.

## 1. One pixel size, everywhere
- **Every art pixel on screen has the same size.** The old scenery was scaled up 1.25-2x to cover the window while the character was not:
  coarse pixels behind fine ones, and the bar cropped away at 400x225. It reads as cheap at once.
- **Pin, don't scale.** Draw the scenery wider and taller than any window, in design px, and pin its pieces to the window's edges. A wider
  window shows more beach. The board's design frame sits in the middle.
- Scale art px to screen by one number for the whole canvas, nearest filtering, no anti-aliasing.
- No rotated pixels at rest. A turning thing is drawn in frames (24 for a full turn) and stepped. A rotation while it moves fast is fine.
- **The only soft things are light and speed.** Everything else is hard. That one rule decides most arguments.

## 2. Making the art with code
Procedural noise is not detail. Placed things are. What scored 9 of 10 was always a model or a drawing with a reason to be there.

| Need | How |
|---|---|
| Scenery (heads, bars, islands, frames) | Signed-distance models in numpy, one unit = one art px, rendered at native size to material + normal + depth + occlusion. Light that buffer in 3-4 stepped tones, then ink a 1 px outline |
| A small character (a monkey, 27 clips) | Blender model in parts on a skeleton, posed in Python (two-bone IK, springs for tail, ears, hat), drawn at native size without anti-aliasing; eyes and mouths as small hand-set stamps |
| Several lights | **One model, really lit three times.** A tint over the day's picture scored 4: "a colour shift, no light" |
| Old drawn art in a new light | Take every patch between two ink lines as a rounded body and light that; rim on the sun's side only. The drawn lines stay |
| Lettering, chips, coins, signs, milk | Draw with an oval pen along strokes, stepped light, a depth edge. Letters cut from a system font scored 4 |

- Put your crop beside a crop of the existing art and look: same line weight, same number of tones, same saturation.
- Design a mascot in several colours against every background first. Orange vanished in the sunset, white in the clouds; plum with a gold
  tail tip was clear in all three lights.
- Water: caustics from a jittered grid at about 13 % strength. Free random points meet and make white blobs. Smoke: a clump of spheres
  lit from below. Single balls read as planets.
- **Things in water**: cut the hull at the waterline, then a wet line, foam, a rippled reflection, a wake. Without the cut a boat floats
  above the sea, and the owner sees it.
- Cells: opaque and calm. See-through "glass" let clouds and foam run behind the symbols.

## 3. Sprites that cost almost nothing
- Write a **palette index per pixel** (one byte), and colour it in the shader from a tiny palette with one row per light. A page of
  1024 x 1560 held 27 clips and three outfits: 1.5 MB on the card, 230 KB to download. Three lights cost three palette rows.
- One atlas per world, loaded when that world is near. After a rework, look for what the old atlas still holds: ours kept 8.5 MB of
  replaced backdrops on the card. Repacked to 0.8 MB with the used pixels identical.
- Give each stream its own atlas file. Nobody rebuilds the shared one, so branches merge.

## 4. Soft light over hard pixels
- Light sources go into a container that is never drawn itself. Render it small, blur it twice (a hot near halo, a wide soft one), and add
  it over the finished picture at the screen's own density. Four tiny passes; nothing runs while no light is on. Phones: the wide one only.
- In it: a lamp, flame, ember, sun glint, hot multiplier. Never: a character, a panel, a word that must be read.
- Low enough that what is lit keeps its colour. A strong moon halo burnt the craters white; a third as strong and twice as wide was right.
- Light that has to sit BEHIND something is a baked soft sprite in the world.

## 5. Motion blur without a filter
- At load, bake 2-3 smears of each symbol (the picture averaged over 5, 11, 19 whole px along its path, premultiplied).
- Each frame, `length = speed x 16.7 ms x 0.5` (a 180 degree shutter); cross-fade the two nearest smears; sharp the frame it stops.
- Single big things (title letters) need no memory: n copies along the real path, weighted so they average exactly.
- Stretching the sprite along its speed scored 4: rubber, and mixed pixel sizes.
- Whoever ends a move must also end its blur. See "One owner per symbol" in `slot-animation-pipeline`.

## 6. New faces and acts for a character that already works
- Build a **second rig on the very same body** (same meshes, weights, bones) and leave the first untouched, byte for byte. The second page
  holds only what is new. 21 clips and 18 faces: 15 KB of picture, 237 KB of clips.
- Swap rigs on ONE frame, in the pose the character is in. No dissolve, nothing to see.
- Set faces by hand, pixel by pixel, on the resting face in its own colours. More than half of the first takes failed: a lid and brow in one
  is a black mass, a row of teeth in a grid is a grille, thin lids are smug. Draw two of each and look at game size.
- A new arm is there or not there from one frame to the next, at its fastest, with one see-through copy behind it. Never bend or fade it in.
- Check without eyes: no tears, no open joins, feet 0.00 px, an unchanged rebuild gives the same bytes.
- **Write the character's limits into the brief in plain words** (what no agent may add to, restyle or redraw), name those files, and
  compare them byte for byte at the end.

## 7. The director: when an act may play
1. Wins, the main feature and the bonus come first and never wait. Then the tease, the cascade, the spin start, the quiet acts.
2. Quiet acts come from a shuffled bag, 5-10 calm seconds apart, never twice running, and not on top of another character's joke.
3. A spin ends a quiet act on the frame it is pressed (an arm that is up comes down first, 240 ms).
4. The round never awaits an act, and no act knows a result early.
5. Chance is seeded from the board, so a replay looks the same. Turbo keeps the plain bob; reduced motion gets a face only.

Tie it to the round: the monkey **throws** the coconuts the book asks for, true gravity from hand to cell, landing when the board's own last
symbol lands. The host follows it with her eyes and winces at the hit. Reviewers ask for exactly this ("tie into the actual gameplay itself").

## 8. Words and the bet bar
- Two own typefaces (5x7 for names, 10 px with 2 px strokes for amounts), drawn as rows of `#` and written with fontTools: 4.7 KB for both.
  All figures one width, so a count never shakes. Trace the outline round the pixels: rectangles side by side show hairlines.
- An em is a whole number of art px, so letters sit on the picture's grid. Set at least 9 screen px (7.5 at 400x225).
- **Ask before you turn the bar into pixels.** A bar on the game's own grid scored 10 with us and the owner still wanted the smooth, shaded
  bar of the sister game in this game's colours. A plain readable bar is also the safe choice with reviewers. Menus and info pages in the
  game's style were kept.
- Keep the backdrop of a menu as one blurred still taken when it opens. Nothing is filtered live.

## 9. Check
Zoom into stills at 1200x675, 400x225 and 390x844: one pixel size, no fringes, no half-pixels at rest. Then film the motion: a still cannot
show a pop, and a film cannot show a fringe.
