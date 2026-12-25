---
name: slot-animation-pipeline
description: Choose and build slot-game animation (symbol land/idle/win, characters, big-win, bonus transitions, particles) that looks premium and stays cheap - Spine 4.2 via spine-pixi-v8, live 2D rigs exported from Blender, sprite sheets, GSAP timelines, shader FX, Pixi particles - plus budgets and the reviewer's "poor animations" bar. Use when planning or implementing animation for a Stake slot, picking a tool/runtime, or fixing animation jank or quality complaints.
---

# Slot animation pipeline

Sources: engine.io Discord (#frontend-sdk-discussion, community-help 2025-2026), Esoteric spine-pixi docs, Pixi v8 docs, our Blender->live-rig pipeline in fallslotsga, the High Peaks visual pass (research/visual_overhaul_2026-11.md), the Juice Dojo polish pass (research/juice_dojo_polish_2026-12.md: tossed-in entrances, bonus pacing, Blender liquid splashes, real sound), the Slay Ride rework (research/slayride_rework_2026-12.md: hands, four-plane scenes, takes), the Juice Dojo rework (research/juice_dojo_rework_2026-12.md: the player's own cut, rolling paper, live glints, particle juice, a lens).

## Pick the technique (best perf/quality first)
1. **Spine 4.2** (`@esotericsoftware/spine-pixi-v8@~4.2`; pixi-spine is ARCHIVED Feb 2026). Industry default for symbols/characters; json/skel + atlas + webp. Editor major.minor must match the runtime (web-sdk pins 4.2; 4.3 exports break it). Spine Pro for meshes.
2. **Live 2D rigs from Blender** (our pipeline): per-part affine + fade keyed per frame, drawn live from a small atlas - cut decoded symbol memory 441 MB -> 17 MB vs frame sheets. Use when art is painted parts, not a Spine project.
3. **Sprite sheets**: short FX loops and painterly changes Spine can't deform. Costly memory per second; keep small, KTX2 if big. Never full-screen 100-frame sequences (mobile killer); animate 1-3 background elements instead.
4. **Shader FX** on one quad/mesh (shimmer, UV scroll, dissolve, liquid level): very cheap. Full-screen post filters: very expensive. Warm-compile at load.
5. **GSAP** (free incl. plugins since 3.13) for UI, reel motion, timelines; tick it from `app.ticker`. Custom pooled tweens where hundreds run per spin.
6. **Particles**: Pixi v8 ParticleContainer or Spine particles; pooled, one FX atlas.
Avoid in-reel: Rive (own canvas per instance, no batching - menus only), Lottie (CPU-heavy), DragonBones (unmaintained), MP4 (heavy; transparent VP9 `yuva420p` webm possible but rare), GIF (not in Pixi).

## Spine performance
- Binary `.skel`; instances share SkeletonData; bounds provider instead of dynamic bounds.
- No clipping attachments in symbols (CPU polygon clipping per frame). Keep darkTint off unless needed (heavier renderer).
- Pause idle skeletons (`autoUpdate:false` + manual update) or swap to a static Sprite of the setup pose.
- Give each Spine `ticker: app.ticker` (shared ticker is uncapped -> 165 Hz on our screen).
- Blend-mode switches between slots add draw calls; keep additive slots contiguous or in a separate layer.
- Budget (start point): 15-30 skeletons animating, < 30 bones and < 300 deformed verts per symbol, ~10k weighted verts total.
- Atlas packing for Spine: trim off when sizes matter, rotation off.

## Quality bar (what reviewers reward)
- Reviewer-defined "poor animations" (Nov 2026 forum consensus): a symbol sharing generic land/win motion, a low-framerate mascot idle, a fully static background, identical-feeling bonuses. Give each symbol its own land + win clip and keep something alive in the background.
- Every symbol: land, idle (subtle), win; premiums get a character moment. Big-win sequence with motion, bonus intro/outro transitions, animated win counters (BitmapText).
- Coherent style; symbol hierarchy; weighty easing (anticipation, overshoot, settle). Rejections cite "poor animations" for baked low-res (256 px @24 fps) sheets and stiff tweens.
- Replays must look identical: seed any cosmetic randomness from book data.

## Rig painted art in Blender with tools, not by hand (High Peaks, 2026-11)
Hand-keying every part of every symbol is what produces stiff, samey motion. One script per game (a SPEC table per symbol: spine, loose parts, hit move, FX) rigged and rendered 18 symbols x 4 clips headless in ~90 s.
- **Mesh**: cut the flat PNG by its alpha into a grid mesh. **Skeleton**: a spine plus a short chain per loose part (pom-pom, strap, steam, flame). **Weights**: bone-heat automatic weights (`parent_set(type="ARMATURE_AUTO")`) - good enough for cut-outs, no painting.
- **Secondary motion**: Jiggle Physics (extensions.blender.org, module `bl_ext.user_default.jiggle_physics`), then bake.
  - `bpy.ops.armature.jiggle_bake()` needs POSE mode; it bakes through `nla.bake`.
  - It uses `scene.gravity`: build the rig in the XZ plane so gravity pulls "down" the picture.
  - It only swings a chain's last bone if that bone has no children.
  - Setting a jiggle property copies to every selected pose bone: deselect first.
  - Wiggle 2's bake is modal: no good headless.
- **Characters**: Rigify (bundled). Metarig -> generated rig works headless; export only the deform bones the runtime needs (47 for a full yeti) and bake the Jiggle secondaries into them. Auto-Rig Pro, Mixamo and AccuRIG are for 3D bipeds, not flat cut-outs.
- Run Blender headless with `-b --python script.py`, **never `--factory-startup`**: it drops the add-ons.
- Scale on a bone chain compounds down the chain (a flame came out 3.8x): scale the first link only.
- After animating, run a fit pass: find the clip's extreme bounds and shrink it into the frame box, or overshoot frames get clipped at the sheet edge.
- Each symbol gets its own four clips: land (~12 f), idle (subtle; a few at a time, long rests), hit (win), burn/leave. Keep the frame-sheet format the runtime already reads, so only the pictures change.
- QA with contact sheets (every frame of every clip on one page) before packing; the eye catches a popped weight there in seconds.

## A painted character's hands and acts (Slay Ride, 2026-12)
"His hands face the wrong way", "his fingers get messed up and twist". What fixed it for good (code: zeqpz/slayride `tools/slayride/chars/`):
- **Never put bones in the fingers of a flat drawing.** It has no other side to show: a few degrees of bend fold the ink, and triangles turned
  inside out at 47 degrees. A hand is ONE rigid drawing on a wrist bone. A new pose is a new drawing.
- **Swap drawings on one frame under a smear**, never by cross-fade. Aim for 1-2 smeared frames, the next one sharp and already in place.
- **Count digits on every generated hand.** The coin fist came with six and passed several looks before anyone counted.
- **Know which hand it is.** If the page mirrors the character, judge on the page, never on the atlas. Palm to us: thumb on one side and the watch
  strap; back to us: thumb on the other and the dial. Write the rule down per arm. Most of a sheet can be fixed by flipping it about the cuff.
- **One size.** Measure the row of four fingers against a hand the master painting already has. Generated act hands were 1.4-1.95x too big.
- **No good drawing? Set an old hand on a good arm**: the fist from the wrist up over another drawing's watch, forearm and sleeve. No art call.
- **What moves by itself is its own piece** (a flame, a cord's end, a coin). Shrunk to nothing inside the hand's mesh, a flame leaves a torn sliver.
- **The cuff turns with the forearm, stiff.** Weights blended through fur tear it. An outfit's wider sleeve must be trimmed to the piece's outline
  and inked again, or the piece's box cuts it off straight.
- **Bone heat ties neighbours together** (a thumb to the hat's pom-pom, a fist to a chain). Force such regions to one bone by box or polygon.
- **Reach**: a smaller hand no longer reaches the mouth. Move a point of the hand to a point on the body, lift the arm so far, bow the head for the rest.
- **Checks that find it without eyes**: how far each hand triangle turns and stretches against its hand as a whole (limit ~5 degrees), sharp frames
  at every swap, wrist angle, hand size against the reference. Then a strip of every act at game size, in every outfit.
- **Acting tied to play**: the character's contact starts the effect (an ember lands, then the fire starts). Give the effect a gate that waits for
  the contact up to the act's own length; measured gap 2-12 ms instead of 100-390.

## A beard, long hair, a scarf: a layer of its own (Holly Haze, 2026-12-22)
Three rounds with the owner. "The beard physics are messed up and is stretching his face and his whole beard isnt animated only half." Then: "nothing is changed". Then the owner's own idea, which was the answer: "make the beard a sep layer".
- **Why weights never worked.** Beard weights by height gave jaw, lips and cigar a share and the locks at the ears none. Weights by colour were better and still one sheet of mesh: hair that swings pulls the skin beside it.
  **Two materials that move differently are two layers.**
- **Cut it so nothing opens**: the beard is painted on UNDER the face (40 px of hair beneath the cut edge), the face is a plate on top. The moustache stays with the face.
- **Every drawing needs its own**: 7 heads and 5 whole-body pictures each got a beard layer with its own bones and springs, five for a head, three for a figure. One set of springs cannot fit a face from the side and from the front.
- **The skull never stretches.** It inherited 28 to 32 % of squash from the body's big moves: switch off inherited scale on the head bone.
- **Keep the beard's bones out of bone heat**, and hold it where it lies on something: at chest, chain or sleeve it keeps 30 % of its swing. Free tips had made the medal oval and torn the cuff.
- Hair and skin overlap colour by colour. Decide each pixel by the vote of its neighbourhood, then look at the mask.
- **Clear the old one out**: its painted shadow and outline crumbs stay behind in the sky and on the coat.
- **Measure it** (`chars/check_beard.py`): skull stretch 0.00 %, no face point more than 1.3 px off, cut edge under 3.5 px, tips swing 11 to 36 px. Then one strip per face at game size.

More from the same character:
- **He goes home when a bonus ends.** He rode the reindeer 4.6 s into the base game. One `home()` that every way out calls (Skip, a lost connection, the total screen), and a check that plays each bonus to its end and looks.
- **Acting hands may be larger** (25 %, the owner's wish); resting hands and the hand on the leash keep their size, or he looks swollen all the time.
- A held cigar passes BETWEEN two whole fingers. Fingers painted round it read as broken.
- What a hand holds has its own bone: bone heat had given the cigar's bone half of his mouth.
- **Blender says "success" when its script has failed.** Always `--python-exit-code 3`. More than 255 bones need 16-bit numbers in the export.

## One owner per symbol: why symbols get stuck on the board
"Icons get stuck in blur, new icons just overlap the old ones" (Coconuts, in a published build). A gust that follows a landing woke symbols
that were already falling away, because the next spin was pressed within half a second. The idle act replaced their exit clip, the exit's "am I
still the current clip?" test said no, and nobody removed them: 94 left behind in 24 rounds.
- **Mark a symbol `away`** on its way in or out. Idle acts, gusts, knocks and nudges from neighbours skip it.
- **An exit holds on to the symbol's LIFE, not to its clip.** Keep two counters: one per clip started, one per life in the pool. Removal checks
  only the second.
- Old symbols leave the grid the moment a new board is asked for, not when their exit ends.
- **Sweep after every landing**: anything drawn that the grid does not own goes back to the pool. It costs nothing and hides no result.
- Test it the way people play: press the next spin 0-700 ms after each round in steps of 90 ms, normal and rapid, and with Skip in the
  middle; then count what is drawn against the grid, and look for symbols still blurred, hidden or out of place.

## A quiet board, landings by material (Coconuts, 2026-12-23)
- At rest, at most four symbols awake, never two neighbours, one act each and then a rest; one gust crosses every 9-16 s. Thirty loops at once
  scored 4 ("motion for its own sake") and skinned 30 meshes a frame. A resting symbol costs nothing.
- Heavy pieces arrive first and shake their neighbours; flowers fall with the rest and are caught by the air for the last quarter.
- Every material lands its own way (slops over, slaps flat, bounces twice, skids and glints, rocks, sways), and the floor answers in the
  world's stuff: sand, water, ash.
- A win clip never turns a symbol edge-on: for two frames the winning cell was empty. Keep at least a third of the width.
- Light behind a win is the same low light for every symbol. Lit in the symbol's own colour, the glass and the limes disappeared.
- Say where a number comes from: the amount stands on a plank, the cells' values fly over and add up to xN, then the product (9 of 10).

## Win screens that belong to the place
Rays over a dimmed game (3) and coins raining from the top (5) lost to: the tide coming in as coins (BIG), an avalanche that knocks and piles
up (MEGA), evening with fireworks over the sea (EPIC), one giant golden coconut (MAX). The maximum win goes straight to its own screen: as the
fourth rung it came after twelve seconds. The figure is always on top and never passes its end; a tap ends the count, a second tap closes.

## A character standing in a scene, not on it
An owner said "the character still doesn't blend" twice before these were all true:
- **Exposure first**: tint the character to the scene's light. Read the colour of the ground where the character stands (after the page's own dim overlay) and match the character's ground and body tint to it, per scene; ease it when the scene changes.
- **Contact**: hide the art's own outlined base, draw a piece of the scene's ground over the feet, and add a flat multiply shadow. A soft radial blob reads as floating.
- **Shared air**: a few of the scene's own particles (snowflakes) in front of the character.
- **One camera**: put the character's element inside the layer the camera moves (the background's own layer), above the plate and below the foreground pieces. A character that lives in the page beside the board stays still while the mountain pans, and sits on top of the foreground.
- **Canvas size**: size the WebGL buffer and atlas by the pixels the character is really shown at (layout px x the page's fit scale x dpr, capped at 2). On resize, resize the renderer when EITHER the CSS size or the resolution changed: checking only the resolution left the canvas at its old height and cut the legs off.

## Layered backgrounds
- Back / mid / foreground plates plus small sprites give depth without motion. Ask first whether the owner wants the layers to move at all: "don't make the background and foreground move" came back within a day, and so did "make the background stop bouncing when you press spin". Keep life inside the picture (clouds, a lift, a flag, glints); do not slide, lean or bounce the plates.
- Foreground pieces live in the camera's layer with their own z-index, so anything else placed in that layer can sit behind them.

- **Four planes** hold up better than back / mid / front (Slay Ride): FAR (sky, hills, falling snow; baked softness of sigma 1.3 at 1920 wide), MID
  (houses and props, sharp), STAGE (the character and the ground it stands in, one piece), NEAR (bushes, drifts, sigma .7). Planes never slide.
- **Near plants**: generate them whole on magenta and plant them. Cut out of a painting, every moving branch leaves a hole behind it.
- **Wind**: rig each plant in Blender (branch chain, loose chain per twig), bake two clips, `calm` (8 s loop) and `gust` (3.5 s). The page starts a
  plant's gust when the front reaches it, so snow, powder, smoke and bushes answer the same gust and nothing repeats.
- **Lights from two edits of the kept picture** (moving things taken out; every light out). They line up to a hundredth of a pixel, so each light
  is cut from what differs. Let a light sink to embers, not to cold glass: yellow over navy goes olive.
- **Motion blur is baked**: 2-4 smeared copies turned along the path and cross-faded by real speed (180 degree shutter), or Blender's own blur in the
  clip. Never a live blur filter on something that moves. Shut the shutter on frames where a whole object swaps for its pieces.
- **Transitions run on the compositor.** A transition drawn by the page's own thread freezes exactly while that thread swaps the scene.

## Procedural FX textures (no art budget needed)
- **Smoke**: layered periodic noise (billows, finer curl, ridged streaks), warped by a slow field, saved as a tile that repeats top-to-bottom and side-to-side; scroll two copies at different speeds under a mask. Replaces round cartoon puffs.
- **Flame**: a teardrop of heat eaten by noise that scrolls up one N-th of its tiling height per frame, so frame N+1 is frame 1; map heat to a fire ramp, alpha thinning to the edge (no outline). 12 frames x 128x192 in one row, stepped with CSS `steps(12)`.
- Check the loop numerically: the last-to-first difference should be about the same as any frame-to-frame difference.
- **Sprite strips inside SVG**: a parent rule like `svg { overflow: visible }` also applies to a nested `<svg>` and beats its `overflow="hidden"` attribute, so all 12 frames show side by side. Give the strip's window its own `overflow: hidden` rule.
- Feature props drawn in SVG (a tall tube over a column) should take the box's aspect as a parameter and stretch their middle, so they fill the cells they cover on every layout.

## Things that fly onto the board: solve the throw backwards (Juice Dojo, 2026-12)
- Easing pieces sideways onto their cells reads as fake ("unrealistically just getting pushed into the middle"). Make each one a real projectile whose apex IS its cell at the line-up moment.
- With linear drag the flight has a closed form, so it is exact at any frame rate and can't drift:
  - vertical: `y = y0 + (g/c)t + (v0 - g/c)(1 - e^-ct)/c`
  - sideways: `x = x0 + vx0(1 - e^-kt)/k`
  - Bisect the flight time T for the rise; `v0 = (g/c)(1 - e^cT)`; `vx0 = (cellX - x0)k/(1 - e^-kT)`.
- Solve gravity per wave from the top row's flight time. Lower rows then leave later and everything meets at once.
- Cap the side offset by flight time (`.6 S (e^kT - 1)/k`), or long throws arrive still sliding (307 -> 70 px/s).
- Hold the formation with an exact critically damped spring on both axes (`e(t) = (e0 + (v0 + w e0)t)e^-wt`, w = 9), so knocks settle back in line.
- Check it with a path overlay drawn by a pre-script: every arc must end on its own cell.
- **Every way in must use it.** Bomb waves, skipped waves and reduced motion had kept the old drop from above, and the owner found it: "we still have old code of them falling straight down". A skipped throw is a short throw, not another movement.
- **Out as well as in**: let go, the pieces part like a fan, each eased into a sideways speed of its own (outer columns wider), or they fall in columns.
- Test it from the running game: where each piece is first seen (under the frame) and how far it goes sideways on its way out, in every kind of wave (`tools/qa/hand_check.py --part bomb` in zeqpz/gojojuic).

## The player's own hand in a round that is already settled (Juice Dojo, 2026-12-24)
"Add it where you have a chance to swipe it on phone or click it on pc ... if you dont click it automatically does it for you". Code: `game/hand.js` there.
- The round holds just before the event and asks; a stroke answers at once, else it goes on by itself (1.5 s, 0.9 in a fast bonus, half in turbo, 0.6 once the player has let it pass three times). **No waiting in a replay, in autoplay or while skipping.**
- The stroke chooses the moment and the direction, never the result. Say so in the rules, and test that the payout still equals the book. A piece the round still needs is never spent early: the stroke counts for its turn. One struck a moment too soon counts too.
- Hint: a finger on touch, a mouse on a computer, by the last pointer used. Half clear, grey, a small tapping movement, first two rounds with something to do, then never again. Take an icon with a clear licence (Fluent Emoji: MIT) and keep the licence file beside it.
- Presses on the bar, cards and menus are not strokes. Listen on the document and leave those out by `closest()`.

## Skip
- **One press skips one thing** (this wave, this card, this finale). A flag that lives until the round ends skips a whole bonus, because a bonus is one round. Clear it at every event and count presses less than about 280 ms apart as one.
- **Skipped is not hidden**: every win amount still shows, about 0.6 s, on a clock that ignores the game's speed. Keep two clocks: one for the show (turbo, skip and slow motion change it), one for what a person must read or answer.
- The same two clocks for reduced motion: no movement, but the same words and figures.

## Paper that rolls open and shut
- **One clock writes the paper's edge and both rods in the same frame** (one CSS variable, `requestAnimationFrame`). As separate CSS transitions the paper ran late and stuck out past the rods.
- Opening, cap a slow frame at 50 ms so that it never jumps; closing runs on its own time, not on the round's speed, and only when it is shut does it leave.
- Words must stand inside the rods, not inside the paper's box. Measure the text against the rods at every size with the longest amounts, and break the line before you shrink it.
- Test by the value that drives it (it only grows, then only shrinks), not by rectangles: a landing bounce reads as going back. `tools/qa/scroll_check.py` there.

## Painted sparkles that should live
- Take the painted ones out first: close the gold over them with gold from beside them, its grain included; trace the outline by hand where a star lay on it.
- Cut the edge anew: one smooth line, darker towards the turning side, a soft shadow on the room behind. That is what "blend the edges better" meant.
- Live glints: two or three at a time, each time another spot of a hand-picked list on the metal, open fast, flicker once, die slowly, a wide soft bloom behind. Only transform and opacity (Web Animations). More and larger while a win comes in, fewer on phones, none with
  reduced motion or behind a menu. They stay where they are: a sheen that travels gets removed.
- Do not keep state in names HTML elements already have (`dir`, `title`, `hidden`, `lang`): `box.dir = -1` came back as an empty string and the glints stood on the wrong side.

## A lens over a canvas game: motion blur, glow, depth
- **Motion blur is an average, not a trail**: draw each fast body several times along the path it really covers while the shutter is open (.82 of a 60th of a second), its turn included, in equal shares, into its own patch of one sheet, then stamp the patch. 11 copies, 3 on phones.
  The shutter runs on game time, so slow motion is sharp. Never smear figures.
- **Glow**: shrink the frame, keep only what is bright or burning (white weighs little), soften at three widths, add as light. On phones only while something flashes.
- **Depth**: bake a slight blur into the room (about 1 px near, 2.6 px far at 1200x675) and push only small lamps. The room's best drawing stays sharp: the owner asked for the dragon pillars back in focus.
- One governor watches the average frame time and steps copies and glow down quickly, up slowly.

## A board of real things (Broadway on Nashville, 2026-12-23; takes and scores in zeqpz/broadway `docs/rework/log/fx.md`)
Each line beat other takes, 9 or 10 of 10 against 3 to 6 for what was there before.
- **Motion blur by speed.** Smear each symbol along its fall at three lengths (1.8 / 3.8 / 6.4 tenths of an icon), cross-fade by the speed measured between two pictures, draw the sharp one only at rest.
  The longest smear is the last picture before contact. Smear under a half-strength sharp symbol reads as a double exposure. Phones: the shortest smear only.
- **Bodies by material** (weight, bounce, squash, rock). The horseshoe clanks and rolls on its curve, a record rings round its rim, the pick teeters. Only soft or living things play a squashing
  landing clip: iron that squashes is rubber. Columns land bottom first, at least 34 ms apart; the board's knock follows the weight. Read the round 250 ms after the last contact.
- **Leave by material**: people tear like posters, records crack into wedges, iron snaps in lumps, the chicken goes to crumbs. Pieces cut from the symbol's own drawing, placed by time since the
  break and the round's dice, so any frame rate and any replay shows the same.
- **Glow is lamp light behind the drawing**: the symbol's own silhouette spread three ways (core, middle, wide), added BEHIND it. Losers go solid, cool and dark, never see-through. Light on a frame is worked
  out against the frame's own picture, so wood brightens and ink stays black; a plain soft layer over it is milk. Nothing blinks; it breathes over 2.4 to 7 s.
- **Win time follows worth**: under one bet about 1 s, to five 1.3, to twenty 1.7, above that 2.2 and up. A 0.40 win used to hold the board as long as a 32.00 one.
- **A line through a cluster only joins cells that touch** (furthest cell first with the fewest turns, short branches for the rest). It leapt over losing symbols before. Test on thousands of made-up clusters.
- **Values sit on top**: a tag of metal at the cell's lower edge in front of the symbol, large when the cell is empty. Under the symbol the figure is covered exactly where it stands.
- **The count-up is a counter**: a wheel per digit, slow wheels sharp, fast ones smeared, the carry handed on from the right. Turning each wheel over the last tenth of its own value showed 69.7 on the way to 60.00.
- **Big win**: one canvas, one clock. The plate drops in on chains, each tier's sign falls on it as the figure passes the mark and knocks the last one away. Coins fly BEHIND the plate and never in the middle column.
  Symbols raining over the screen say nothing about money (3 of 10).
- **A follow-spot on a spring** picks the symbols a feature changes: starts far off, overshoots, swings back, locks; each symbol turns as the light reaches it. It shows which and why without a word.
- **Idle in phrases**: one symbol does its own small thing, nearly half the time a friend answers two cells away, then 1.5 to 7 s of rest. Every symbol on its own random clock is noise. A neon letter drops out one loop in six.

## When the background is the character (same game: "make the background feel like the character")
- **A person with a shift**: twelve acts for the bartender. Six are her work, dealt from a shuffled deck with uneven rests; five answer the game (win, big win, feature, bonus, now and then a loss). A spin is a
  look at the board laid over whatever she does. Cut short, she blends in 0.24 s from where she is and what she held falls behind the counter. Arms by two-bone IK in depth, hands ten rigid drawings. 1571 frames = 92 KB.
- **Traffic is a driver model**: each keeps its gap to the car ahead and to the light; queues form and clear by themselves; never one of the last four vehicles. Two baked drags cross-faded by speed.
- **People on springs**: every joint pulls toward the moment's pose, so nothing is ever cut away from. They nod on the music's real beat, each with a lag of their own.
- **The change to a bonus is a ride, not a fade**: the lift's gate comes down across the bar while its lights go, floors pass, the gate goes up on the roof. No black picture at all (the first take was black for 0.7 s: 7 of 10,
  the kept one 10). One press goes straight on, turbo plays it 1.65 times as fast, a slow line waits in the lit car, and the next round waits for the ride back.
- Two bonuses are two nights with their own drawings, light and crowd, not one picture tinted.

## Rig faults to look for in every win clip
- **Hats sliding off their own outline** (white torn on one side, thick black on the other): a bone's reach faded out at the edge of the art. The outline and the empty space beside a part must go where the part goes.
- **A jump where clips meet**: every idle, landing and win starts and ends on the rest pose. Measure it: mean difference of last and first picture against the rest pose, under 2 of 255 (faulty ones had 7 to 10).
- A symbol that never rests (neon) has no rest pose: let the win's light grow out of the idle's and settle back.

## Speed ramps from the book: cap them in the front end
- A per-wave `pace` that climbs (+0.025 a wave), times a bonus multiplier, with gravity scaling as pace², put a 50-wave frenzy at 1.7x speed and 2.9x gravity by wave 22. Every throw lasted about half a second.
- The owner called it "unwatchable" and reported the throws as missing. They were there, just too fast to see.
- Keep bonus waves near the base game's pace (we use `min(1.12, 1 + (pace - 1) * .3)`).
- Check the LAST waves of the longest bonus, not the first.

## Liquid FX rendered in Blender (Juice Dojo splashes and wall residue, 2026-12)
- **Later the same month live particles beat these films, 9 to 4** (same round, filmed side by side): particles joined by breaking links, lit as one surface on the GPU, go where the blade went, tear and land on things. 3,600 on a desktop, 1,300 on a phone, 0.4 to 3.4 ms a frame
  (`game/liquid.js` in zeqpz/gojojuic). Use films where there is no WebGL 2 or the camera never sees the liquid land. Do not mix the two: a film that turns into particles is two liquids.
- **The wall residue below was removed** ("get rid of the splash thats on the wall"). Ask before building anything that stays on the board's background.
- Photo flipbooks of splashes (3 frames) looked pasted on. What the owner wanted: Mantaflow FLIP liquid at real scale, bursting out of the fruit.
- **Render:** Cycles GPU, orthographic front camera, transparent film, motion blur. Material: glossy IOR 1.34 over random-walk subsurface.
- **Frames:** 12 frames of the first 0.18 s; frame 0 is the juice still in the fruit.
- **Kinds:** radial burst, fans (0/45/90 degrees; mirroring covers the rest; turn them to the stroke), tearing sheet, pulp, spray, blob, 2-3 takes each. Drop any take that reads as a shock-wave ring.
- **Sim details:**
  - Put the back light in its own light group, so the packer can make thin sheets half see-through.
  - Viscosity is about 20x slower to simulate; use surface tension for pulp.
  - Resolution 160 is a bit lumpy.
- **Wall residue:**
  - Simulate juice hitting the sim's back wall; take a depth pass for thickness.
  - Render each splat lit from the left and from the right, and slide the highlight between the two as the camera moves. That reads as wet; a single render reads as paint.
  - Drips leave beads and swell at the head.
- **One grey atlas for every colour:** tint at draw time on a scratch canvas (fill the colour, `hard-light` the grey, `destination-in` the grey). Highlights stay white and memory is one atlas, not one per juice.
  - Cost: mean frame time unchanged, p99 +0.9 ms.
  - Download: 2.9 -> 1.7 MB desktop.
- **Replays:** seed the splash dice by cut order, juice and power, never by screen position, so replays repeat.
- **Tune by eye before shipping:** opaque pale liquids (milk drawn twice) became white sheets over the board, and wall stains came out louder than the fruit. Tone them down (milk once at 78%, stains about a third fainter).
- Rebuild script and numbers: research/juice_dojo_polish_2026-12.md.

## Real cut faces on 3D-rendered fruit
- To replace a flat cut face:
  - warp one generated cross-section picture onto the exact outline of the model's cut cap;
  - use it as the cap material with the same camera and lights;
  - re-render every frame into the existing sheet.
- Keep frames, clips and bounding box identical: only the pictures change and the frame cost stays the same.
- Check that the re-rendered whole-fruit frames match the shipped ones (alpha identical, small RGB difference).

## Sound effects that don't sound synthetic
(Planning, making, placing, levelling and checking a whole game's sound: `slot-sound`.)
- Generated takes at 24 kHz have nothing above about 12 kHz: they sound muffled, and an exciter only fakes the top end.
- Regenerate from recordings of real sources at 44.1 kHz and layer heavy hits from real instruments (multiplier hit: taiko + bronze bell + crash).
- Check it with numbers: energy above 12 kHz, peaks around -1.5 dBFS, no missing files. Then listen.

- Things that sound alike are the synthetic tell: compare mel pictures of all landings. Ours were .84-.96 alike after a shared low-pass at 4-7 kHz.
  Give each its material (high-pass for card, closed top for fur, struck partials for iron) and check the attack: blows came 45-122 ms late.
- Music loops: measure the seam (dB and chord either side) and refuse a loop with a bar 6 dB under the rest. Lyria keeps tempo and ignores key;
  varispeed of 1-2 semitones buys the key.

## Generated art
- Keep it in the game's style: a realistic generated prop was rejected for a cartoon game ("it should still be cartoon style"). Send the game's own master picture as the style reference, and a shape reference when the owner gives one.
- Transparent output is never 4K: draw the layer on flat magenta and key it out.
- Job files must be UTF-8 **without** a BOM (PowerShell `Set-Content` adds one and the JSON parser dies).
- The API key lives in a file outside the repo, one per project. Never reuse another project's key unasked; an expired key answers HTTP 401.
- Log the cost per job; a full scene (3 plates, sprites, 5 banners, a button) was about $1.

## Look at it while it moves
- An agent's embedded browser pane often reports `document.hidden`: animations are frozen in its screenshots and the game fast-forwards its holds. Photograph with a headless Chrome instead: `tools/qa_shots.py OUT scene | replay:<mode>:<event> | js:<file>` takes a burst of shots through the moment.
- Check a feature in a REAL replayed round (note two or three book ids that trigger it early), not only with a fake event: the fake skips state the real one needs.
- Look at every picture. A run with zero console errors still had a flame strip leaking across the board.
- Catch stuck states, not just errors:
  - hook `error`, `unhandledrejection` and `console.error` before the page runs;
  - at the end of the round, probe the timescale (back to 1), the camera zoom (1) and that the round is no longer playing. That catches slow motion left on after a Skip mid-animation.
  - Fire Skip at a chosen time with a small shot interval, or it lands late.
- Shot times are wall-clock. A round you slowed down or lengthened ends at a different moment, and the shots land on the end screen. Find the moment with a probe first.
- A sheen or glare swept over PART of the play area gets removed ("its stupid and doesnt cover the screen"). Light the whole scene or nothing.
- A text label on a feature effect is the first thing an owner removes ("get rid of the text on the multipliers", twice). Say it with the picture and the cells; keep words in the ticker line.

## Production workflow
1. Storyboard the round: spin start -> reel stops -> evaluation -> wins -> count-up -> end-round. Time each beat; turbo mode compresses them.
2. Author (Spine / Blender parts / sheets); export at near display size (2x then downscaled pixelates without mipmaps).
3. Pack (AssetPack/TexturePacker), compress (WebP; KTX2 for large), mipmaps on.
4. Integrate behind a single animation clock; pre-upload textures before first use.
5. Verify on replay events (normal win, big win, max win, bonus) at 60 fps on a mid phone and in every layout.

## Two drawn characters that live together (Mr. & Mrs. Claus, 2026-12)
From two flat pictures to 25 and 28 acts without repainting them. Stories: `research/mrs_claus_rework_2026-12.md`.
- **Cut, don't redraw.** Layers from the drawing itself; behind a front part the part behind runs on in its own nearest flat colour. Compare the rig at rest with the drawing in numbers and by eye at 1x and 2x.
- **An act is a table row**: name, length, the ms of its key moments, when it plays, its sounds. Everyone else (sound, the partner, the props) works from that row.
- **One event ties them together.** Each act announces itself (`{act, ms to its moment}`). The other one answers, never the same answer twice running. A couple is worth more than two good loops.
- **Choosing**: one act every 1.4 to 4.6 s, never one of the last six; news from the game cuts in; Skip cuts what this spin started; asleep after a while without play, woken by the next spin. In a round the pick is drawn from the board (replays match), at rest from dice.
- **Time the big reaction to the light.** A cheer spent behind the darkened win screen is lost: gasp on the cluster, before the sign, and still be laughing when the light comes back.
- **Why first takes failed**: the prop before the face, an elbow or sleeve across the mouth, a blink on the wide eye that makes the joke, a hand with no arm visible, a movement too small at game size (turn the whole head, not the pupils). Check a sheet for these five first.
- **Look for rude poses** at game size: one finger from the back, a hand near the hem of a coat. Two got as far as the sheets.
- **Keep what is held up inside the window** at every width: pull the hand nearer and a little higher; hide the pair where a face would be cut (and when an open window shrinks to phone size).
- **A script that plays every act on a fresh rig** and stops at an unknown channel, a NaN or a hand where none belongs. Channels missing from one list left an arm undrawn until another act had run once: sheets made in one go never showed it.
- Lines thinner than a pixel: draw them fainter, not wider, or glasses and mouth turn into a blot at 400x225.
- Cost: both together 16 to 31 ms of main thread a second at rest, 24 to 54 while both act. Stop them where nobody sees them (another place, a phone, a covered screen).

## Seating a character in a painted room
The owner: "his chair is overlapping and it doesnt blend correctly with the background also the tap and bottles are overlapping". In this order:
1. **Clear the spot.** What the painting has there (a stool, a tap) fights with him. Lay small cover pieces over the plate that carry its own lines and flats on (28 KB for three); the plate file stays as it is. Set a prop down again where nothing overlaps.
2. **Feet on the right ground.** The base stands on the floor in front of the counter, not on the counter's bottom line. Size it against the same object in the painting.
3. **The room's light on him.** Work out the washes that lie over the wall for the point where he sits and put them in his shader, a little weaker, one setting per place, changed under the cover of the transition.
4. **Shadows like the painting's own**: one flat shape under the seat, one under a hand on the counter. Not a soft blob.
5. Check every window shape: 16:9, 16:10, 4:3, wider than 16:9, 400x225. "Nothing overlaps" at one size is not an answer.

## The board round them
- **Idles that are a gesture**: one symbol at a time, a new one every 4 to 7 s, 1.8 to 2.6 s long, pictures four times as often as letters, never beside the last one. The snowman lifts his hat, the tree's baubles light from the pot up. 35 endless breathing loops became stills.
- **Near miss**: say which column is meant. Lamps hang down the next column to stop, a light runs down them, they go out or turn to colours. A box round every held column says nothing.
- **A bonus opens on a clean board and leaves nothing behind**: the winning spin's multipliers go while the sign hangs, the bonus's go while the way home covers the board. Everything in the bonus belongs to its place, the counter too.
- **A change of place** needs a cover that is an event in the room (a storm heaps up and slides off, a present shuts and flies open), under 1.6 s. Half a second of plain white is a freeze to the player.
- **Class names are global.** A twinkling star in the scenery and a WILD's square shared a class, so every WILD went dark as it landed. Scope scenery rules to the scenery.
- **Three-slice and nine-slice pictures** show hairlines where the slices meet between two pixels. Lay a strip of the same picture under each joint, at its exact place.
