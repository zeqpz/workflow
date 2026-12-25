# Juice Dojo, the rework (2026-12-22 to 24): what we learned

`zeqpz/gojojuic`, branch `rework/2026-12-22`. A canvas fruit-slicing slot, no character. Seven streams (juice and light, fruit, feel, rooms, screens, HUD, how to play), then two days of the owner's
own corrections. Engine fronts v13 and v14. Takes and scores: `docs/rework/log/` in that repo; the owner's words: `docs/rework/BRIEF.md`. The rules went into the skills; this note keeps the story and
the numbers. It replaces parts of `juice_dojo_polish_2026-12.md` (marked there).

## 1. What the owner sent back, and what it really was
| said | was |
|---|---|
| "make sure our fruits never fall straight down it seems we still have old code" | right: the throw from below was new, but bomb waves, skipped waves and reduced motion still took the old drop. And fruit let go fell in columns. Both gone; the old code deleted, not switched off |
| "when the bomb drops it should get thrown up" | the same old path |
| "if you spam skip sometimes it trys to skip the entire bonus" | one press set a flag that was only cleared when the round ended, and a bonus is one round. Each wave clears it now, and presses less than 280 ms apart count as one |
| "make the win numbers still appear even if your skipping" | a skipped wave threw its figures away at once, and so did reduced motion. They show now, on a clock of their own (real time), long enough to read |
| "make the scroll roll open and close correctly" | paper edge and rods were separate CSS transitions and drifted apart; and the round's speed took the paper away half rolled |
| "make sure it fits ... the text falls off the edges" | the words fitted the paper's box but stood under the rod |
| "edit the font to look like hand written", then "use this font ... we already have it" | the first answer, a handwriting font, was wrong. They meant the game's own lettering, made to look inked |
| "get rid of the splash thats on the wall" | two rounds of work on wet wall stains, taken out |
| "make the pillars with the golden dragons more in focus" | the lens blur that made the room recede also blurred its best drawing |
| "use the hud our slayride game uses" | the same bar, not one inspired by it. A lacquer repaint that had scored 9 went into the bin |

Pattern: **twice the owner described an old code path that nobody had looked for** and work of ours that had scored high went (the lacquer bar, the wet wall, the handwriting), because it answered a question they had not asked.

## 2. Juice as particles beats juice as film
Three ways, filmed in the same round: Blender films of real liquid 4 of 10, a film for 0.2 s and then particles 5 (two liquids at once), particles joined by breaking links and lit as one surface on the GPU **9**.
A film ignores where the blade went and never lands on anything. Particles go with the stroke, tear into strings and drops and hit halves and bar.
- 3,600 particles on a desktop, 1,300 on a phone. Script about 1.2 ms a frame, picture 2.2 to 3.4 ms on an integrated chip, 0.4 ms in the phone tier. The film stays as the fallback without WebGL 2.
- What made it look wet and not plastic: one colour from thin to thick, light gathered on the far rim, two lantern mirrors, yellow lifted in shade (it went mustard), clear juice for lemon and apple.
- Rows of a sheet must be staggered: the crown showed a square net where it tore.
- The bomb: one shock wave that reaches each fruit in turn. A 24-picture film scored 2, GPU gas eaten from its creases 9 (1.3 to 1.9 ms).

## 3. Fruit you would eat
Flat discs scored 2 to 3. Fourteen faces were modelled from how each fruit grows (seeds, chambers, fibres), shaded by relief, with a film of juice that mirrors one window: 8 to 9. Learned at game size only:
small seeds go grey at 70 px, yellow goes olive as soon as it is shaded (flatter shade, more light from inside), true botany can read as the wrong fruit (a pineapple cut lengthwise is a squash).

## 4. A lens over the board
- **Motion blur**: each fast body drawn 11 times along the path it really covers while the shutter is open (.82 of a 60th of a second), added in equal shares; 3 copies on phones, 5 when the frame rate falls. The shutter runs on game time,
  so slow motion is sharp. Figures and badges are never smeared.
- **Glow**: a small copy of the picture, only what is bright or burning kept (white coconut hardly counts), softened at three widths, laid over as light. On phones only while something flashes.
- **Depth**: blur baked into the room, never live. The far wall 2.6 px at 1200x675, pillars 1.25 at first and then none at all: whatever an owner would show a friend stays sharp.
- A governor watches the frame time and steps all of this down fast and up slowly.

## 5. The player's own blade
"Add it where you have a chance to swipe it on phone or click it on pc ... if you dont click it automatically does it for you". The round holds before each cut: 1.5 s, 0.9 in a frenzy, half in turbo, 0.6 once a player has let it pass three times;
never in a replay, in autoplay or while skipping. A stroke chooses the moment and the direction, never the result, and the rules text says so. A stroke a moment too soon still counts. The hint (a grey half-clear finger or mouse, Fluent Emoji, MIT)
shows in the first two rounds with something to cut and never again.

## 6. Ink on paper
`tools/ink_letters.py` bakes every letter of the game's font once in brush ink: rough edge, dry strokes, paper showing through. 260 KB for figures, two letter colours and a grain tile. `game/ink.js` lays the pieces over the live text, which stays for width and screen readers.
Rejected: a live mask on moving figures (redrawn at every count), a handwriting font (another voice than the game's).
On the way: the font lists 655 characters and draws 149. The pound, the yen, the percent sign and dashes had come out as **nothing** wherever that lettering used them (`tools/empty_glyphs.py`).

## 7. Sparkles on the pillars
The drawing had four painted stars. "Animate these" meant taking them out first: gold closed over them with its own grain, the dragon's nose traced by hand where a star had lain on it, the outline cut anew. Then live glints: at most three a pillar, two on a phone,
each time another spot of a hand-picked list, open fast, flicker once, die slowly; more and larger while a win comes in.

## 8. Numbers
Loading and bar were measured on 2026-12-23, before the owner's last corrections.
- First picture on 10 Mbit 3.5 s -> 0.16 s; plates 18.9 -> 13.0 s; first load 19.0 -> 10.2 MB. Scene, win and bonus art 3435 -> 1671 KB.
- The bar at rest 153 style recalculations a second -> 0. The ways into the bonuses: longest stop 272 -> 95 and 440 -> 105 ms.
- Round length within 3 % of before, although every beat was redone.
- Last build: 23 replayed and live rounds, 131 bar views, 228 screens, 38 views of the papers, blade tests by mouse and touch: 0 faults left.
- Engine v14: 376 files, 133 sent in 156 s, all verified.

## 9. Faults only a test or a film found
- An information scroll warmed unseen took the taps meant for the bar: its tabs set `pointer-events: auto` for themselves.
- `enter_game()` in the test driver clicked the opening screen away once and said nothing if that came too early: whole sweeps ran behind it and passed. Now the check makes sure the screen is gone.
- The bar comparison "equal to Slay Ride" had measured columns, not text: the balance stood 6 % too large.
- When pictures took longer than 1.5 s the cut opened on the old room for a second. No number showed it.
- Glints sat on the wrong side of a mirrored pillar: the side had been stored in `box.dir`, a built-in property of every HTML element that throws away what it does not know.
- A replay's amount in micro-units showed a $1 bet as $1,000,000.
- A test called figures cut off that it had read at their raw anchor, not where they are drawn.

## 10. Not known
No real iPhone or Safari, no ear on the sound, frame times on a phone not measured.
