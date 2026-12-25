# Slay Ride rework (2026-12-22): what we learned

`zeqpz/slayride`, branch `polish/2026-12-22-rework`. The owner's words: "it needs alot of rework ... fix everything thats making it sloppy and come off
as AI". Seven streams of agents (worlds, scenes, HUD, panels, Santa, effects, sound), then a lag pass. The full record of takes and scores is in that
repo under `docs/rework/log/`. How to run such a rework: `skills/slot-rework-takes`. Rules by topic went into the animation, performance, art and
approval skills. This note keeps the stories and the numbers.

## 1. The hands (three corrections)
1. "Santas hand often is facing the wrong way and is to large." Seven of the act drawings were left hands on his right arm. Nobody saw it because the
   page mirrors him and the sheets were judged unmirrored. Fixed by flipping about the cuff, a strap or a dial as the side asks, and one measured size.
2. "Add in the old coin toss animation back ... u could see him flick the coin in his hand." The old coin was sharp against the sky for 8 frames, the
   new one for 5 across the beard. One hop with sky under the coin, a beat, then out on frame 21.
3. "His fingers get messed up a lot and twist." Finger bones on flat drawings folded them (up to 47 degrees, triangles inside out). All finger bones
   removed: rigid drawings, swapped under a smear. The same check then showed a flame torn inside its hand's mesh, cuffs torn by blended weights, a
   sixth finger, and a fist tied to a chain.

Lesson: each fix was right and too narrow. After the first complaint about a body part, measure that part in every act and outfit.

## 2. One chain of cause and effect
- The bong: his smoke arrives, the belly fills, the number is shot up into the lip and hammered back down. Two hits, 9/10. The same number floating up: 7.
- The cracker: two tugs. The first gives nothing. The refusal sells the bang.
- The lighter's fire used to start 100-230 ms before the ember left his hand. Contact and effect are now 2-3 ms apart, because the effect waits for him.

## 3. The bonus as another place
Frame, cells, scenery, Santa's outfit, the bar's tone, music and air change on one event, under a cover drawn by the compositor. The old snow froze because
the busy page thread drew it. `world_proof.py` plays a real book and lists every state longer than one frame that mixes two worlds; the target is none.

## 4. Scenery that costs less than before
Four planes, 32 plants on Blender wind rigs, 1,800 flakes, and the scenery's share of the main thread went from about 270-340 to about 60 ms a second:
two canvases instead of seven, one 30 fps clock, flakes worked out on the graphics card, one plate instead of two 4K copies.

## 5. The bar: "keep the same simple hud ... just polish"
Same silhouette, one steel, a heavy ink line, one lit top edge. At rest it draws nothing at all (165 style passes a second before). Digits are the same
typeface set to one width, so a count no longer shakes. A white key means ON, so the hero key must not be white.

## 6. Working on one 16 GB machine
- One Chrome or Blender for timing; functional checks may overlap.
- Checks that need no browser (rig geometry, sheets drawn from the export) turned a 5 minute look into 5 seconds and were used ten times as often.
- Two servers can bind the same port on Windows without an error, and each answers some of the requests.

## 7. After the first pictures: the same evening and Engine's answer (2026-12-22 to 24)
The game is called **Holly Haze** since 2026-12-24 (front v10, math v2; repo, folder and slug still say slayride).
- **The beard, three rounds.** Weights by height, weights by colour, then a layer of its own on all twelve drawings. The owner said after round two that nothing had changed, and was right about what one could see. The first check had measured
  the skin's lean (13.2 px, then 0) and passed while the beard still looked glued on. The check now measures the swing of the tips as well.
- **Sound that nobody heard.** Music and air had been in the game for a day at -28 and -38 LUFS. +6.5 and +9 dB, longer loops with events of their own, seven Lyria takes for about $0.56.
- **Menus step aside**: the game behind them is a small blurred picture; Santa, board and bar fade out. The bonus button lost its word and got the game's own sign with a sack bursting out.
- **Text cut off on the cards before the game**, seen on Engine's v8. Our check had measured it and not failed. It covers 18 sizes now and ends with an error under 3 px of room.
- **Engine's reviewer, 2026-12-24**: the name was taken; the balance must have exactly 2 decimals and wins up to 4 without rounding, the replay included. Every landed amount had been exact. The counts between were not, and five
  currencies had no decimals. Four logo takes, $0.29.
- **Checked before it went back**: 40,320 amounts in 24 currencies, replays of the base game, all four bonuses and a jackpot, live spins, phone, social wording, yen; then one-cent spins and a replay on Engine's own v10; 1,164 of 1,164 files equal to the
  commit. The build before fails the same check. On the day this was written the game was in review, not approved.
- **The disk**: checks killed by a time limit had left 28.6 GB of browser folders. Found because Chrome refused to load pictures.

## 8. Not solved
- Late frames at 4x CPU throttle: 37-45 ms p95 against a target of 24.
- No sound here has been judged by ear yet; every pick is by measurement.
- The iPhone numbers are a model and desktop WebKit, not a device.
