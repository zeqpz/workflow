# Mr. & Mrs. Claus rework (2026-12-22 to 24): what we learned

A 7x5 cluster game in DOM, CSS and canvas, turned down by three reviewers: low quality assets x3, poor animations x3, poor bet bar x1. The owner's words:
"fix everything thats making it sloppy and come off as AI". Seven streams of agents (cast, worlds, wins, HUD, panels, sound, speed), then a polish round and
two more speed passes. The game's source is not public, so this note carries what can be reused; the measuring tools are in `tools/frametrace/`. Rules by topic
went into the skills; here are the stories, the numbers and what is still open. The method is `skills/slot-rework-takes`.

## 1. The owner's rule that came after the work: "dont modify art and replace it with script art"
Four streams had already recoloured symbols, painted wood, modelled coins and drawn 43 pictures by script. All of it went, the originals came back byte for byte,
and everything was made again from the drawings the game owned: placed, scaled, cut along the ink, masked, taken apart into layers, animated.
- The second making scored **higher** (win screens 10 of 10, multiplier labels 10). A cut from the real drawing always belongs to the game; a repaint never quite does.
- A script holds the rule, not good intentions: `tools/art_guard.py` fails a branch when a shipped picture changed or an added one has no "source drawing" row.
- What could not be cut was not faked. Each log ends with "pictures wanted": name, size, what it shows, what stands in for it.
- Later the owner allowed new art for things the game did not have (a beer bottle, a drunk face). Then: same ink weight, colours sampled from the drawings, one shade
  and one light, judged side by side at game size and at twice that.

**Lesson:** ask what may be done to the existing art before the first stream starts. It is the one question whose answer throws whole days away.

## 2. Santa and Mrs. Claus: from two flat pictures to a couple
- Both are cut from their own drawings into layers and drawn by a small WebGL puppet of our own (no Spine, no Pixi: 1 MB less to load). At rest the rig is compared with the
  drawing in numbers (mean 2.4 and 0.11 of 255 at full size).
- He has 25 acts, she has 28. By himself he picks one every 1.4 to 4.6 s, never one of the last six. Every act has a table row: length, its key moments in ms, when it plays.
- **They answer each other.** Each of his acts fires one event with its name and the time to its moment. She turns round when he hides his bottle, fans the air after his burp,
  raises her mug to his empty one. Two characters with one shared event read as a couple; two good loops do not.
- What they do in a round is drawn from the board, so a replay plays the same. At rest they have dice of their own.
- First takes failed for the same few reasons: the prop in front of the face, an elbow or sleeve crossing the mouth, a blink landing on the wide eye that made
  the joke, an act spent in the dark behind the win sign, a movement too small to see at game size.
- Two poses were rude by accident (a raised finger seen from the back, a hand at the hem of a coat). Look at every pose at game size with that question in mind.
- A checker plays every act on a fresh rig and stops at a channel nobody knows, a number that is none, a bare hand where none should be. It was written after four channel names
  missing from one list had left his arm undrawn for 2.6 s, and only until the first other act of a visit, so nobody saw it in the sheets.

## 3. "His chair is overlapping and it doesnt blend with the background"
Four separate faults, one sentence:
1. The feet of his stool stood on the counter's line, so it ran into it. It had to stand on the floor boards in front: 1.12 of its size, grown about the seat.
2. The background's own stool stood beside his, larger, its legs crossing his. The plate needed room: three small cover pieces (28 KB together) carry the counter, rail and floor on
   where two stools and the beer tap stood. The plate file itself stayed as it was.
3. His bottles stood in front of the plate's tap. The tap was cut out along its ink and set down again where nothing overlaps.
4. The wall lies under two washes of light, he did not. The same two, worked out for the place where he sits, went into his shader, weaker than on the wall.

**Lesson:** a character added to a painted room fights with what the painting already has in that spot. Clear the spot first, then light him, then give him a shadow.

## 4. Speed
Cold load over 20 Mbit and 60 ms, a new browser profile each run, builds in turn. Desktop is 1200x675, phone 390x844 at 3x with the CPU slowed four times. Medians.

| | before | after |
|---|---|---|
| first picture, desktop / phone | 5.6 / 6.5 s | 1.1 / 1.4 s |
| features screen ready, desktop / phone | 9.9 / 13.0 s | 5.5 / 8.2 s |
| MB until then | 15.0 | 6.7 |
| first win, longest stop, desktop | 346 ms | 115 ms |
| avalanche, longest stop, desktop | 376 ms | 55 ms |
| Snowed In, whole round, longest stop | 297 ms | 61 ms |
| highest memory of a session at 390x844, by the WebKit model | 439 MB | 399 MB |

The last pass was measured on its own, in turns with the build before it: first round, longest stop 118 to 78 ms on desktop and 121 to 85 at phone size.

**The stops were nearly all one thing:** the browser's graphics process building a program for a kind of paint it meets for the first time, 10 to 900 ms each, once per visitor. The page's own
thread is idle meanwhile, so a CPU profile shows nothing. `trace.py --shaders` names each one.

**Three that came back.** After every stream was merged the first win stood still for 345 to 782 ms again, worse than before the polish round:
- 394 ms were two programs wanted by the *polish* stream's gradient strips, laid under the joints of the multiplier labels to hide a hairline. Slices of the label's own drawing replaced
  them (0.4 to 0.7 KB each): 293 ms of building in that round became 0.
- 1.0 to 1.9 s while loading was the *speed* stream's own early painting of six blurs the opening left with. The blur was dropped and the early painting with it.
- 2.1 s in a big win, only at 400x225, was a blur that thinned out to nothing: each step of its width on the screen can be another program, and at a third of the size one of them took 0.9 s.
  It had been there all along, met or missed by luck of which frame fell where. Traced again without it: longest gap 1,781 to 57 ms.

**Rule from all three:** a blur, a gradient or a glow that runs to nothing in a quick move costs a program for every step. Leave it out before painting it early. Moving a cost is not removing it.

Other finds:
- 1,241 pieces in the air at once (snow, confetti, sweets), each an element with its own animation: 41 stops over 100 ms in one round. On one canvas: none.
- A flame's endless animation, started by script, held its whole removed scene: 23 elements and their pictures after every bonus. Only a 40-round soak showed it.
- The page's shared frame clock may sleep between frames at rest (328 to 199 ms of main thread a second) but not in a round (more late frames).
- Snow layers the size of the room behind one window: 64 MB at rest. Two storm planes four times as large as a phone shows: 292 MB. Each is now as large as what is seen of it.
- The three fonts as WOFF2: 318 to 168 KB, not one ink pixel different.

**What was tried and did not help:** see the list in `slot-frontend-performance`. It is long, and every entry had looked certain in the profiler.

## 5. A wrong number that only slow machines saw
When the flying cluster figures landed more than 4 s late, the bar's WIN counted them twice and stayed there: 2.90 shown for a round that paid 2.10. The balance was right, it comes from the server.
The original had it too. The test makes every figure 5 s late on purpose and compares WIN with what the book owes. In the max win round the same sum had run past the cap ($16,407 for $10,000).

## 6. Sound without ears
Everything was measured, nothing was heard by an ear before the owner's.
- First gesture a tap or a key: effects but **no music for the whole session**. The page listened once for the press going down, and the browser counts it only afterwards.
- One record crossfaded with a faster copy of itself for the bonus: two copies 1.17 semitones apart for 1.4 s. Now one copy: out, change speed while the screen is covered, in on the new place's
  first frame. A lowpass per place does the rest (the bar open, 1.5 kHz under snow, 800 Hz in the street).
- The generator refused a call with HTTP 402 although there was credit: it sets a call's highest possible price aside first. With the owner's yes Santa's snore, hiccup and burp were modelled in code
  instead, checked against published figures for real ones (from memory, not looked up again), and logged as stand-ins.

## 7. Working method
- **The last check is the whole matrix, not a sample:** 16 full rounds at seven window sizes, each with "win shown = win owed", the longest gap, the console and stuck states. It found the 2.1 s stop that no aimed
  test had, after everybody was done.
- **Measure again after the last merge.** Two of the three stops above were made by one stream and seen by none. To find the culprit, serve variants with one commit taken out and run them in turns.
- **An honest "not proven" is a lead.** The speed agent wrote that rounds were not shown to be faster and one figure was worse. That sentence led to all three faults. An agent that rounds it up to "faster" hides them.
- On a PC at 98 % load the same build had 1 to 22 % late frames. Count what others cannot add to (programs built, pixels, KB, CPU time of the page's thread) and take the longest stop, in turns.
- With the screen off (Windows' log, Kernel-Power 506 and 507) the page goes on and its timings mean nothing. A night's table had to be taken again.
- Generated tables (sizes, packed files) conflict in every merge. Keep one side and run the generator again; have the test server refuse an old one.

## 8. Not solved
- On a phone slowed four times long rounds still stop for 0.3 to 0.6 s (1 to 2.3 before).
- In whole bonuses the last pass is not proven faster: better medians, but only four of nine pairs.
- No real iPhone has run it, and no sound was judged by ear when this was written.
