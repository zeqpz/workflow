# Broadway on Nashville, two rounds in two days (2026-12-23 and 24): what we learned

`zeqpz/broadway`, branch `rework/2026-12-23`. A 5x5 cluster slot in a honky-tonk. Round one: a team of agents reworked animation, sound, menus, room, bonuses and speed (published as front v6). Round two, after the
owner looked at it: every picture again, "everything is lacking detail and looks to pixelated obviously script made". Takes and scores lie in that repo under `docs/rework/log/`. The rules went into the skills
(`slot-painted-detail`, `slot-sound`, the animation, performance, rework, checklist and publishing ones). This note keeps the story, the numbers and what was wrong.

## 1. We had caused the "pixelated" look ourselves
An earlier pass had snapped every painting to a few flat inks so that symbols and scenery would match. It did match them. It also removed grain, shine and soft shade and left stair-stepped edges. Round one built its rooftops
in code to fit that flat style. The untouched 4K masters were in the repo all along. Looking at source and shipped file side by side, once, would have saved a round.

## 2. What was rejected and what replaced it (of 10)
| Thing | Rejected | Kept |
|---|---|---|
| rooftop stage and bar | old drawing sharpened 4; through the painter 6 | old paintings cut out and lit by their own lamps 9 |
| town | code skyline with more windows 5 | modelled, rendered, inked, hazier with distance 9 |
| clouds | soft dabs 7 (cotton wool, 330 KB); square Kuwahara 3 (blocks) | round Kuwahara windows blended by calm 9 |
| landmark over the town | microphone on a mast 5 (read as a water tower) | an old ribbed stage microphone four storeys high 8 |
| people from behind | out of focus 4 | sharp, darker, a warm edge on top 8 |
| symbols | finer shade on the flat base 4; light painted in 6 | surface maps, lit by the rig 9 |
| street window | lettering over neon over neon 4-5 | a lower window, three whole signs, rain on the glass 10 |
| phone, upright | a centre crop 5; two crops with a join 5 to 8 | its own composition, street emptied, bartender whole 10 |
| board frame | hard noise as grain 6 (scratches, plastic brass) | long grain, engraved brass, sockets 9 |
| win box | many paint chips 6 (they fought the letters) | quiet ground 9 |
| paper | embossed fibres 5 (camouflage) | soft stains 8, and small text reads better |
| way into the bonus | a lift out of a black screen 7 | the gate comes down over the bar, no black at all 10 |
| wall light in the menu | blotched pools 4 (camouflage) | two clean cones, one per lamp 9 |

Pattern: detail laid on evenly lost every time, detail with a cause won every time.

## 3. Overlaps were solved by removing, not by moving
Gone from the rooftops: grill and smoke, bucket poles, par cans, the water tower before the bridge, a second lamp, a star beside the guitar sign, the crowd in front of the bar stools, a pigeon on the lamp. Gone from the bar: a third near
guest, about half of twenty stories on floor and walls, one of four signs in the window. The fixed places (frame, bar, sign, button, counter) stood in the brief in plate px, and each gap was checked at seven window sizes.

## 4. Numbers
- Symbol sheets 6 to 10 % larger; first screen +0.34 MB on desktop, +0.18 on a phone; the bar and the page's own pictures smaller, the two rooftops 0.9 MB larger. Whole front 202.6 -> 215.5 MB in four densities, of which a player fetches one.
- Rooftop script 0.62 -> 0.50 ms a frame at rest, 0.90 -> 0.77 in the largest win. A whole round without a late frame in either build.
- Round one: main thread in a drop 9.1 -> 3.7 ms a frame; share of time in late frames 8.2 % -> 0. Decoded sound 44.5 -> 31.2 MB. Bonus art to download 5.9 -> 2.6 MB, its 24 s firework video replaced by arithmetic.
- 112 of 112 replayed and live rounds right after each join; 144 screens read for cut or overlapping words, 0 faults.

## 5. Faults only a test or a film found
- The bar's WIN fell back to the spin's own win at every tumble of a bonus. On the published build, as old as the game. The replay test now watches the figure.
- A big win that opened during the last step of its own rehearsal came up empty: one of six moments, also in the published build.
- A commit that restyled the bonus menu had removed the studio ident and the replay window.
- On a slow frame a guest's head and hat flew out of the picture (springs with one large step).
- As an intro faded, its words jumped to the top of the window: a layout hung on an animation's transform. No still shows that.
- Our own check was wrong once: "reduced motion is not still" was the hidden rooftop finishing its load.
- The poster promised 17 free spins, and about a third of our practice buys gave 10 or 12.

## 6. The machine
A 16 GB laptop with several sessions at once: disk at 0 bytes twice, pictures failing to save, Blender waiting for a lock most of the night. What helped is in `slot-rework-takes`, section 7. Speed checks on the full PC failed for both builds;
on a quiet one all passed.

## 7. Not solved, not known
- No real iPhone, no ear on the sound, frame rate of the new symbols not compared by itself.
- Two late repairs were laid into the finished plate; the script holds them but has not been run whole since.
- On a 400x225 pop-out FREE SPINS is about 4 px high even after the counter was enlarged. The figure below it reads, the word hardly does.
