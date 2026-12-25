---
name: stake-approval-checklist
description: Pre-submission QA for a Stake Engine (engine.io) game - the frontend, RGS, layout, art-quality and math items reviewers check and the common rejection reasons ("poor animations", "poor bet UI bar", "low quality assets", generic AI art). Use before uploading/publishing a build or requesting approval, or when triaging a reviewer's rejection.
---

# Stake Engine approval checklist

Compiled from reviewer feedback in the engine.io Discord (2025-2026) and https://stake-engine.com/docs/approval-guidelines . The reviewers' own list (52 items on 2026-12-24) stands on each game's Approval page, tab Guidelines, for whoever is signed in: walk it there too; this covers what has been reported. Rating bar is 6.0 points; ratings are subjective and resubmission is allowed.

## Load and console
- [ ] Loader: the Stake Engine loader GIF is NOT required since Oct 2025 (older threads say it is). A fast, light branded loader; menus/paytable must not visibly lazy-load (reviewers flag it).
- [ ] Zero console errors/warnings on load, spin, bonus, replay (favicon is the classic one; end-round misuse is another).
- [ ] No external requests at all: fonts, scripts, analytics, KTX2/Basis transcoders bundled. Engine's CSP reaches only the game folder and its RGS hosts and cannot be extended; Google Fonts technically pass it, but reviewers flag them. (`eval`, `blob:` scripts and WASM are allowed; `blob:`/`data:` audio is not. Full header: slot-frontend-stack.)
- [ ] Relative paths only (`base: "./"`; `<img>` in rules/paytable too).
- [ ] Build size: aim 10-20 MB, worry above ~30-50 MB. No duplicate asset loads (check the network tab).
- [ ] The loading screen waits only for the first screen (not every animation clip), its bar moves by bytes and never parks at 99%, and it cannot hang (a cap). Test a COLD load on a throttled 20 Mbps link: ~10 s is fine, 22 s with the bar stuck was flagged "bugged".
- [ ] The loading screen carries NO copyright line ("© 2026 Studio · All rights reserved") and NO Engine disclaimer ("Malfunction voids all wins..."). Engine's review of 2026-12-03: "it is enough to have it in the Game Info". Studio wordmark and loading bar only; the disclaimer stays in the rules/Game Info. The whole studio family shared that loader, so fix every game, not just the one flagged.
- [ ] The cards before the game at every size, measured: at 1200x675 and on phones 384 px wide or less a last line ran out under the drawn edge (found on Engine, 2026-12-22). Our own check had printed the number and
      passed. A check has to END with an error (exit 1), or nobody reads it.
- [ ] The intro/feature screen: "Click to play" sits under the feature boxes at every size (it was pinned to the bottom and covered the third box in Engine's launcher, ~800x880); the column shrinks to fit rather than overlapping or scrolling.

## Layout (reviewers test every one)
- [ ] Desktop, mobile portrait, mobile landscape, Popout S, Popout L - no clipping, no forced rotation, safe areas (mobile Chrome bottom bar).
- [ ] Huge balance strings fit Popout-Small.
- [ ] Use Stake Dev Tool's multi-resolution view, a 7-iframe harness, or `tools/popout_probe.js` (headless, measures what is cut off).
- [ ] Popouts are a DESKTOP page with a small iframe, not a phone. Test them in a plain desktop viewport (headless Chromium, `isMobile: false`). The Claude browser pane's `resize_window` below 768 px wide emulates a phone (mobile UA + touch), so the game takes its phone tier and the shots don't show what the reviewer sees. Last check: the launcher's own Screen menu on the published build (see `stake-engine-publish`).
- [ ] Popout S (400x225), the bonus-buy panel (rejected 2026-12-03: "the Play buttons ... are cut off on the right side, and the cost text ... is partly hidden behind the Balance and Bet bar"):
  - A panel laid out at window width and then scaled to fit the height ends up half the window wide, with ~107 px cards, too narrow for price + button.
  - Fix: when the height is what limits it, lay the panel out WIDER, then scale. Binary-search the width where the height and width limits meet (Shark Drift: 380 -> 669 px, scale .53 -> .556, cards 206 px).
  - Give the card picture a FIXED height there: an aspect-ratio picture grows with the card and the panel never gets shorter.
  - Let a card stack its button under the price when they can't share a row.
  - Check at the first bet, at the TOP bet in a long-figure currency (CNY: `CN¥400,000.00`), and with a card armed (CONFIRM). Leave a visible gap above the bar.
- [ ] Popout S, the intro/feature cards: cards sized by an aspect ratio came out ~74 px wide. The words were cut off mid-line, and the icon and a two-line title were cut off at the top. In a landscape window <= 320 px tall, drop the aspect ratio: the cards share the row and fill the height between the title and "Click to play". Use a small icon (~30% of the card's height), a 10.5 px title and short words at >= 10 px (Shark Drift: 115x130 px cards). Every card keeps its picture, title and words at every size; never hide the words to make room.
- [ ] Every screen's words by machine, at six sizes, in the longest languages (German, Russian) and in social wording: cut off, ending in dots, over the printed edge, on another control, under 6.4 px. By eye alone we passed a
      cut "Total Bet Cost" in four languages and 5 px words at 400x225. Example: zeqpz/broadway `tools/broadway/v4/hud/textfit.py`.
- [ ] Popout S, the rules/Game Info panel: its close button must not sit over the text. It floated over the paytable in Shark Drift v2's launcher at 400x225 (seen 2026-12-03, not yet flagged by a reviewer).

## Round / RGS (see the stake-rgs-integration skill)
- [ ] Bet ladder/min/max/default from RGS; mode maxBet respected; buy/ante cost valid.
- [ ] Every launch and every refresh with no round open opens on `defaultBetLevel` (no remembered bet), even when the balance can't cover it (rejected 2026-11-16 and 2026-11-17).
- [ ] Bonus buys work under GC: `gameModes[].maxBet: 0` is no cap, never a hidden or "lower the play" card (rejected 2026-11-15/16).
- [ ] Autoplay can always be stopped, also when the balance can't cover all its rounds; it needs only the next round covered (rejected 2026-11-16).
- [ ] **Money** (reviewer, 2026-12-24): "the balance is always displayed with exactly 2 decimal places, while all win amounts are displayed with up to 4 decimal places, without rounding or truncating ...
      including the replay". In every currency (yen and won had none), and on every frame of a count, not only where it lands. `tools/money_check.py`; the fix: `stake-rgs-integration`.
- [ ] Shown wins match payoutMultiplier x bet for ~10 wins per mode, at a one-cent bet too.
- [ ] Win credited after animations; end-round only on active rounds.
- [ ] Resume mid-round restores the event AND its bet.
- [ ] Bet Replay: no session, betting UI disabled, deterministic visuals, and the replay window shows Mode, Base Bet, Cost Multiplier, Total Bet Cost, Payout Multiplier, Total Win, with Start Replay before and Replay Again after the round. It respects `lang`.
- [ ] Social mode: the full jurisdiction table plus inflections, mode names free of buy/bet/pay and identical in game, replay and math, replay window clean, XGC/XSC without "$", English only. Scan every screen's text and attributes with an XGC wallet (see stake-rgs-integration).
- [ ] RTP + max win per mode shown in rules.
- [ ] Fast/turbo and autoplay (if present) behave; space-to-spin doesn't double-fire.

## Don't ship this (real bugs players/reviewers reported, Aug-Nov 2026)
- [ ] Spin spam / turbo toggled mid-round never queues extra `/play` calls; one round in flight max.
- [ ] Spin = slam-stop (second press stops reels); keyboard (space) gated on game state - never starts an unstoppable autospin after a bonus.
- [ ] No symbol is ever left behind or stays blurred: press the next spin 0-700 ms after each round, normal, rapid and with Skip, then count what is
      drawn against the grid (Coconuts shipped this bug: 94 left behind in 24 rounds).
- [ ] The win figure has one name from the trigger to the closing screen, includes what the opening spin paid, never goes down, and the same money is
      not cheered twice (TOTAL WIN, then BIG WIN).
- [ ] After a maximum win, which ends a round in mid-tumble, the board stands whole again.
- [ ] A file lost on the way is asked for again; if it never comes the player reads a message instead of an endless bar.
- [ ] No invisible overlay/tooltip/div swallowing or passing through clicks; bet +/- never starts spins.
- [ ] Bet display shows the TOTAL cost per spin incl. ante/enhanced modes; ante stays on after features.
- [ ] No "$" or money words on stake.us/social; GC/SC bet controls tested separately.
- [ ] Fixed-precision win formatting (no float tails), 0.01 bets OK.
- [ ] Info screen RTP/max win generated from the math config (FE drifted after math updates).
- [ ] The bar's WIN only ever goes up during a round. `updateTumbleWin` carries the SPIN's win so far, not the round's: shown as it comes, the figure fell back at every tumble of a bonus (196.70 to 10.80) on a published
      build. Add it to what the round had when the spin began, and let the replay test fail if the figure ever falls.
- [ ] Every number on posters, cards and signs holds for EVERY way into the feature. "17 free spins" on a buy card was wrong for about a third of our practice buys, which gave 10 or 12: write "10, 12 or 17".
- [ ] A word and its picture agree (a card said Gold Record over a bronze disc), and a feature has one spelling everywhere (Xtreme / Extreme).
- [ ] Open a big win in the first seconds after loading and right after a window resize: a rehearsal still running can take its canvas, and the win comes up empty.
- [ ] Rules text matches the books exactly ("guaranteed" claims, mystery odds); max-win rounds play out fully and are replay-tested by book id.
- [ ] A forked game's phone tier actually switches on: `html.mob` on an iPhone UA. High Peaks v14 read `window.MOBILE` but nothing set it, and it crashed on Engine's iPhone 12 (2026-11-30). Budget: see `slot-ios-webkit-memory`.
- [ ] The phone tier played by a real touch (`Input.dispatchTouchEvent`, not `.click()`): after a win screen the bar still takes a finger, every win clip the game asks for plays, and a bonus's counter doesn't fire hundreds of picture requests (High Peaks, 2026-12-01: all three nearly shipped).
- [ ] Turbo doesn't stack/restart looping audio; skippable celebrations ("tap to continue" works); skip doesn't jump past all big-win stages.
- [ ] Resume dismisses intros correctly and restores the round's bet.
- [ ] Mobile: readable UI (no "UI for ants"), counters visible, board survives opening menus / tab switching / fullscreen toggles / context loss; no black bars.
- [ ] Symbols never visible outside the reel mask; text not clipped by borders; nothing pops in before the intro click; no 404s on the CDN build.
- [ ] Long session (30+ min, 500 spins) has no memory leak or slowdown; iPhone spam-press doesn't freeze.
- [ ] Safari: no VP9-alpha WebM (unsupported) - provide a fallback; no single oversized atlas (iOS crash).
- [ ] iPhone 12 (the reviewers' phone, iOS 18.6.4): no reloads ("the page repeatedly reloads", "crashes during the bonus and again after reloading" = WebKit killed the tab for memory; rejected on three games 2026-11-16/17) and no lag. Ship a MOBILE tier (`slot-ios-webkit-memory` skill; the lag side in `slot-frontend-performance`): zoom-fit #app, no character or living background, one phone-made background, no idle wanders, tier-aware preloads. Check the WebKit memory model and frame times in iPhone emulation, and play a round in Playwright WebKit.

## Capturing your own build for review (lessons, 2026-12-17)
- **Fresh session per run.** A local mock RGS keeps an unfinished bonus per `sessionID`: a capture that reuses
  `sessionID=test` boots straight into a resumed bonus, whose intro covers the game. Use a fresh id each run.
- **Wait for the late-load queue.** A game that loads extras after the first screen (bonus art, letter images,
  plates) shows gaps in a capture taken too soon: missing letters, a blank paper, no plate. Load the queue's URLs as
  `Image`s first, then judge the art. Separately, ask whether a player who buys a bonus at once would see the same
  gaps.
- **Shoot a win popup twice.** It counts up through the tiers (BIG -> MEGA -> EPIC), so shoot at ~3 s and again
  later. A single shot at 6.5 s missed a BIG WIN that had already closed.
- **Shoot every size the reviewers use:** 1200x675, 400x225 (pop-out S) and a 375x812 phone, for the intros, every
  win tier and the bonus scenes. 400x225 is where text-fit floors and tall headlines break.
- **Check every asset path and the console.** Grep every `assets/...` path the page and its scripts name and check
  each file exists. Log responses >= 400 and page errors in the capture. A stale stylesheet fallback was a 404 the
  eye could not see.

- **Is the test looking at the game?** A helper that clicked the opening screen away once, too early on a busy PC, let whole sweeps run behind it and pass. Make sure the screen is gone before the first check.
- **Measure what is drawn**: a figure's drawn place, not its anchor; text that stands still in three looks running, not text on its way in or out.
- **A random spin in a test may draw a bonus of several minutes.** Use a fixed book, or start afresh when the round runs long.
- **Tools move the mouse.** Taking a picture in the middle of a touch can send a stray `pointermove`. Take it before or after.
- **Skip, hammered**: a flurry of presses in a bonus must not lose a wave's win figure or run on into the next waves.
- **Every currency on every lettered screen**: a display font can draw a pound sign, a yen or a dash as nothing (`tools/empty_glyphs.py`).

## Rules / info screen
- [ ] Per-mode RTP and max win, paytable, feature explanations, jurisdiction disclaimer.
- [ ] Paylines/clusters identifiable; per-line amounts shown individually.
- [ ] A page that shows every button of the bar as it looks there and says what it does, next to the paytable and the rules.
- [ ] Every text of every screen fits: a script opens all screens at all sizes in USD, XGC (social words) and CNY (ten-digit balance, highest bet) and
      fails on text that is cut, covered, outside its box or under 9 px (7.5 at 400x225).

## Art & animation quality (most common rejections)
Dashboard rejection text quotes reviewers: players would place "1-2 bets before losing interest", "generic AI assets (standard fonts, gradients, emoji icons, border effects)", missing bonus features. "Poor animations" in practice means: every symbol needs its OWN land + win animation, the mascot must animate smoothly (low-fps idles get "Character animation is low framerate"), the background must not be fully static ("too static"), and bonuses must not all play the same. Resubmit needs a 3-day wait and is scored from scratch; a re-rate can be requested immediately.
- [ ] "Lacks detail / pixelated / script made", objects overlapping, signs cut by the frame: see `slot-painted-detail` (cause first, then the layering rules).
- [ ] Coherent art style; symbol hierarchy readable at a glance; enough gameplay depth (reviewers penalise thin features).
- [ ] Lobby tile (3:4) and cover (16:9): "a single main character in the Key Focus Area on a bright background with no dark edges" - a tile with two characters was rejected 2026-11-16. See `stake-engine-publish` for the Media Editor.
- [ ] Bet bar: clear, standard and usable - heavily custom-themed bet bars have been penalised; fps lag is penalised.
- [ ] Polished symbol animations (land, idle, win), bonus transitions, win modals with motion, a good bet bar.
- [ ] No "generic AI" tells: stock gradients, default fonts, emoji icons in the HUD, glow-border cliches. Use custom bitmap fonts and icons.
- [ ] Original SFX (reviewers recognise reused sounds).
- [ ] The character has varied acts tied into play (it starts the effect), not one idle loop; hands anatomically right in every act: digits
      counted, the right hand on the right arm, no bending fingers, in every outfit.
- [ ] Entering a bonus changes everything: frame, cells, scenery, bar tone, character, sound. Then play it to the end and check it all changes back.
      In a reviewer's words: "a real visual transformation, frame, background, buttons, everything, not just a color shift or a glow effect".
- [ ] The character has a part in the feature, "not just react visually to events happening around it": it throws, lights or opens what the round needs.
- [ ] Secondary screens (rules, bonus menu, replay card, error card, first cards) are at the board's level of finish.
- [ ] 60 fps on a mid phone; no hitches at spin start / big win / bonus entry (see slot-frontend-performance skill).

## Math (see stake-math-workflow)
- [ ] Compliance tests pass on the exact files uploaded; event ids per mode ready (normal win, big win, max win, loss, bonus trigger, retrigger).
- [ ] Math frozen - no changes after release.

## Name, and what the Guidelines tab adds (2026-12-24)
- [ ] **The game's name is not taken.** "A game named Slay Ride already exists on the platform": sent back for that alone, after a whole rework. Search stake.com and the slot databases before the logo is drawn;
      lists load only in part, so a clean search is no promise. Give the owner four names that are free as far as you can see. What a rename touches: `slot-generated-art`, "A new name late in the game".
- [ ] A wrong or dead `rgs_url` ends in a clear message, never an endless loader. A junk `lang` falls back to English.
- [ ] Phones: the page itself doesn't scroll, a double tap doesn't zoom. It still runs on an older phone.
- [ ] Dear modes and autoplay ask once more before they spend.
- [ ] The game info tells how to play: what each button does. Sound can be switched off.
- [ ] No `/play` when the balance is short; no `end-round` after a round that paid nothing.
- [ ] The replay works at 400x225 as well.
- [ ] After a send-back, look for the same fault in the sister games: they share the money, loader and replay code.

## Process / platform (Nov 2026)
- Platform rebranded "Engine": dashboard, docs, insights and share links on studio.engine.io; demo RGS rgsd.engine.io.
- Ratings: three reviewers score in thirds of a point; >= 6.0/9 publishes, >= 7.5 needed for 3 stars. Scores vary a lot between resubmissions (one game 4.7-6.7 for the same build). A plain dark bet bar avoids "poor bet UI".
- Community pre-check: `npx stake-preflight ./build --math ./math` (third-party - read its source before running).
- 16:9 cover required (since Sep 14 2026). Since Oct 2 2026 only 3-star games appear in New Releases and the Slots/Burst lists, ordered by your team's 30-day Insights rank; a released game can't be re-rated. ~7.7/9 reviewer score has earned 3 stars.
- Engine Network (operators, 5% rev share) opened Oct 14 2026; operators build tiles from your uploaded media.
- **Before Resubmit Game: the review's Versions panel must point to the new front AND math.** Publishing doesn't move it (`stake-engine-publish`).
- Upload front + math to scratch, verify, owner presses Publish. Submit approval with tile/cover art. Reply in your thread to set "awaiting".

## Found in our own build before a reviewer did (Mr. & Mrs. Claus, 2026-12-24)
- [ ] **WIN on a slow machine**: make every flying figure land 5 s late and compare the bar with what the book owes. Amounts were counted twice and stayed (2.90 for 2.10). In the max win round WIN must stop at the cap.
- [ ] **First gesture a tap, a key, a click**: music starts with each of them. Listening once for the press going down gave effects but no music for the whole session on a phone.
- [ ] **Another tab in front during autoplay**: the round stands still, no sounds pile up, no burst on return.
- [ ] **Reduced motion on**: every symbol, sign and character is still this version's drawing (an old symbol's code had come back only there).
- [ ] **Console at every load**: `/favicon.ico` 404 (say `<link rel="icon" href="data:,">` or ship one) and "ResizeObserver loop completed with undelivered notifications" (the page resized itself inside the observer).
- [ ] **Resize an open game** from desktop to an upright phone and back: characters, signs and the bar follow.
- [ ] **The rules' Buttons page shows the bar's real keys**, and "tap" on touch, never "press Space".
- [ ] **The first board** is one a spin might leave: no stripes of letters, nothing on it that pays.
- [ ] **The labels at 400x225 can be read** (8 px and more), figures up to 1,000,000,000.00 fit.
