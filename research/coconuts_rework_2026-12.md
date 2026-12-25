# Coconuts rework (2026-12-23 and 24): what we learned

A pixel-art 6x5 cluster slot on a beach. The owner: "alot of rework ... fix everything thats making it sloppy and come off as AI". Two days,
two passes: five streams of agents (HUD, beach, monkey, effects, sound and speed), then the owner's own list. The game's repo is private, so
this note carries the numbers. Rules by topic went into the skills; `slot-pixel-art` is new, and `slot-sound` holds both this game's
lessons and Broadway's.

## 1. What the reviewer had said, and what answered it
| Said | Answer |
|---|---|
| the character should tie "into the actual gameplay itself" | a monkey on the board's frame throws the coconuts the book asks for; the host follows them with her eyes and winces at the hit |
| symbol motion should be "purposeful and consistent" | landings by material; at rest at most four of thirty awake, one gust crosses now and then |
| a bonus needs "a real visual transformation ... not just a color shift" | a tide wave floods the beach; or the sun drops and carved heads push up. Frame, cells, bar, menus, music, outfits all change |
| info, help and menus "not simple or placeholder-like" | menus as things of the beach; ten info pages, one of them only about the buttons |

One sentence held it together: "a beach where somebody is always up to something". Each stream could test an idea against it.

## 2. The stuck symbols: a bug we published
The owner: "icons get stuck in blur ... new icons just overlap the old ones". It was in the published build.
- A gust crosses the board after a landing. If the next spin was pressed within about half a second, the gust woke symbols that were
  already falling away. That replaced their exit clip, the exit's "am I still the current clip?" test said no, and nobody removed them.
- 94 symbols left behind in 24 rounds. After the fix 0 in 88: normal, rapid, and with Skip pressed mid-round.
- Every earlier check had waited for the board to be calm before the next spin. No player does. The new check presses 0-700 ms after each
  round, in eight steps, and counts what is drawn against what the grid owns.

## 3. Our scores were not the owner's taste
A pixel bar on the game's own grid scored 10 of 10; a recoloured copy of the sister game's smooth bar scored 6 ("the edges give it away").
The owner had asked for the sister game's bar in the first message, saw the pixel one, and asked for the smooth one back. **When the owner
names a reference, the faithful version is take one, whatever the score says.** Show the clever one beside it.

What the owner kept: the menus and info pages in the game's style. What went: a sign with the character's name, a boat that floated above
the sea, the bonus button on the right.

## 4. Things found only after the merge
Each stream had tested its own work. At the seams:
- one figure was called WIN, then TOTAL WIN, then WIN again;
- the closing screen left out what the opening spin had paid, and then the same money was cheered a second time as a BIG WIN;
- a maximum win ends the round in mid-tumble, so the beach came back with holes in the board;
- 8.5 MB of replaced backdrops still sat on the graphics card;
- a file lost on the way was never asked for again, and the loading bar stood for ever.

## 5. Numbers
Medians of 3 interleaved runs, old against new, headless Chrome.

| | old | new |
|---|---|---|
| main thread at rest / in a big win | 385 / 373 ms/s | 240 / 262 ms/s |
| worst frame, coconut hit | 18.1 ms | 12.6 ms |
| phone, imitated, 4x slower CPU: time in frames over 25 ms, big win | 47 % | 13 % |
| the same, coconut hit | 94 % | 73 % |
| iPhone memory model, peak | 181 MB | 157 MB |
| first letter on screen, 20 Mbps | 0.88 s | 0.19 s |
| the intro boxes, 20 Mbps | 5.6 / 5.4 s | 5.9 / 5.6 s |

So it moves far more and costs less, but it does not load faster: 3.1 MB before the boxes instead of 2.3. Round lengths stayed within 6 %
(11 % for big and epic wins, nearly all of it their screens).

## 6. A boost mode without touching the approved math
`boost`: 1.6x the bet, RTP 96.50 %, the same rules, pays and maximum win. Only the scatter weights of a new board changed: Splash 1 in 133
(base 1 in 288), Tiki 1 in 1,177 (1 in 2,658). The other modes' books are the same bytes. How: `stake-math-workflow`. On the front it is a
switch, not a purchase, and it touches more than the menu: see `stake-rgs-integration`.

## 7. Publishing
- Private repo, 124 files, 22 changed: packed into two files under 10 MB, unpacked and checked in the studio tab (Route D of
  `stake-engine-publish`). 124 of 124 etags right.
- **Publishing did not move the review.** It still pointed to front v5 and math v1 while v7 and v2 were live in the launcher. It has to be set
  by hand before Resubmit Game.
- The published build was then played in the launcher: a normal spin, a boosted spin, a whole bonus, each balance worked out by hand.

## 8. One machine, several sessions
- 100 % CPU and under 1.5 GB free made Chrome drop our tabs and give them new ids; screenshots timed out although the actions had worked.
  What helped: check the result by data, not by picture; open a new tab; ask the other session for five quiet minutes and tell it when done.
- Python's stock HTTP server lets five connections wait and Windows refuses the sixth. It showed up as a loading screen that sometimes never
  ended. `request_queue_size = 128` or more on every mock.
- Two lock files kept it civil: at most two headless Chromes, one Blender. A timing run takes both Chrome slots.
- Poses and springs moved from Blender into Python, so the monkey no longer waited for the one Blender slot.

## 9. Not solved, not known
- Nobody has listened to the sounds. They were chosen by measuring.
- No real phone. The coconut hit is still the heaviest moment on a slow one.
- Unused files of older versions stay in Engine's draft area until the owner says otherwise.
- The reviewers' answer: waiting since 2026-12-24.
