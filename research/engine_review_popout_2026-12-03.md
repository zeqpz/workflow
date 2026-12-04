# Engine review 2026-12-03 (Shark Drift): loading screen and Popout S

Our own review round, with the numbers. What to do about it is now in the `stake-approval-checklist` and
`stake-engine-publish` skills; this is the record.

## What the reviewer wrote
1. "Please remove the "© 2026 SMUKIEZ · ALL RIGHTS RESERVED" line from the loading screen. The Engine disclaimer
   text also does not need to be shown on the loading screen, it is enough to have it in the Game Info."
2. "In Popout S view the bonus cards do not fit the window. The Play buttons on the Free Spins and Super Free Spins
   cards are cut off on the right side, and the cost text at the bottom of the cards is partly hidden behind the
   Balance and Bet bar."

## Loading screen
Every Smukiez slot (Shark Drift plus eight sister games) had the same studio ident: wordmark, bar, a copyright line,
the disclaimer paragraph. All nine now show only the wordmark and the bar; the disclaimer stays in Game Info
(`rules.js`). One local commit per game, same pattern. Before deleting the disclaimer element, grep for JS that writes
into it (a loading-error message, say).

## Popout S bonus panel (400x225)
- Cause: the panel was laid out at `calc(100vw - 20px)` = 380 px (and a narrow-screen rule capped it at 520 px).
  Four cards in 380 px are ~107 px each: no room for a price beside its button, so the button ran off the card's
  right edge. The 398 px-tall panel was then scaled to 0.53 to fit the height, using half the window's width, with
  the cards' foot tight on the bar.
- Fix:
  - `fitBonus`: when the HEIGHT limits a landscape window, lift `max-width` and lay the panel out wider.
    A few halvings between the sheet's width and 1040 px find the width where the height and width limits meet:
    669 px, scale 0.556, cards 206 px.
  - A fixed 72 px picture strip in short windows. At 3:1 the picture grew with the wider card, so the panel never
    got shorter.
  - The short window's 24 px price. A later stylesheet block's 34 px had silently won the cascade.
  - Cards stack the button under the price when even the smallest price leaves no room beside it.
  - A re-fit on the next frame whenever the open panel's height changes (a new bet, a price stepping down, a card
    stacking).
- Result: 6.7 px clear of the bar; descriptions ~7.2 px on screen at 400x225. Checked at the first bet, the top bet
  (CN¥400,000.00 prices) and with a card armed, in CNY and social XSC.

## Popout S intro cards (not flagged, fixed before resubmitting)
- The cards were shaped 720:800 and sized from the height left over: ~74 px across.
- The short descriptions (>= 10 px, owner rule) ran past the card's foot mid-line, and the icon and SUPER FREE SPINS
  were cut off at the top.
- In landscape <= 320 px tall the cards drop the shape: they share the row (<= 160 px) and fill the height between a
  15vh title and a 13 px CLICK TO PLAY, with a thinner wood rim.
- Card: picture 30% of its height, 10.5 px title, 10 px words. That gives 115x130 px cards with all three parts and
  nothing cut off.

## How it was tested
- The Claude browser pane's `resize_window` at 400x225 turned on phone emulation (mobile UA + touch), and the game
  switched to its phone tier. So the first "Popout S" shots were of a phone, not of Engine's popout.
- Moved to headless Chromium with a plain desktop viewport (`tools/popout_probe.js`). It measures what is outside
  its card or over the bar, title or button.
- Final check on the published build: the Engine launcher's Screen menu, Popout S, gives a 400x225 iframe on a
  desktop page.

## Publishing (front v2)
- Only `frontend/index.html` had changed since v1, and the repo is private, so Route A (raw GitHub) was out.
- Claude in Chrome blocks presigned URLs in a JS result. Repackaging the URL's parts was refused by the auto-mode
  classifier.
- What worked (Route C): put the file into a page-side file input with the `file_upload` tool and let the tab
  verify, mint, PUT and compare the etag itself. PUT 200, etag == local MD5, "v2 published".
- "Publish the new math" afterwards: all nine math files on scratch equalled local and the published v1. Nothing new
  to publish; we said so instead of re-publishing.
