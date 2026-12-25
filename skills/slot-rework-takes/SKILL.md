---
name: slot-rework-takes
description: Rework an existing slot front end that looks sloppy or "AI made" with a team of agents, one element at a time, several real takes each, scored and the best kept - the brief, how to split the streams so agents never touch the same files, the 10-point score, the list of tells to ban, reusable prompts, and the order of merging and testing on one machine. Use when an owner or an Engine reviewer says a game feels generic, unpolished, uneven or AI generated, or asks to "redo it several times and pick the best".
---

# Rework a slot in takes

From the Slay Ride rework (2026-12-22): seven streams, about 60 elements, every take scored in a log. Code and logs are public:
zeqpz/slayride, `docs/rework/` (BRIEF.md, log/*.md, craft/*.md). Numbers and stories: `research/slayride_rework_2026-12.md`.

## 1. Look before planning
1. Capture the game as it is: every screen, every bonus from Start to the end, as timed contact sheets (`tools/slayride/qa/capture.py`).
   Stills hide what is wrong; a sheet with milliseconds shows the frozen half second and the pop.
2. Write a table: where | what reads as sloppy. One line each, naming the thing ("flat yellow discs for coins"), not a mood.
3. Paste the owner's and the reviewer's own words into the brief. They outrank every concept picture made later.

4. Find the one sentence every stream can test an idea against ("a beach where somebody is always up to something"), and give the main
   feature an actor: somebody on screen who does it. It answers "the character is static" and "the bonus is only a colour" at once.
5. List what must stay, in the owner's words, next to what must change. For a character, write the limits in plain words and name the files.

## 2. What reads as AI or sloppy (ban it in the brief)
- A gradient or glow blob standing in for a drawn thing: fire, smoke, coins, light with no source.
- Web panels: rounded see-through boxes, backdrop blur, 1 px borders. System fonts, emoji.
- One generic motion on everything: every symbol lands with the same squash, wins with the same pop, leaves in the same shatter.
- Everything starts or stops on the same frame; whole groups fade in together; linear motion.
- A bonus that is the base game in another colour. Stretched pictures. Magenta or white fringes. Words drawn on an effect.
- **Hands**: too many or too few digits, a left hand on a right arm, bending rubber fingers. Count them on every picture (see `slot-animation-pipeline`).
- Secondary screens (rules, menus, replay card, errors) a level below the board. Reviewers open them first.

## 3. Split the work so nobody collides
- One stream = one git worktree and branch = its own files. The brief has a table: stream | owns | never touches.
- A shared file (`index.html`) gets small, regional edits only; new code goes in the stream's own file.
- Put the seams in code before the streams start: one attribute for the current world (`<html data-world>`) and three events
  (`will` load and decode, `cover` swap now, `did` let go). Everybody else only reads them.
- A cue bus does the same for everything else: the round emits `spin, tease, win, tumble, hit, spinEnd, trigger, world, show` once, and
  scenery, characters, bar and sound listen. A listener's fault is caught, so it never stops a round.
- One agreed list of sound names on day one (`slot-sound`). Unknown names are silent, so nobody waits for the sound stream.
- New assets go in the stream's own atlas file. Rebuilding a shared atlas is a merge fight, and its old half stays on the card.
- Order that worked: four picture streams side by side, merged; then sound, loading, sizes and the phone tier.
- A 16 GB machine takes one Chrome or Blender for measuring at a time. Functional checks can share it, timing runs cannot.
- No agent pushes or uploads. One session merges, reruns the generated tables, tests the merged build, pushes.
- Merge early: half the late bugs were at the seams (the board resized as a win screen left; Santa's old drift under new feet).
- Give the measured place of every fixed thing (frame, bar, sign, buttons, counter: x, y, w, h) in the brief, or two streams put things in the same spot.
- A shared tool (a painter, a light) has ONE owner who commits it first; the others import it. A merge conflict in it is settled by taking the owner's version whole.
- **Judge overlaps and speed only on the joined build.** A picture from one stream's branch still shows the other streams' old work: a "sign cut by the frame" there was long fixed.
- **Taking out old markup needs a check of every id the scripts ask for** against the page as it was. The bonus menu's commit had silently removed the studio ident and the replay window.

## 4. One element: the loop
1. One line: what must this say to the player? ("this whole column is now xN")
2. Two to four real takes: another staging, order or timing. A tweak of a number is not a take.
3. Capture each at game size with real frame times. Look at every sheet.
4. Score 0-2 on each: reads in one second at game size | fits the game's world | weight and timing | belongs to this moment | no AI tell.
5. Keep the best and log it: take, score, one line why. **Under 8 of 10: redo.** Log the rejected ones too, or the next agent makes them again.
6. Commit that element before starting the next.

Where takes paid off: a refusal before the bang (two tugs on a cracker beat one long pull, 9 to 6), one chain of cause and effect (the
number is the hammer), and exits by material (fur, glass, gold, paper) instead of one shatter for all.

### A second round: "it lacks detail, it looks pixelated"
The first rework can be the cause: a pass that flattened every painting for unity took the grain, shine and soft shade with it. Compare what ships with the masters first, then follow `slot-painted-detail`.
Do not polish the flattened picture. Expect the owner to widen the order while you work ("Rebuild the normal scene with more detail too"): add a stream, do not stretch one.

## 5. Prompts that worked
**Worker brief** (fill the brackets):
> You own [stream]. Read docs/rework/BRIEF.md in full, then the log of the stream before you. Work only in [worktree] and only in the
> files the table gives you. One element at a time: say in one line what it must tell the player, make 2-4 real takes, capture each with
> capture.py, look at every sheet, score them by section 5, keep the best, log take, score and verdict, commit. Under 8/10 redo it.
> Results come from the book: never change, hide or delay one. Do not push or upload. Finish with: what is better (numbers), what is
> not done, what you could not check.

**Judge** (give it the sheets and the brief, not your opinion):
> Here are takes A-C of [element] as timed contact sheets at game size. The element must say "[line]". Score each by section 5 with one
> reason per point lost. Name the frame where it goes wrong. Do not average: pick one, or say "redo" if none reaches 8.

**AI-tell sweep** (after each merge):
> Walk through every screen at 1200x675 and 390x844. List only things a player could point at: file, screen, moment in ms, what is
> wrong, how it should look. Skip anything that is a matter of taste.

## 6. When the owner corrects a take
- The owner's sentence replaces the brief's paragraph, the same hour, word for word. Four corrections were "simpler": the bong's shading, the
  bar, the panels, the numbers. Try the plain version first.
- "The old one was better" is about ONE quality. Find it in the old frames (the coin lay sharp against the sky for 8 frames; ours for 5),
  then rebuild that quality in the new pipeline.
- After a fix, look for the same fault everywhere. A complaint about one hand was true of seven.
- **Your score is not the owner's taste.** When the owner names a reference ("the HUD from our other game"), the faithful version in this game's
  colours is take one and gets shown, even if the score prefers another. We kept a cleverer bar (10 against 6) and built the asked-for one a
  day later.
- "Keep as is" is an answer. Write it into the log, and do not ask again.
- A bug the owner sees and your checks do not means the check plays too politely. Reproduce it first, make it a script that fails, then fix it.
- An owner may drop a whole point of a review ("ignore the character part but make the background feel like the character"). Then the background needs a character's care: acts, answers to the game, somebody in it.
- Show a picture of the running game when asked how it goes, and at each finished part. Words about art settle nothing.
- **"It still does X" is nearly always true, on a path you did not open.** Search every branch that can show the thing: skip, turbo, reduced motion, resume, replay, the bonus, its bomb, the intro cards, the how-to box, menus. Then delete the old code, do not switch it off.
- **"Use ours" means the same thing, not something in its spirit.** A bar repainted to suit the game had scored 9 of 10 and was thrown out for the other game's bar as it stands. Measure text against text: "equal" was wrong once because columns had been compared.
- **A high score does not outrank one sentence.** Wet wall stains, two rounds of work, were gone the day they were seen. Write a removal into the brief as a rule, with the date and the words, so that no stream brings it back.
- A sentence with "and also" holds several orders. List them, tick them off one by one, and answer each in the report.

- **"Nothing is changed"** has two causes. First make sure the owner's test copy serves the new build (say the address and what to look at). If it does, stop turning the same knob: two rounds of better beard weights changed
  nothing one could see; making the beard a layer of its own did (`slot-animation-pipeline`).
- **Take the owner's guess at the cause seriously.** "Make the beard a sep layer will probably work best" was the right design, and it came from the one who had looked longest.
- **The plain wish hides a rule.** "It doesnt need to say bonus on the button": the picture has to say it. We let a sack burst out of the game's own sign; the word stayed for screen readers.
- **Look at the finished picture at full size** in every pass. A contact sheet hides a 1 px line, a 5 px list and a sixth finger.

## 7. One PC, several agents (what went wrong in one night)
- **One lock for every heavy program.** The Chrome driver and Blender take the same lock file (`locked.py`). Agents wait in line; for flat things pick a way that needs neither (numpy relief).
- **A nearly full disk is dangerous.** Memory pressure grows the page file; the disk hit 0 twice and pictures being saved can be cut short. Look at free disk and memory before each long job and wait below a limit. Git's own
  housekeeping can write a second copy of a large repository (`git config gc.auto 0` for the night). Verify with `git fsck --connectivity-only` afterwards.
- **Windows refuses to overwrite a file somebody has open** (Errno 22): write to a temporary name, then replace, with a few tries.
- **A stopped comparison leaves its Chrome behind.** Stop only what you started, by process id; other sessions' browsers look the same.
- **Killed checks fill the disk.** A check stopped by a timeout never deletes its browser's profile: 645 folders, 28.6 GB, drive C: full, and Chrome answered with ERR_INSUFFICIENT_RESOURCES. `python tools/cdp.py leftovers` lists them,
  `--delete` clears those no Chrome has open; Chrome itself now ends with its script. Run long checks in the background, never under `timeout`.
- **A red result while other checks run is a question.** One frame held for a third of a second read as a wrong amount. Run that one alone; then believe it, whichever way it falls.
- **Several sessions in one repo**: each its own worktree and branch, `git fetch` and rebase before pushing, never force. Tell the others in one message what you cover.
- Late repairs laid straight into a finished picture must also go into its script, and the log must say the script has not been run since.
- An agent's report is not proof. Look at its pictures yourself, in the joined game.

## 8. The seams, after the merge
Every stream had passed its own tests. These only showed in the merged game (Coconuts, 2026-12-23), so look for them on purpose:
- the same figure under two names (WIN, TOTAL WIN) at two moments;
- a total that leaves out what the opening spin paid, or the same money cheered twice (closing screen, then BIG WIN);
- the board after a maximum win, which ends a round in mid-tumble;
- pictures nobody draws any more, still loaded;
- a file that fails to load once: is it asked for again, and what does the player see if it never comes?

## 9. Before calling it done
A check is worth having once it has failed on purpose (`textfit.py --break "CSS"`). It reads screens standing still: a fault that lives only in a movement needs a film, and a fault of taste needs an eye.
`stake-approval-checklist`; every bonus from Start Replay to its end with the console open; seven window sizes; reduced motion; the
social wording check; phones by touch; a 60-round soak. Say what was not measured.

## 10. What the Mr. & Mrs. Claus rework added (2026-12-22 to 24)
Seven streams, a polish round, two speed passes. Stories: `research/mrs_claus_rework_2026-12.md`.
- **Ask the art question first**: may the existing drawings be changed, may new ones be made, with what? The owner's answer came after four streams had finished; all of it was made again.
- **Section 0a of the brief: the owner's later words, dated, "they win over everything below".** Change the brief the same hour and tell every running stream.
- **Take withdrawn work out completely** and check it byte for byte against the original commit. Write "withdrawn, owner's word" in the log, so that nobody brings it back.
- **Turn a rule into a script** when more than one agent must keep it (`tools/art_guard.py`, a wording check, a size-table check that fails when it is old).
- **The lock of section 7, ready made**: `cdp.slot()` in `tools/cdp.py` hands out n places per kind for the whole PC and takes back those of a process that died.
- **Generated files conflict in every merge.** Keep one side, run the generator again.
- **Names collide at the seams**: two streams both had a `.wsign` and a `.wboard`. Give each stream a prefix in the brief.
- **After the last merge, three checks, in this order:** (1) the whole matrix: every mode, base, every bonus, max win, at seven sizes, reduced motion, "win shown = win owed", longest gap, console, stuck states; (2) speed again, against the build before; (3) one round as the slowest machine sees it (every flying figure 5 s late).
- **Read reports for what they do not claim.** "Not proven, and one figure is worse" was the most useful line of the whole rework.
- **Look for leftovers of older versions** in the corners nobody opens: a plain text banner before the drawn sign, another symbol's drawing with reduced motion on, a symbol of an old set rushing past in the reels, a first board that pays or stands in stripes.

**Owner's sentence to work order** (what one line meant):
| said | was |
|---|---|
| "his chair is overlapping and it doesnt blend correctly" | four faults: where the feet stand, the painting's own stool beside his, a tap behind his bottles, no room light on him |
| "copy the hud from our [other] game" | the same bar to the eye (side by side on a blank page no pixel differs by more than 8 of 255), only labels, bet logic and wording of this game |
| "lots of unique animations" | acts with a cause, an answer from the partner, none of the last six again |
| "get rid of the characters on mobile" | nobody there, also when an open window shrinks to phone size, and something else for the empty wall |
