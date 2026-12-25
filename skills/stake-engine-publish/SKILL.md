---
name: stake-engine-publish
description: Upload a pushed commit, or a local one when the repo is private, to a Stake Engine (engine.io / studio.engine.io) game's scratch area from inside the logged-in dashboard tab, delete stale files, publish front or math, read the version list, answer a reviewer's issues and send the game back, and set the lobby tile (3:4) and cover (16:9) in the Media Editor. Use when the owner says "upload", "publish", "post this for engine", or when lobby art must change.
---

# Upload and publish on Engine

Engine has no API key: it trusts only the logged-in browser session. So everything runs in the dashboard tab (the Claude browser pane or the owner's Chrome), and the tab fetches the files itself from public GitHub. No URLs or tokens pass through the conversation. Script: `tools/engine_upload/github_upload_tab.js`.

**Only upload or publish when the owner asks.** "Upload and publish" / "post this for engine" covers that build only; a new build needs a new OK. Publishing is outward-facing: the owner, not an agent, decides.

## Before you start
- The commit is pushed and the working tree is clean (`git rev-parse HEAD origin/main` equal, `git status --short` empty). The tab reads GitHub, not your disk.
- Route A needs a PUBLIC repo: the tab fetches raw GitHub without a login. A private game repo (Shark Drift's) goes by Route B, C or D.
- Is there anything new at all? Before "publish the new math/front", compare your local MD5s with the scratch etags in the tab and return only `sameAsLocal` booleans. On 2026-12-03, "publish the new math" turned out to be nothing: all 9 math files equalled the published v1, so there was nothing to publish. Say so rather than republishing.
- Private words: `python tools/private_words.py origin/<branch>..HEAD` before pushing a public repo. Blender puts the user folder into every PNG. If an earlier commit of the same push holds one, push one fresh commit with the
  final files instead (`git commit-tree HEAD^{tree} -p <last pushed>`), since every version in between goes public too.
- The tab must be signed in. A browser pane that has never opened the studio lands on "Sign in to Engine": stop and ask the owner to sign in there. Never sign in, tick the terms boxes or run the OAuth flow yourself.
- Don't guess the slug: `/teams/<team>/games` lists every game as a link `/teams/<team>/games/<slug>` (High Peaks is `high-peaks`, not the repo's name). A game repo's copy of the script may still carry a placeholder slug, and may live at `tools/engine/` instead of `tools/engine_upload/`.
- Test pages (`*_test.html`) are not part of the game: check `CFG.skip` covers every one the repo has.
- Open `https://studio.engine.io/teams/<team>/games/<slug>/files`, the plain page:
  - `?launch=true` answers "Forbidden" to uploads;
  - `/games/<slug>/files` without `/teams/<team>` renders "Something went wrong".

## Route A (the normal route)
1. Fetch the script from raw GitHub and patch `CFG` with string replaces. Use a `rep(a, b)` that **throws if `a` is missing**: the repo's copy can differ from what you expect (one repo's copy still said another game's slug).
   - Set `game`, `repo`, `commit` (full 40-char SHA) and `partsToDo: ["front"]` (or `["math"]`).
   - Set `dryRun: true` first.
2. Run it. The page's CSP blocks `eval` but allows inline scripts, so append `<script>` with text `"window.__upRet = " + source`. Poll `__upStatus()` inside one JS call (loop up to ~40 s); a front batch of ~900 files checks in ~35 s.
   - A JS call in the pane is cut off at ~45 s, but the job lives on `window`: an upload of 336 files took 120 s, polled by three calls in a row. Keep the patched source on `window` after the dry run and flip only `dryRun` for the real run.
3. Check that the dry run's `changed` list is exactly the files your commits touched: its count should equal `git diff --name-only <last uploaded commit>..HEAD -- frontend | wc -l` minus the skipped files (336 = 336 on High Peaks), and the folders should match. More means the scratch area holds someone else's upload, or CRLF copies (`crlfSame` handles those).
4. Run again with `dryRun: false`. It needs `phase: "done"`, `verified == uploaded`, `errors: []`. Every upload is checked against a fresh listing whose etag is the MD5 of the bytes sent.
5. **Stale files**: diff the scratch listing (`GET /api/file/game/<team>/<slug>/scratch/front`) against the commit's tree (`api.github.com/repos/<repo>/git/trees/<sha>?recursive=1`, `frontend/` minus `mock_rgs.py`/`__pycache__`).
   - For anything extra, confirm it was deleted in git and nothing references it (`git grep`).
     - Expected numbers: the dry run's `changed` = A + M + R from `git diff --name-status <last uploaded>..HEAD -- frontend`; the stale list = D + the old names of R. Compare the stale list to that exactly before deleting (Juice Dojo v12: 27 changed, 26 stale, 362 -> 336).
     - Grepping a deleted file's base name hits ordinary words (`juice`, `stains` matched every file). Grep the exact file names and the patterns code builds them from (template strings like `` `juice_${fam}` ``, `stain_splat${i}`), and read the manifest JSON the loader takes names from.
   - Extras left by OLDER builds (not by your commits) are the owner's call: list them, say that nothing references them, and delete only on a yes. They do not block a publish.
   - Then `POST /api/file/delete {team, game, paths:[...]}`. Use a `paths` ARRAY: a singular `path` answers `{"deleted":0}` silently.
6. **Publish**: `POST /api/file/publish/front {team, game}` -> `{"version":N,"changed":true}`.
   - `changed:false` means nothing new reached the bundle (e.g. a path minted without its `front/` prefix landed beside it).
7. `GET /api/teams/<team>/games/<slug>/versions` lists newest first. `approved: []` = not live in any jurisdiction yet: players still get the last approved version until the reviewer passes it.

## API facts
- `POST /api/file/upload {team, game, path, size}`: ONE file per call. `path` keeps `front/` or `math/`; the real byte size is required. Returns `{url}` for a presigned S3 PUT. One PUT took a 161 MB math book (Shark Drift, 2026-12-02): Engine has no 100 MB limit, only GitHub does. Never call `/api/file/complete`.
- The dashboard's **Import files** button is a FOLDER import: "Its contents replace what is on the server". Never use it to send a few files: it would drop everything you didn't pick.
- The **Publish** button opens "Publish new version: Math and front end publish separately". Tick only the part you uploaded. A toast reports "Publish complete: vN published".
- Remote bundle files are the git blobs (LF). Uploads from a Windows working tree are CRLF and MD5-differ.
- A new version can 404 an asset on its first request (cold edge), and the bare `<cdn>/<slug>/v<N>/` URL can 403 for new versions. Neither is a failed publish: launch it from the dashboard's Play Game.
## Route B: math books too big for GitHub, or work not pushed yet (`tools/stake_upload.py`)
The tab can't reach localhost (the pane blocks it), so the bytes leave from Python:
1. `stake_upload.py manifest` writes the sorted key/md5/size list plus its SHA-256, and a tab script.
2. The tab verifies the hash, diffs against the scratch listings and mints one URL per changed file. It returns compact JSON `{origin, tokens[], creds[], rows[]}` plus that JSON's SHA-256, about 150 bytes a file instead of ~2 KB per presigned URL.
3. Write that JSON to a file with the Write tool. A Bash heredoc chokes on ~2 KB lines.
4. `stake_upload.py build mint.json <sha>` refuses a mistyped copy and rebuilds the URLs.
5. `stake_upload.py put front|math <urls file>` streams with stall timeouts, progress and retries. Books ran ~200 KB/s per connection, so run several processes in parallel. Use a Windows-style path (`C:/...`).

Mint fresh URLs per session: the STS credentials expire well before the advertised 6 h.

## Route C: a few files from disk, and the presigned URL never leaves the tab
Claude in Chrome's JS tool will not return a presigned URL: the result reads `[BLOCKED: Cookie/query string data]`. It also hides a hex etag as `[BLOCKED: Base64 encoded data]`. Do NOT repackage the URL's parts to get them past that filter: the auto-mode classifier refused it as undermining oversight (2026-12-03). For a handful of files (each call under 10 MB), let the tab upload the bytes itself:
1. Make the LF copy (`git show HEAD:frontend/index.html > <dir>/index.html`) inside a folder the session may read. The file tool refuses the temp scratchpad, so use a folder in the working directory and delete it afterwards. Note its SHA-256, MD5 and size.
2. In the tab, append your own `<input type="file" id="up">` (fixed position, with an aria-label). Find it, then fill it with the `file_upload` tool. Never click a file input: that opens a native picker you can't see.
3. In ONE JS call:
   - check the file's SHA-256 (`crypto.subtle`) and size against yours;
   - mint the URL with `POST /api/file/upload`;
   - `fetch(url, {method: "PUT", body: blob})`;
   - re-list the scratch folder.
   Return only the PUT status, the size and a boolean `etag === localMd5`, never the URL or the etag.
4. Remove the input, then publish (the Publish dialog or `POST /api/file/publish/front`).
Shark Drift front v2 (one 860 KB `index.html`, private repo) went up this way: PUT 200, etag equal to the local MD5, v2 published.

## Route D: a whole build from a local commit, repo private or not pushed (`disk_pack.py` + `disk_upload_tab.js`)
**A finished build that is not in git** (Vite's `dist`): `disk_pack.py - <dir> --folder dist`, and `python tools/private_words.py --files` over the build first. Coconuts' 124 files went up the same way in two packs.
Folder files go up as they lie: a text file with Windows line ends has another MD5 than its git blob, so it counts as changed against an upload made from a commit. Stay with one way per game.
**Claude in Chrome hides etags** (Route C), so the list of step 1 can't be saved there. Then pack everything without `--have`, `take()` all parts, and `await __disk.compare()`: it answers with counts and names only, and `send()` leaves out what is
already the same. Its `extra` are files that are not in this build: see Route A step 5.
Mr. & Mrs. Claus went up this way (its source repo belongs to somebody else and must not be pushed): 86 files, 5.6 MB in about 30 s, nothing left the tab. The two scripts in `tools/engine_upload/` are that route
cleaned up; the pair was tested against a pretend Engine, the hand-written version on the real one.
1. Files page, signed in. Set `team` and `game` in `disk_upload_tab.js`, run it, `await __disk.have()`, save the answer as `have.json` in a folder of the working directory (the file tool refuses the temp scratchpad).
2. `python tools/engine_upload/disk_pack.py <commit> <dir> --repo <game> --front front --have have.json`: takes the git blobs (LF, so the MD5s are Engine's etags), packs only what differs into parts under 9 MB, prints the hashes and how many files
   Engine has that the commit does not.
3. Compare its count with `git diff --name-only <last uploaded>..<commit> -- front`. More files than that means the draft is not what you left there: say so before you send anything.
4. Run the tab script again with `shas` and `files` filled in, `have()`, `input()`, then for each part `file_upload` into the input and `take()`. A part that is not byte for byte yours is refused.
5. `send()`: one file alone first (a refusal stops there), then six at a time, `index.html` last, then every etag of the bundle against the commit. Needs `phase: "done"`, `same == all`, no errors.
6. Publish only on the owner's word for this build. Delete the parts afterwards.

**The draft area can change under you.** A day after a good upload 246 front files and `math/index.json` were gone from the scratch area; no session here had done it, the published versions were fine (most likely Engine's clearing by age, see the end of the next section). So list it afresh and compare right before every upload (`send()` stops with
"draft changed"), and look at the math listing too before anybody publishes math.

## Checking a whole bundle in one shot
The SHA-256 of the sorted `key md5` lines of the committed files (MD5 of the git blobs) must equal the SHA-256 of the sorted `key etag` lines from the scratch listing in the tab. Any difference means remote-only or changed files. Orleans was 775/775 equal, plus one unused `seal.webp` left in the bundle: delete it as in step 5 of Route A.

**Ready made: `tools/engine_upload/bundle_sha.py`** (2026-12-24). It prints the commit's fingerprint and the snippet for the tab, which answers only `{files, sameAsGit}`. With `--since <last published commit>` it prints the list for `CFG.only`.
Holly Haze front v10 went up that way: 4 files sent, then 1,164 of 1,164 equal. The dry run over the whole repo had crawled: raw GitHub slows down after a few hundred files (193 in the first minute, then 10 to 20 per half minute).

**The scratch area may be thinner than the last version.** Broadway's front scratch held 416 files (what had changed since an old upload) while the published version had 875. Compare your tree with the LISTING, never with the last
uploaded commit. Cheapest way: MD5 of every git blob locally, the list and one SHA-256 over it into the tab, compare there, and set `CFG.only` to the files that differ. No 200 MB dry run; 834 files went up in under 4 minutes
with 12 at a time.

**Engine clears old files out of the scratch area by age.** Juice Dojo, 2026-12-24: 274 files stood there where 418 had been published. The 98 missing files of the game were exactly those whose last change in git was 35 days old or more; files of
21 days were all there. The math scratch, uploaded 36 days before, was empty. Published versions are not touched. This probably explains every "somebody deleted my draft" (nobody had). What follows from it:
- **Never upload only your diff**, and never judge by `git diff`: the next version is made from what lies in the scratch area, so a file that was cleared is missing from the game. Compare the whole commit with the listing (the dry run does).
- The dry run's `changed` is then A + M **+ cleared files** (133 = 25 + 10 + 98). Prove the extra ones before you call it normal: list them with `git log -1 --format=%cs -- <file>`; all old = cleared, a mix = something else, stop and look.
- **Never publish a part you did not just compare.** An emptied math scratch must not be published: publish `front` alone, and upload math whole before the next math version.
- Before the publish call run the whole-bundle check above in the SAME script and publish only if it is equal. Return booleans and counts, no hashes.
- A `TypeError: Failed to fetch` says nothing about what was done. Read the version list first, then repeat; a second publish would make a second version. `const`s of one tab call may be gone in the next: recompute them or keep them on `window`.

## Playing a version from the dashboard
- In a narrow browser pane, Play Game is hidden by the layout. Navigate to the launcher directly: `.../files?launch=true&team=<team>&game=<slug>&currency=USD&language=en&deviceType=desktop|mobile&balance=1000000000&social=false&math=<M>&front=<N>&checklist=false&replay=false&amount=1000000`.
- The launcher's phone mode still passes `device=desktop` to the game (seen 2026-12-23): it shows the size, not your light phone version. Test that one on your own server or a real phone.
- Read the iframe's src (`/<slug>/v<N>/`) to confirm which front version it serves.
- Engine's own splash shows for ~20 s first.
- The launcher's bottom bar has **Screen**: Desktop 1200x675, Laptop 1024x576, Popout S 400x225, Popout L 800x450, and Mobile L/M/S. The game's iframe takes exactly that size (Popout S = a 400x225 iframe on a desktop page, not a phone). Check the reviewers' sizes there on the published build.
- The owner may be clicking in the same Chrome while you check: if the game moves on by itself (e.g. Game Info opens), that is probably them. Don't fight it.
- Go back to the plain `/files` page before uploading again: the launch URL answers "Forbidden".

- **Play it like a customer before you report**: a normal spin, a spin in every new mode, a whole bonus. Work out each balance yourself (balance -
  price + win) and compare. The launcher only offers a mode that the chosen math version has, so this also proves the right math is on.
- `<slug>.../v<N>/` opened by itself answers 403. That is the platform's rule; use the launcher.
- **A replay on the published build**: the address fills in mode and amount but not the event. Use the bottom bar's Replay: Event ID, Amount, Play Event. Escape closes the whole launcher, not only that menu.
- **Look twice at a brand-new version**: the first launch showed half the scenery some seconds late, the next ones whole. Judge on the second.

## Sending it to the reviewers
**Publishing does not move the review.** After front v7 and math v2 were live, the review still pointed to v5 and v1, and "Resubmit Game" would
have sent those.
1. Only on the owner's words for THIS build. Resubmitting "clears the ratings, checklist and conversation, and starts a fresh review".
2. `/teams/<team>/games/<slug>/approval/thread` -> **Versions** (top right): set Front Version and Math Version to the new ones. Each change shows
   up at once in the activity list ("changed request to version 7 front").
3. Press the pink **Resubmit Game**. It is there once the round has ended; the line above it says from when. One click, no dialog (2026-12-24). If
   it ever asks to accept terms, stop: that is the owner's.
4. Reload. Done when it reads "With Engine - Waiting for a reviewer" and the first comment carries the new version numbers.

### Issues while the review is still open (Holly Haze, 2026-12-24)
The reviewer has sent it back with remarks (tabs Conversation and Issues) and waits for you; there was no Resubmit Game button to press. Also only on the owner's word.
1. Fix, upload, publish. Then open **Versions** on the Approval page: it must name the version you just published. Here it already did; for Coconuts it did not.
2. **Settings > Game name** if the name changed. The field jumps back to the old name for a moment after saving: reload, then believe it. The slug stays.
3. **Issues**: "Mark as resolved" on each. The next issue's button moves up to the same place, so read what you are about to press.
4. "Let the reviewer know you are done" asks "What's changed?" and wants a note: one numbered line per issue, the version numbers, what did not change. Then "Send back to reviewer". The status must read "With Engine. In review."
5. Tell the owner what the note said.

## When the tab isn't there
If navigating to studio.engine.io is refused, the owner isn't signed in, or the tab was closed: stop and ask the owner to open the Files page signed in. Never sign in for them or work around it.
- The Claude app's browser pane has its own cookies: it usually lands on "Sign in to Engine" even when the owner's Chrome is signed in. Signing in there (terms boxes, OAuth) is the owner's to do.
- Claude in Chrome says "not connected" and `list_connected_browsers` returns `[]`: the extension is signed out, on another account, or reconnecting. Ask the owner to click the Claude icon in Chrome and sign in with the app's account; it came back a few minutes later (2026-12-03). Retry, don't loop.
- **A tab that sleeps.** A tab behind another one, or on a machine short of memory, is slowed or dropped by Chrome and comes back under a NEW tab id:
  screenshots and calls time out though the click or upload worked. Check by data (hash, list, version), never by repeating the action. Open a
  fresh tab, and wait for about 3 GB of free memory before playing the launcher.
- Check the sign-in from the tab before any step: `fetch('/api/teams/<team>/games/<slug>/versions')` answers 200 when signed in, 401 when not. The pane's sign-in can lapse overnight (signed in on 2026-12-01, signed out again on 2026-12-02), and "I'm signed in" may mean the owner's own Chrome. Ask which one. A pane with no tab answers JS calls with "No preview is open": navigate first.

## Lobby art (Media Editor)
Tiles are BUILT in `/teams/<team>/games/<slug>/media/tile?media=<id>&ratio=3:4|16:9` from Media-library images:
- **Background**: no text, BRIGHT (the editor auto-lightens dark ones; reviewers reject dark edges).
- **Foreground "key item"**: a transparent PNG of ONE main character that fills the key focus box. A reviewer rejected a tile with two characters: "a single main character in the Key Focus Area on a bright background with no dark edges". A pre-shrunk foreground came out too small; use the waist-up cut and let it fill the box.
- **Gradient colour**: set through the native value setter + `input`/`change` events, then Save. The editor flags dark colours: `#0077be` was flagged, while `#00a0e0` passed (Shark Drift tile, 2026-12-02).
- **Title** in Stake's font: 3:4 only, and the 16:9 cover carries no text. One box per line; a switch lays the guidelines over it and shows if it fits. After a rename the tile is the easiest thing to forget: save, then look at the Media page.
- Save stores ONLY the format on screen. The background is shared between formats, and re-picking it resets the foreground's position. So save the 16:9 first, then re-pick the 3:4 background, re-place the foreground, save the tile. Clicking the 16:9 tab by ref may do nothing: navigate to `ratio=16:9` directly.
- File inputs: build a `DataTransfer` from a fetched blob, assign `input.files`, dispatch `change`. Where the page ignores synthetic events, `import()` the studio chunk that does `PUT /api/asset/<team>/<game>/media` (grep `/_app/immutable` chunks for "api/asset") and call its export with (team, game, File, tags).
- The Media page is lobby art only (16:9 cover, 3:4 tile). Runtime assets belong in the front bundle.
- Promo videos (a reel per game made from the 3:4 tile, 2026-12-02): the Google Drive connector refuses uploads over ~7 MB, so videos go on a private GitHub release (`gh release create`, 2 GB per file; ours is `zeqpz/smukiez-promo-videos`). Posting them anywhere public is the owner's call.

## After publishing, report
- The version number, how many files went up and how many were verified, and any stale files deleted.
- Which versions the review points to, and whether it was resubmitted.
- That it is not approved yet. The Approval page's "Versions" can still point to the OLD front and math (see "Sending it to the reviewers"): tell the owner to look there before pressing Resubmit Game.
- What still needs a real device (see `slot-ios-webkit-memory`).
