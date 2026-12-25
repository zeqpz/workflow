---
name: slot-sound
description: Plan, make, place and check the sound of an HTML5 slot by measurement - hunting silent, late and wrong-material moments in recorded replays, landings by weight and material, a living room bed that never loops, tuning clips to the music's key, loudness targets per group, ducking and a limiter, phone speakers, decoded-memory savings, and what only ears can settle. Use when a slot's sound is thin, repetitive, machine-gun like, late against the picture, out of key or synthetic, when new effects or ambience are added, or before handing a mix to the owner.
---

# Slot sound, checked with instruments

Learned on Broadway on Nashville (zeqpz/broadway, 2026-12-23; `frontend/bed.js`, `tools/broadway/v4/sound/`, `tools/sfx/bar/`). **Nobody had judged it by ear when this was
written**: every number below is measured, none says that it sounds good. Always hand the owner the list in section 7.
Generating effects and music, and the synthetic tell: the sound part of `slot-animation-pipeline`.

## 1. Record the game first
Play six or seven replays (losing, small, 30x, Encore-like feature, each bonus) and log every contact the page draws beside every sound that starts. Make a table: moment | seen | heard | offset.
What it showed there:
- **Silent moments**: a tag nailed to a cell (118 times), a sign on chains, the big win's plate, every act of the bartender.
- **Wrong material**: a ticket slapped on wood rang a cash register's bell.
- **Late or early**: the paper thrown to the WIN window was a swell, loudest 530 ms after its picture; the slap's bell came 115 ms before the paper. Look at where the hit lies in the file: 34 clips began with 5 to 63 ms of silence.
- **Machine gun**: the same landing file twice running in 370 of 1,478, the same stage thud 800 times of 800.
- **Out of key**: the breaking pluck was an E flat over music in D and A.
After: every contact within about 11 ms in the middle, 0 repeats in 1,218.

## 2. One source of truth for weight
Take the weight the animation bounces the tile by. Heavier is lower and louder; only the heavy ones move the stage. Two landings closer than 17 ms are one; a material is heard at most
every 90 ms, any landing every 34. In turbo widen both and go 3 dB down. The order and pick come from the round's own dice, so a replay sounds the same.
Break sounds by what the thing was made of. Notes climb the scale of the music.

## 3. A bed that never loops
Two stems of talk, played in passes of random length from a random point, each laid over the last for 1.7 s with equal power. Chance events every 2 to 9 s, never the same twice. Things the
picture shows make their own sound at their own place: cars panned and pitched from the traffic model, a shell when it opens, the bartender's bell. The bed hushes for a chance and lifts for a win.
A crowd slowed down wails: its whistles become wavering lines near 2 kHz. Press them down; keep movement at 2 to 8 Hz, where syllables are.

## 4. Levels (loudest 100 ms as played, before the player's slider)
| group | LUFS | note |
|---|---|---|
| music, base game | -28 | cues levelled alike on file (-14, true peak under -1) |
| bed at rest | 10 dB or more under the music | -39 there |
| landings, paper, board | -26 to -28 | |
| interface | -27 and lower | nothing a finger does is the loudest sound |
| celebration | -22 | |

Chain: effects and music each on its own bus | duck on the music 3 to 11 dB, back within a second, a bigger duck never lifted by a smaller one | limiter at -6 dB | ceiling at -1.4 dB.
Cross cues with equal power, not in straight lines. Fade a sting that the next one ends; cutting it clicks.

## 5. Phones, tabs and clocks
- A phone speaker carries next to nothing under 300 Hz. Knocks that lived under 200 lost 14 to 26 dB: give each a short dry contact on top.
- A hidden tab stops the sound clock within a second and starts nothing.
- What is heard comes 50 to 60 ms after it was sent (`outputLatency`, far more on Bluetooth). A crowd nodding to the beat must count from what is heard.
- Muted means nothing is started, not that it plays at zero.

## 6. Memory
Decoded audio is what counts: 44.5 -> 31.2 MB on desktop (the bed adds 4.5, 6.3 with the roof's) and 13.9 -> 9.9 on phones (plus 0.7 to 1.2) by leaving out clips nothing plays, keeping only base and intro music decoded, loading the bonus's bed when the bonus is won and
dropping it afterwards. Grep the sound table for names nobody calls before adding files.

## 7. Say what ears must settle
Does the talk sound like people or a texture; is the whistle a person; do the climbing notes charm or tire after a hundred spins; is the bed felt or missed; headphones, a real phone, Bluetooth. And name what
deserves a real recording: bar talk, car horns, a two-finger whistle, a beer tap, banknotes.

## From another game: Mr. & Mrs. Claus (2026-12-23)
Measured, not judged by ear either. Stories: `research/mrs_claus_rework_2026-12.md`.
- **No music all session on phones** when the page listens once for the press going down: the browser counts the gesture only afterwards. Try again on every press, lift, click and key until the context runs, and again if the phone takes it away.
- **Sounds on timers of their own are late** behind a busy task (up to 0.39 s on a tumble). Let the clunk that is drawn play its sound; plan whooshes ahead on the sound card's clock, less the file's own delay.
- **A crowd has a limit**: 7 landings, 6 pops, 4 thuds at once, every further one softer; the oldest gives way with a 20 to 30 ms fade; a fanfare never gives way to a tick. Most sounds at once 36 -> 20, an avalanche -9.8 -> -17.6 LUFS, a small win unchanged.
- **Limiter** at -4 dB, 20:1, and a soft corner nothing passes at -1.2 dB. Measure with both sliders at 100 too.
- **The music makes room by the lowest wish, never the product**: near miss .5, fanfare .4, win screen .5, .26 on a mark.
- **One record, other places**: don't crossfade it with a faster copy of itself (1.17 semitones apart for 1.4 s). One copy: out in 0.45 s, change speed while the screen is covered, in on the new place's first frame. Then a lowpass per place: open at home, 1.5 kHz under snow, 800 Hz from the street. Choose
  the corner on the record itself: 4.8 kHz changed nothing, because nothing of it lives up there.
- **A win that climbs**: each mark has a blow, heavier each time, and throws something of its own. End the ticking by the count, not by the clip's length: within 30 ms of a click.
- **Memory**: hold the record once (75 -> 48 MB decoded), one channel on phones (24 MB).
- **A hidden tab** stands still and starts nothing.
- **Voices and bodies without a recording** (snore, hiccup, burp), only with the owner's yes: model the source (a train of openings, each a little early or late and stronger or weaker; breath let through while it is open; five resonances that move), then the game's room. Check against published figures for real ones (look them up), and
  see that the check turns down wrong sounds (a cork is no hiccup). Log them as stand-ins with the exact way to swap a real one in.
