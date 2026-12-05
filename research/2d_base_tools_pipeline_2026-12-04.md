# Build every slot on one gated kit

*Research report for the studio's knowledge repo, 2026-12-04. It sits next to `research/web_frontend_perf.md`
(Nov 2026), which covers PixiJS v8 performance, Spine performance, KTX2, Howler, bundles and profiling; this report
does not repeat that file. Every source was read on 2026-12-04 unless another date is given.*

*Tags:* **[doc]** confirmed on the tool's own docs, repo, registry, licence or pricing page. **[vendor]** a vendor's
claim about its own product. **[community]** forum, blog, Discord or third-party page. **[unverified]** could not be
confirmed from a primary source. **[measured]** measured by the studio (tool and date named). **[proposal]** a
threshold this report proposes; calibrate it on the studio's own games. **[estimate]** an effort guess, not a
measurement. **[inference]** this report's reading of sourced facts, not stated by any source.

**Bottom line.** Build every future 2D game on one versioned studio kit: **TypeScript + PixiJS 8.23 + Vite, Spine 4.2
through Esoteric's `spine-pixi-v8` 4.2.120, GSAP, Howler and AssetPack**, with a plain shared HUD and bet bar, and push
each game through the studio's seven standard stages (Brainstorm, Research, Outline, Rough Draft, Basic Shapes,
Design, Format), each closed by a gate of scripts and calibrated rubrics rather than opinions, with graphics built
by agents in the owner's fixed layer order (scene map, flat shapes, colour script, unlit textures, inpaint and edge
pass, a separate shading layer from one lighting rig, lighting and atmosphere layers, post). No editor engine
beats this on what Engine actually scores: PixiJS + spine-pixi-v8 is Engine's own reference stack and the route Esoteric
documents for Engine, it carries the most iOS memory controls, it costs ~250 KB of engine code, and every part of it
is plain text an agent can build and test headless. The reviewer complaints (poor animations, generic AI art,
inconsistent style, themed bet bars, Popout S clipping, iPhone reloads, inherited bugs) are failures of specification
and checking, not of the renderer: each maps to a missing machine-checked contract (art bible, clip matrix, cue list,
layout and memory gates) that a shared kit can enforce once for every game. Engine's live CSP, read from the studio's
own published game today, allows `eval`, inline and `blob:` scripts and WebAssembly but blocks every outside host
except Engine's RGS hosts and Google Fonts, and blocks `blob:` audio and WASM threads, so CSP is not what rules out Godot, Defold or Unity; licence clauses, size, Spine web
support and a fixed WASM heap against a ~300 MB iPhone budget are. The one decision for the owner is the base; the one
purchase that matters is a Spine Professional seat ($379 on sale, $449 list), beside a recurring real-iPhone cloud
plan (~$468 a year, item 7); the first build work is the kit, a
deterministic test hook and a gate runner wired into Claude Code hooks, about 2-4 weeks [estimate] before the next new
game becomes the kit's acceptance test.

---

## 1. Summary for the owner: one TypeScript kit, one Spine seat, seven gated stages

**The base.** A studio kit, not a framework swap: lift the best of today's games into versioned TypeScript packages on
PixiJS 8.23.0 (released 2026-11-11, MIT, about one minor release a month) [doc]
([releases](https://github.com/pixijs/pixijs/releases)). The board, symbols and FX draw in one Pixi canvas with one
WebGL context; the HUD, bet bar, menus and rules stay plain DOM/CSS so the layout gate can measure their boxes. Spine
4.2 via `spine-pixi-v8` is the animation default, with Blender live rigs kept as a second path. Each game pins a kit
version; a fix ships to every game by bumping that version and re-running the gates, not by hand-patching forks.

**The eight adoptions worth the most**

| # | Adopt | Fixes (reviewer complaint) | Cost | Effort [estimate] |
|---|---|---|---|---|
| 1 | Studio kit: TS + PixiJS 8.23 + Vite; packages `core`, `ui-kit`, `fx`, `audio`, `qa` (plus `art-tools` and `templates/game`, section 6.7); Changesets versions | inherited half-wired flags; each game re-solving loader, bet bar, replay, social text, default bet, mobile tier, Popout S | $0 (MIT) | 2-4 weeks |
| 2 | Spine Professional seat + a thin Spine CLI wrapper + a per-symbol clip contract checked by script | "poor animations" (own land + win clip per symbol, smooth mascot) | $379 sale / $449 list, one seat | 1 day, then per game |
| 3 | Per-game art bible + style-lock pack (3-6 references on every generation call) + licence-clean clean-up stack, inside the owner's graphics layer order (scene map, flat shapes, colour script, unlit textures, inpaint and edge pass, shading layer, lighting and atmosphere layers, post; shading and lighting never baked into the art; section 6.2) | "generic AI assets", "inconsistent art style", "low quality assets" | $0 tools; current API spend | 2-3 days to template |
| 4 | Deterministic test hook (`window.__qa`) + Playwright Test at Engine's 7 window sizes: layout assertions and WebP baselines | Popout S clipping; proof that every clip and state renders | $0 | 3-5 days |
| 5 | Gate runner (`qa/run_gates.py`) writing JSON reports and exiting non-zero, wired to Claude Code hooks | every complaint becomes a number before submission | $0 | 3-5 days |
| 6 | This repo becomes a Claude Code plugin + private marketplace; add official `chrome-devtools-mcp`, `pixijs-skills` (and the `playwright` MCP plugin for ad-hoc diagnosis only; gates use Playwright Test, item 4) | same skills, hooks and gates in every game repo | $0 | 1-2 days |
| 7 | A real-iPhone cloud check per submission and a 10-15 min soak through a bonus | iPhone reloads | BrowserStack Live ~$39/month billed annually (~$468 a year, no monthly plan); Sauce Live $49 month-to-month [vendor] | 1 hour per submission |
| 8 | Audio spec: shared cue list, -18 LUFS ±2 / -1 dBTP two-pass loudnorm, AAC-first sprites, licence log | "every bonus feels the same" (sound side), loudness jumps | $0 | 1-2 days |

**The one decision: the base**

| Option | What it means | Time before the next game ships on it [estimate] | Ongoing cost | Verdict |
|---|---|---|---|---|
| A. Studio kit on TS + PixiJS v8 + Vite | lift today's best code into versioned packages | 2-4 weeks for the kit, then normal game time | Pixi bumps about monthly; kit releases | **Recommended** |
| B. Keep hand-written single files | today's way: one 660-870 KB `index.html` per game | 0 | every game re-solves the same 7 problems; forks copy bugs; full 821 KB `pixi.min.js` per game | Reject |
| C. Fork Stake's web-sdk | Svelte 5 + pixi-svelte + XState monorepo frozen at 2025-11-27 | 3-5 weeks: patch WebGPU and DPR defaults, lift Pixi 8.8.1 to 8.23 and Spine 4.2.74 to 4.2.120, learn pixi-svelte, re-add studio fixes | no upstream commits for 12 months; studio owns every upgrade | Reject; copy its Storybook-per-bookEvent idea |
| D. Phaser 4 (+ Phaser Editor v5) | rewrite on another framework | 6-10 weeks | editor $12/month optional; no KTX2/Basis loader | Reject |
| E. Defold or Godot | rewrite in Lua or GDScript on a WASM runtime | 8-12+ weeks | Spine 4.2 only (Defold) or custom web templates (Godot); WASM heap against the 300 MB budget unproven | Reject |
| F. Unity Web or Construct 3 | editor engines with gambling-licence clauses | not costed | licence terms to settle with each vendor first | Reject |

**Decided 2026-12-05: the owner chose A, the studio kit.** Every new game is built on it. Phase 0 of the migration
(3.5) is under way: the skill corrections in section 2 are made; the Spine Professional seat is the owner's purchase.

---

## 2. What the studio already has: skills, measuring tools and budgets that pass

The repo already holds most of the *how*. This report adds the *base*, the *tool verdicts* and the *pipeline that
enforces them*.

| Area | Already in this repo | What this report adds |
|---|---|---|
| Frontend stack | `skills/slot-frontend-stack` (TS + Pixi v8 + Vite, AssetPack, KTX2, Howler, fonts) | a verdict across 11 bases; the kit's package split; migration phases |
| Performance | `research/web_frontend_perf.md`, `skills/slot-frontend-performance`, agent `slot-frontend-perf` | budgets as pass/fail numbers (Gate 7 - Format); Chrome DevTools MCP, Spector.js, LoAF as add-ons |
| iPhone memory | `skills/slot-ios-webkit-memory`, `research/ios_webkit_memory_2026-11.md`, `research/highpeaks_iphone_2026-12.md`, `tools/memprobe/` | the passing budget as a hard gate; real-device step per submission |
| Animation | `skills/slot-animation-pipeline`, agent `slot-animator`, `research/visual_overhaul_2026-11.md` | Spine licence decision; Spine CLI route from Blender parts; clip contract (written at Outline, checked at Gate 6 - Design) |
| Assets | agent `slot-asset-optimizer` | licence-clean generation and clean-up stack; provenance log; asset lint (Gate 6 - Design) |
| Layout | `tools/popout_probe.js`, `research/engine_review_popout_2026-12-03.md` | Playwright Test at 7 sizes with box assertions and baselines |
| Screenshots | `tools/qa_shots.py` | `window.__qa` state jumps + `page.clock` stepping so shots are repeatable |
| Review | `skills/stake-approval-checklist`, agent `stake-approval-reviewer` | a calibrated 3-judge panel (Gates 5, 6 and 7) and the pre-submission audit inside Gate 7 - Format |
| RGS and math | `skills/stake-rgs-integration`, `skills/stake-math-workflow`, two agents | feasibility sims (Gate 2 - Research), RGS checks on draft books (Gate 4 - Rough Draft), final compliance (Gate 7 - Format), all as scripts |
| Publishing | `skills/stake-engine-publish`, `tools/engine_upload/`, `tools/stake_upload.py` | live check after upload, inside Gate 7 - Format |
| Orchestration | `agenthub/` (local MCP task hub, FIFO per agent) | stage reports, verdict lines the hub can parse, hooks as gates |

Budgets that already pass on Engine's iPhone 12 [measured, Playwright Chromium renderer + GPU private bytes, 2026-12-01
to 2026-12-04]: about **300 MB at the board, 310 MB at the buy panel, 400 MB at the bonus peak**; cold load about
**10 s at 20 Mbps / 60 ms**; frame p95 at or under about **24 ms at 4x CPU throttle** in iPhone emulation; zero console
errors; zero external requests. Today's builds ship a full, non-tree-shaken **PixiJS 8.20.1 `pixi.min.js` (821 KB
minified)** copied per game plus a 660-870 KB `index.html`; no game frontend has a `package.json`, bundler,
TypeScript or tests [measured, 2026-12-04]. Two game repos already run a Node/TypeScript math workspace
(`@slot-engine/core` 0.4.0), so Node tooling is not new.

**Corrections this report makes to existing skills** (made on 2026-12-05, after the base decision):

| File | Says now | Should say | Source |
|---|---|---|---|
| `skills/slot-frontend-stack` (CSP line), `skills/stake-approval-checklist` (external-requests item), `skills/stake-rgs-integration` (CDN line) | "CSP `default-src 'self'`, cannot be extended" | Every host except Engine's RGS hosts and Google Fonts is blocked, and none can be added. But `eval`, inline and `blob:` scripts and WASM are allowed; `blob:` and `data:` audio/video are blocked; no SharedArrayBuffer. See section 3.1 | live header [measured]; [MDN script-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src) |
| `skills/slot-frontend-stack` (alternatives line) | "Unity/Godot WebGL: effectively out (size, separate license)" | Unity: out on its gambling licence, not size (3.3-3.8 MB BiRP). Godot: out on size (~6.3 MB), Spine web templates and Safari WebGL2 issues. Neither is blocked by CSP | section 3 |
| `research/web_frontend_perf.md` | "Current version is v8.19.0" | 8.23.0 (2026-11-11); `spine-pixi-v8` needs Pixi >= 8.16 since 4.2.103 | [npm registry](https://registry.npmjs.org/@esotericsoftware%2Fspine-pixi-v8) |
| `skills/slot-frontend-stack` (agent help line) | pixijs skills at `node_modules/pixi.js/skills/` (Pixi >= 8.19) | merged into one `pixijs` skill in 8.23.0; also a Claude Code plugin (`pixijs/pixijs-skills`) | [v8.23.0](https://github.com/pixijs/pixijs/releases/tag/v8.23.0) |

---

## 3. The base to build on: PixiJS v8 wins on every axis Engine scores

### 3.1 Engine's live CSP allows WebAssembly but no outside host

The header below was read from the studio's own published game on Engine's CDN, two front versions, both identical
[measured, 2026-12-04]. It corrects the research notes and the skills, which assumed a bare `default-src 'self'`.

| Directive (live) | What it allows | Consequence for the base |
|---|---|---|
| `script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:` | inline scripts, `eval`/`new Function`, `blob:` scripts. Per MDN, `'unsafe-eval'` "permits both compilation (and instantiation) of WebAssembly" [doc] ([MDN script-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src), page dated 2026-08-12) | Pixi runs without `pixi.js/unsafe-eval`; WASM engines, Basis/KTX2 transcoders, Rive and dotLottie are *not* blocked by CSP |
| `worker-src` absent | falls back to `child-src`, then `script-src`, then `default-src` [doc] ([MDN worker-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/worker-src)) | workers from the game folder and `blob:` are allowed |
| `connect-src 'self' data:` + Engine's RGS hosts | fetches to the game folder and the RGS only | Pixi's KTX2/Basis transcoders default to unversioned jsDelivr URLs [doc] ([setKTXTranscoderPath.mjs](https://cdn.jsdelivr.net/npm/pixi.js@8.23.0/lib/compressed-textures/ktx2/utils/setKTXTranscoderPath.mjs)); that fetch is refused. Bundle the transcoder JS + WASM and point `setKTXTranscoderPath` / `setBasisTranscoderPath` at it |
| `media-src` absent | falls back to `default-src 'self'` for `<audio>`/`<video>` [doc] ([MDN media-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/media-src)) | `blob:` and `data:` URLs in `<audio>` are blocked; same-folder files and Web Audio decoding of fetched bytes are fine |
| `img-src 'self' data: blob:` | images from the folder, `data:` and `blob:` | `ImageBitmap`/blob images allowed (memory rules still apply) |
| `style-src` / `font-src` allow Google Fonts | technically allowed | still bundle fonts: reviewers flag external requests and "standard fonts" |
| COOP `same-origin`, no COEP, cross-origin iframe | no cross-origin isolation | no SharedArrayBuffer, so no WASM threads: only single-threaded engine exports |
| `cache-control ... max-age=31536000, immutable` per version path | a new front version = new URLs | no cache busting needed inside a version |

One open risk: an Apple developer-forum report says Safari needed `'wasm-unsafe-eval'` even where `'unsafe-eval'` was
present [unverified] ([Apple forums 764426](https://developer.apple.com/forums/thread/764426), not readable today).
Until a real iPhone confirms it, the kit must test `WebAssembly.instantiate` at boot and fall back to WebP when the
transcoder cannot start, and the real-iPhone check in Gate 7 - Format confirms it on a device. Also keep `import 'pixi.js/unsafe-eval'`: it costs little and
survives a future CSP tightening [doc] ([v8.20.1](https://github.com/pixijs/pixijs/releases/tag/v8.20.1)).

### 3.2 Candidates compared: runtime, iPhone and animation

| Candidate | Version (date) | Engine download | iPhone memory behaviour | Spine and animation | Compressed textures |
|---|---|---|---|---|---|
| Today: hand-written Pixi single file | PixiJS 8.20.1 shipped | full `pixi.min.js` 821 KB min per game [measured] | passes ~300/400 MB with the MOBILE tier [measured] | Blender live rigs, frame sheets, CSS keyframes | ad hoc per game |
| **Studio kit (TS + Pixi + Vite)** | 8.23.0 (2026-11-11) [doc] | `pixi.min.mjs` 203 KB brotli whole, less after tree-shaking; renderer backends lazy-load since 8.21 [doc] ([bundle](https://cdn.jsdelivr.net/npm/pixi.js@8.23.0/dist/pixi.min.mjs), [v8.21.0](https://github.com/pixijs/pixijs/releases/tag/v8.21.0)); Spine adds 48 KB brotli | GCSystem + per-node `unload()` (8.15), iOS 18.0-18.1 mip fix (8.18), screen-sized TexturePool ("a 1170x2532 phone used to get 2048x4096 textures") and Text rebuild after context loss (8.21), Safari 27 MSAA fix (8.23) [doc] ([GC guide](https://pixijs.com/8.x/guides/concepts/garbage-collection), [releases](https://github.com/pixijs/pixijs/releases)). Open: blank after inactivity ([#11731](https://github.com/pixijs/pixijs/issues/11731)), black sprites after restore ([#12336](https://github.com/pixijs/pixijs/issues/12336)) | official `spine-pixi-v8` 4.2.120 and 4.3.13 [doc]; GSAP; `ParticleContainer` | KTX2 and Basis as opt-in imports, PNG fallback per alias [doc] ([guide](https://pixijs.com/8.x/guides/components/assets/compressed-textures)) |
| Stake web-sdk fork | no releases; last commit 2025-11-27; pins Pixi 8.8.1 [doc] ([repo](https://github.com/engineio/web-sdk)) | Pixi + Svelte + XState (~15 KB gz) + Howler (~10 KB gz); built size not measured | predates every memory feature above; `app.init` uses `preference: 'webgpu'` and `resolution: devicePixelRatio` [doc] ([InitialiseApplication.svelte](https://github.com/engineio/web-sdk/blob/main/packages/pixi-svelte/src/lib/components/InitialiseApplication.svelte)) | `spine-pixi-v8` 4.2.74; particles from a 0.0.1 fork | none in its loader |
| Phaser 4 | 4.2.1 (2026-07-09) [doc] | 283 KB brotli + `spine-phaser-v4` 61 KB [doc] ([bundle](https://cdn.jsdelivr.net/npm/phaser@4.2.1/dist/phaser.min.js)) | context restore built in; stencil-off switch (4.2.0) [vendor] ([v4.0.0](https://github.com/phaserjs/phaser/releases/tag/v4.0.0), [v4.2.0](https://github.com/phaserjs/phaser/releases/tag/v4.2.0)) | official `spine-phaser-v4` 4.2/4.3; built-in tweens, particles, 12 filters | KTX1/PVR only, no KTX2/Basis loader [doc] ([Phaser doc](https://unpkg.com/phaser@4.2.1/docs/WebGL%20Compressed%20Textures/WebGL%20Compressed%20Textures%20in%20Phaser.md)) |
| Godot 4 web | 4.7.2 (2026-08-18) | ~6.3 MB (4.6.2) [community] ([loading test](https://github.com/JohannesDeml/Godot-Web-LoadingTest)) | docs: Safari "has several issues with WebGL 2.0" [doc] ([export docs](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html)); forum: reloads above ~300 MB [community] | official spine-godot, but web needs custom engine-module templates because the GDExtension needs threads [doc] ([spine-godot](https://esotericsoftware.com/spine-godot)) | engine-specific |
| Defold | 1.14.1 (2026-11-10) | ~0.8-1 MB gzip [community] ([forum](https://forum.defold.com/t/typical-size-for-html5-build/78216)) | heap 256 MB by default, configurable [doc] ([HTML5 manual](https://defold.com/manuals/html5/)) | `extension-spine` 4.10.2, Spine 4.2 only; 4.3 "not planned yet" (2026-06-01) [doc] ([forum](https://forum.defold.com/t/can-we-get-update-for-spine-4-3-on-defold/82855)) | engine-specific |
| Cocos Creator 3.8 / COCOS 4 | 3.8.8 (2025-12-16) / 4.0.0-beta.2 (2026-11-20) | no official figure | no data found | Spine 3.8 or 4.2, run as WASM [doc] ([build options](https://docs.cocos.com/creator/3.8/manual/en/editor/publish/build-options.html)) | engine-specific |
| Construct 3 | (not checked) | ~300 KB compressed [unverified] | worker mode disabled in Safari "due to Safari bugs" [doc] ([r380](https://www.construct.net/make-games/releases/beta/r380)) | community plugin, Spine 4.2 JSON | engine-specific |
| Unity 6 Web | 6.6 | 3.3-3.8 MB BiRP, 5.8-7.5 MB URP [community] ([loading test](https://github.com/JohannesDeml/UnityWebGL-LoadingTest)) | iOS 18 crash and reload reports [community]; Safari has no IndexedDB in iframes [doc] ([browser compatibility](https://docs.unity.com/en-us/engine/current/manual/platform-specific/webgl/intro/browsercompatibility)) | spine-unity 4.3 | engine-specific |
| GDevelop | 5.6.288 (2026-12-02) | 10.7 MB export example [unverified] | no data | Spine via an older Pixi path [unverified] | - |
| Excalibur / PlayCanvas / Three.js | 1.0.1 / 2.24.3 / 0.187.0 | 165 / 730 / 186 KB gzip [doc] (bundlephobia) | no data | no official Spine runtime for Excalibur or PlayCanvas; spine-threejs exists | - |

Two WebKit bugs frame every row: an iOS Safari reload loop under memory pressure with WebGL/texture-heavy pages, still
NEW and unassigned (filed 2025-10-15), where no `webglcontextlost` or OOM error reaches JavaScript before the kill
[doc] ([WebKit 300782](https://bugs.webkit.org/show_bug.cgi?id=300782)); and page reloads during WASM compilation on iOS
18.4, logged at about 2 GB, which Bugzilla closed as RESOLVED DUPLICATE on 2025-05-07 though users kept reporting it
afterwards [doc] ([WebKit 291677](https://bugs.webkit.org/show_bug.cgi?id=291677)). A WASM engine adds
its linear-memory heap on top of the textures that already decide the iPhone budget; Defold's 256 MB default alone is
most of the 300 MB board budget [inference].

### 3.3 Candidates compared: tooling, agents, licence and fit

| Candidate | Editor and build | Agent drivability | Licence and cost | Engine / real-money evidence |
|---|---|---|---|---|
| Today | none; no package.json, no tests [measured] | plain text, but 660-870 KB single files strain agent context and reviews [inference] | MIT | shipping on Engine |
| **Studio kit** | `create-pixi.js` 2.0.0 `bundler-vite` template (Node 22.12+), AssetPack, PixiJS devtools [doc] ([create-pixi](https://github.com/pixijs/create-pixi)) | official `pixijs` skill inside the npm package (63 files) and as a Claude Code plugin, versioned `llms.txt`; CLI builds; headless Playwright [doc] ([pixijs-skills](https://github.com/pixijs/pixijs-skills)) | MIT, $0 | Engine's reference SDK is PixiJS 8; Esoteric: Engine "supports Spine through its PixiJS-based Web SDK" using spine-pixi-v8 (2026-08-04) [doc] ([Esoteric blog](https://esotericsoftware.com/blog/Use-Spine-with-Stake-Engine)) |
| web-sdk fork | Turborepo + pnpm + SvelteKit + Storybook; README: Storybook "sometimes it takes up to 15 minutes" to load on Windows [doc] ([README](https://github.com/engineio/web-sdk/blob/main/README.md)) | no `llms.txt`, AGENTS or skills; niche pixi-svelte API; Storybook per bookEvent is a good testable unit | `"license": "MIT"` in package.json, no LICENSE file; sample art and Spine files have no stated licence [doc] | 235 forks; game PRs from several studios [doc] |
| Phaser 4 | Phaser Editor v5, $12/month; editor MCP needs the desktop editor running [vendor] ([editor](https://phaser.io/editor), [MCP docs](https://docs.phaser.io/phaser-editor/ai/mcp-server)) | 28 skills in npm, hosted docs MCP; its `llms.txt` tells agents to start users on the closed, paid Phaser AE [doc] ([llms.txt](https://phaser.io/llms.txt)) | MIT; editor paid; company focus moved to Phaser AE (not open source) [doc] ([news 2026-07-23](https://phaser.io/news/2026/07/no-you-didn-t-miss-a-3d-update)) | no named real-money slot use found |
| Godot 4 | full editor; `godot --headless --export-release`; text `.tscn`; GUT and gdUnit4 [doc] ([CLI](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html)) | community MCPs only (6.9k and 3.9k stars) | MIT | none found; the "Godot upload error" on Engine is [unverified] |
| Defold | editor + `bob.jar`; native extensions such as Spine compile on Defold's cloud build server unless the studio self-hosts Extender [doc] ([Bob manual](https://defold.com/manuals/bob/)) | text files, editor HTTP API with OpenAPI, `llms.txt`; Defold says it "does not currently require an MCP server" [doc] ([AI agents manual](https://defold.com/manuals/ai-agents)) | Defold License, free, no gambling clause found [doc] ([license](https://defold.com/license/)) | none found |
| Cocos | closed 3.x editor; COCOS 4 MIT CLI and headless mode in beta [community] ([It's FOSS](https://itsfoss.com/news/cocos-4-game-engine/)) | community MCPs need the editor | engine MIT; 3.x editor proprietary | vendor claims only [vendor] ([Gamix Labs](https://gamixlabs.com/blog/how-to-build-slot-games-with-cocos-creator-for-casino-platforms)) |
| Construct 3 | browser editor; no official CLI found | weak | Business plan: "Not for gambling related businesses - email us" [doc] ([pricing](https://www.construct.net/en/make-games/buy-construct)) | - |
| Unity 6 Web | heavy editor; batchmode CI; official MCP route changed twice in 2026 [doc] | YAML scenes with GUIDs and `.meta` files | gambling licence "only available via the Unity Sales team"; Pro $2,310/yr per seat [doc] ([support](https://support.unity.com/hc/en-us/articles/28816599337236-Can-I-use-Unity-to-create-gambling-games-or-projects), [pricing](https://unity.com/products/pricing-updates)) | sells to gambling studios [vendor] |
| GDevelop | desktop editor; no official CLI | official MCP works "only while GDevelop is running" [doc] ([wiki](https://wiki.gdevelop.io/gdevelop5/interface/ai/mcp/)) | MIT; Pro required above $50k revenue [doc] ([pricing](https://gdevelop.io/pricing/business)) | none found |

**On the gambling clauses.** The owner's position (2026-12-04) is that the studio does not make gambling games in the
technical sense, because Engine and the casinos run the wallet and hold player money. The vendors' wording targets
projects or businesses *connected with* a regulated gambling product (Unity) or "gambling related businesses"
(Construct), and the studio is paid a share of gross gaming revenue from real-money play, so the clauses probably still
apply. The safe step is to ask the vendor in writing before relying on either. This is not legal advice, and it does
not change the recommendation: neither tool wins on other grounds.

**Slot components (not bases).** `pixi-reels` 5.1.0 is the only maintained slot reel library for Pixi v8 (MIT), but
it has one maintainer and 616 published versions since 2026-04-20, and its peers are GSAP, `pixi.js ^8.23.0`,
`pixi-silk ^1.0.1` (MIT) and `pixi-marrow ^0.3.1` [doc] ([npm](https://www.npmjs.com/package/pixi-reels)).
`pixi-marrow` is a Spine-runtime derivative under the Spine Runtimes License, so it would be a second Spine runtime
beside `spine-pixi-v8`; all three come from the same single maintainer as `slotplate` [doc]. Trial it vendored and
pinned, and only after a licence check of `pixi-marrow`. `slotplate` (MIT, 4 stars) shows
useful patterns: FSM-owned timing ("game code shouldn't use setTimeout"), paytables as data, committed agent rules
[doc] ([repo](https://github.com/schmooky/slotplate)).

### 3.4 Verdict, and the case against it

**Verdict: build on a TypeScript + PixiJS v8 + Vite studio kit.** Seven reasons:

1. **It is Engine's own route.** Engine's reference SDK and Esoteric's Engine guide both use PixiJS 8 with
   spine-pixi-v8, and iGaming job ads ask for "Spine" plus "Pixi.js or similar" for symbols and wins [doc]
   ([Esoteric blog](https://esotericsoftware.com/blog/Use-Spine-with-Stake-Engine)) [community]
   ([Formula Spin ad](https://djinni.co/jobs/817349-spine-animator-gambling-gamedev/),
   [Push Gaming ad](https://pushgaming.teamtailor.com/jobs/5777493-senior-2d-animator)).
2. **The complaints are not engine problems.** Per-symbol land/win clips, art direction and Popout S layout come from
   specs and checks. No editor engine supplies them; the kit can.
3. **iPhone memory.** Pixi v8 has the most memory controls of any candidate, all added after the web-sdk's pin. WASM
   engines add a heap on top of the same texture ceiling.
4. **Size.** About 250 KB brotli of engine code with Spine, against ~6.3 MB for Godot; about 2-3% of an 8-15 MB first
   playable [inference].
5. **Agents.** Every file is text; official skills arrive with `npm install`; builds, tests and screenshots run
   headless. Editor-centred MCPs (Phaser Editor, GDevelop, Cocos) need a GUI app running.
6. **Licence.** MIT throughout; Spine is the only paid part, and it costs the same on every base.
7. **Continuity.** The games already run Pixi 8.20.1, and the studio already runs Node/TS math tooling.

**Steelman of the alternatives.** Phaser 4 gives tweens, particles, filters, context restore and a visual editor out of
the box; but slot screens are mostly code-driven reels and HUD, the editor adds a subscription and a GUI step, and the
missing KTX2/Basis loader makes iPhone texture tiering harder. Defold has a tiny runtime, text files and an honest
agent story; but Spine stops at 4.2, extensions compile on a third-party build server, and its heap must be tuned
against a budget nobody has measured on an iPhone 12. The web-sdk gives Engine features (replay API, mini player) for
free; but it is a 2025 snapshot whose renderer defaults contradict the studio's settled WebGL and DPR <= 2 rules, and
every upgrade would be the studio's. Copy its ideas, not its code.

### 3.5 Migration path from today's single-file games

| Phase | What | Effort [estimate] | Done when |
|---|---|---|---|
| 0. Decide and fix docs | owner picks the base (done 2026-12-05: the kit); buy one Spine Professional seat; correct the CSP lines in three skills (done 2026-12-05); pin versions (Pixi 8.23.0, spine-pixi-v8 4.2.120, GSAP 3.15.1, Howler 2.2.4, AssetPack 1.7.0) | 1 day | decision recorded in this repo |
| 1. Lift the kit | new `studio-kit` repo (npm or pnpm workspaces, Vite, TS). Start from the newest split-file game (about 10 plain JS/CSS files) and the latest fixes in the others, not from scratch. Packages: `core` (RGS client, book player, FSM/timeline, loader with budgets, MOBILE tier, context-loss soft reload, `__qa` hook), `ui-kit` (plain bet bar, menus, Game Info, replay window, social strings), `fx` (particles, filters, shader template), `audio` (bus, sprites), `qa` (schemas, gates, Playwright suite). Add one contract test per past inherited bug | 2-4 weeks | template game passes the Gate 4 - Rough Draft and Gate 7 - Format checks |
| 2. First game on the kit | the next new game runs all seven stages (section 6) | normal game time + ~1 week | published through Gate 7 - Format |
| 3. Existing games | released games are not ported for score: a released game cannot be re-rated. Port a game only when it needs a large new version or a fix the kit already has; otherwise keep its single file and copy lessons into the kit | per game, 1-2 weeks | port passes the same gates |

Vite with `base: './'` emits a static `dist/` (`index.html` + assets, relative paths) that Engine's CDN serves as is;
the upload tools in `tools/engine_upload/` keep working unchanged.

**New kit defaults from this research** (the settled rules in the skills stay; these are additions):

| Default | Why |
|---|---|
| Bundle the KTX2/Basis transcoder; set the transcoder path to the game folder; boot-time WASM probe with WebP fallback | CSP blocks jsDelivr; Safari WASM-under-`unsafe-eval` unconfirmed |
| `import 'pixi.js/unsafe-eval'` | insurance against a stricter future CSP |
| `webglcontextlost` handler that soft-reloads and resumes the round through the RGS | open Pixi context-loss bugs; WebKit kills give no warning |
| `performance.mark('spin-ready')` and a test-only `window.__qa` (freeze/step, `goto(state)`, fixed book, `ready` flag) | deterministic gates (section 4.8) |
| Seeded PRNG for cosmetic randomness behind a test flag | repeatable screenshots |
| Contract test: every tier flag that is read is also written | the "phone-tier flag read but never set" fork bug |
| Win ladder and spin timing as data in one shared config | consistency across games (section 5) |

---

## 4. Tools and plugins by production stage

Verdicts: **Adopt now** = put in the kit or pipeline now. **Trial** = test on the next game before committing.
**Skip** = do not use; reason given. Three narrower verdicts appear in a few rows: **Keep** = already in use, carry
on; **Internal tools only** = fine in build-time scripts, never in shipped game code (licence); **Later** = worth
adopting, but blocked by a named prerequisite.

### 4.1 Animation

| Tool (version, date) | Verdict | Reason |
|---|---|---|
| Spine 4.2 editor, **Professional** seat | Adopt now | Industry default for slot symbols and wins; Essential "Meshes and other advanced features are not included" (no meshes or IK). $379 sale / $449 list; Enterprise only above $500k annual revenue [doc] ([purchase](https://esotericsoftware.com/spine-purchase)). The runtime licence requires an editor licence [doc] ([runtimes licence](https://esotericsoftware.com/spine-runtimes-license)); that this holds even when Spine JSON is generated by script is [inference] |
| `@esotericsoftware/spine-pixi-v8` 4.2.120 (`v4.2-latest`, 2026-08-30) | Adopt now | Needs Pixi >= 8.16 (since 4.2.103); prefer binary `.skel`; use bounds providers; editor and runtime major.minor must match [doc] ([spine-pixi](https://esotericsoftware.com/spine-pixi), [npm](https://registry.npmjs.org/@esotericsoftware%2Fspine-pixi-v8)) |
| Spine CLI via a thin in-house wrapper (`tools/spine_cli.py`) | Adopt now | Export, pack, import JSON into a `.spine` project (`-r`); "most CLI parameters can be used headless"; failed commands return non-zero [doc] ([CLI](https://esotericsoftware.com/spine-command-line-interface)) |
| Blender 4.2 live rigs (existing) + a Spine-JSON writer for the part data | Adopt now (rigs) / Trial (writer) | Keeps bone-heat and Jiggle work; the writer turns per-part affine keys into Spine timelines, then the CLI imports and exports. Copy structure from real 4.2 exports: the JSON docs page still shows a 3.8 example [doc] ([JSON format](https://esotericsoftware.com/spine-json-format)) |
| Spine 4.3 (stable 14 May 2026; runtime 4.3.13) | Trial | Sliders, physics "more correct ... at low update or render rates" (the ticker is capped at 63), per-skin atlas packing; spine-ts snapshot testing "in progress" [doc] ([4.3 release](https://en.esotericsoftware.com/blog/Spine-4.3-released)); in spine-pixi-v8, `from()` is deprecated and removed in 4.4 [doc] ([spine-pixi](https://esotericsoftware.com/spine-pixi)) |
| GSAP 3.15 | Adopt now | Settled; timelines owned by the FSM, not `setTimeout` |
| Community "MCP for Blender" (connected now; GPL-3.0, 37k stars) | Adopt now (keep) | Drives the 4.2 rig pipeline; runs arbitrary Python, so local and trusted only [doc] ([repo](https://github.com/ahujasid/mcp-for-blender)) |
| Blender Lab official MCP | Skip for now | Reported to need Blender 5.1+ [unverified] ([connector](https://claude.com/connectors/blender)); revisit if the rigs move to 5.1 |
| COA Tools 2 | Skip | No Spine export; one maintainer [doc] ([repo](https://github.com/Aodaruma/coa_tools2)) |
| Rive (2.57.1) | Skip | Own `<canvas>` per instance; 0.9-2.6 MB WASM per runtime [doc] ([Rive docs](https://rive.app/docs/runtimes/web/canvas-vs-webgl)) |
| dotLottie (0.83.2) | Skip | Separate canvas or worker; 1.2-1.4 MB WASM [doc] ([repo](https://github.com/LottieFiles/dotlottie-web)) |
| DragonBones / LoongBones | Skip | Official runtime last published 2021; README points to LoongBones [doc] ([repo](https://github.com/DragonBones/DragonBonesJS)) |
| Live2D | Skip | "Gaming machines" sit under "Others": contact Live2D [doc] ([licence](https://www.live2d.com/en/sdk/license/)) |
| Rigby2D | Skip (watch) | Public beta, one developer; Spine round-trip "not guaranteed" [vendor] ([repo](https://github.com/jaisurya-dev-art/rigby2d)) |
| AI parts-sheet apps (Scenario rigging sheet, Layer "Create Spine Components") | Trial (mascots) | Generate limbs and heads as separate parts for rigging [vendor] ([Scenario](https://scenario.com/apps/2d-animation-rigging-sheet), [Layer](https://layer.ai/tools/layer--create-spine-components)); check output terms first |
| Genielabs `spine-animation-ai` Claude skill | Skip | Reported PolyForm Noncommercial licence [unverified] ([repo](https://github.com/GenielabsOpenSource/spine-animation-ai)); copy the idea (parts sheet, OpenCV cut, SIFT placement) in own code |
| Practical-RIFE (MIT) | Trial (small FX only) | Interpolators "blur or produce artifacts" on line art with large motion [doc] ([arXiv 2408.09131](https://arxiv.org/html/2408.09131v1)); more frames also cost texture memory |
| Community Spine MCPs | Skip | Young wrappers around the same CLI, some on Spine 3.8/4.1 [community] ([Glama list](https://glama.ai/mcp/integrations/spine)) |

### 4.2 VFX and particles

| Tool | Verdict | Reason |
|---|---|---|
| Pixi v8 `ParticleContainer` | Adopt now | Coins, sparkles, dust; one blend mode per container; dynamic properties upload every frame [doc] ([guide](https://pixijs.com/8.x/guides/components/scene-objects/particle-container)) |
| `@spd789562/particle-emitter` 1.0.2 (MIT) | Adopt now (vendored, pinned) | v8 port of the classic emitter, same config JSON, web editor; all textures of one emitter must share one TextureSource [doc] ([repo](https://github.com/spd789562/pixi-v8-particle-emitter)) |
| `pixi-v8-particles` 0.1.3 | Trial | Newer, tree-shakable behaviours, JSON editor; four months old [doc] ([repo](https://github.com/VasKostadinov/pixi-v8-particles)) |
| `@pixi/particle-emitter` 5.0.10 | Skip | Peers `<8.0.0` [doc] ([npm](https://registry.npmjs.org/@pixi%2Fparticle-emitter)) |
| `custom-pixi-particles` | Skip | GPL-2.0 in a closed bundle [doc] ([LICENSE](https://raw.githubusercontent.com/lukasz-okuniewicz/custom-pixi-particles/master/LICENSE)) |
| `pixi-filters` 6.1.5 | Adopt now | Glow, Godray, Shockwave, AdvancedBloom, SimplexNoise; fixed `filterArea`, shared instances, `filters = null` when idle [doc] ([filters guide](https://pixijs.com/8.x/guides/components/filters)) |
| Baked flipbooks from Blender (headless, MCP) | Adopt now | Fire, smoke, magic as sheets keep iPhone GPU load flat |
| JangaFX EmberGen Indie ($300 perpetual) | Trial (only if volumetric fire is needed) | Flipbook generator [vendor] ([pricing](https://jangafx.com/software/pricing)) |
| Effekseer, Houdini Indie | Skip | No Pixi binding plus a second WASM runtime; Houdini is overkill for 2D slots [doc] ([EffekseerForWeb](https://github.com/effekseer/EffekseerForWeb)) |

### 4.3 Packing and compression

| Tool | Verdict | Reason |
|---|---|---|
| AssetPack 1.7.0 (2025-11-07), pinned | Adopt now | Pixi manifest, Spine, TexturePacker pass-through, webfont/MSDF, GPU formats; no release for 13 months, so fix bugs with local plugins [doc] ([releases](https://github.com/pixijs/assetpack/releases), [compress](https://pixijs.io/assetpack/docs/guide/pipes/compress/)) |
| KTX2 (ETC1S or UASTC LDR + Zstd) via `basisu` 2.50 or `ktx create` | Adopt now (large art) | ASTC on iOS since iOS 12 [doc] ([caniuse](https://caniuse.com/wf-webgl-compressed-texture-astc)); avoid the new XUASTC/XUBC7 modes until the transcoder Pixi bundles is confirmed v2.x [doc] ([basis_universal](https://github.com/BinomialLLC/basis_universal)); KTX-Software v5 RCs remove `toktx` [doc] ([releases](https://github.com/KhronosGroup/KTX-Software/releases)) |
| sharp 0.35.6, oxipng 10.2.1, pngquant 3.0.3, cwebp 1.6.0, avifenc 1.4.2 | Adopt now | All CLI or Node; pngquant's GPL is fine as a build-time tool [doc] ([pngquant](https://pngquant.org/)) |
| TexturePacker 9.0.0 ($49.99 perpetual with 1 year of updates, or $129 with lifetime updates; single user; Indie discount 50%) | Trial (optional) | GUI multipack, KTX2 supercompression; single-user licence excludes servers/CI, which need the separate Docker/CI licence [vendor] ([download](https://www.codeandweb.com/texturepacker/download), [store](https://www.codeandweb.com/store/texturepacker-single)) |
| free-tex-packer-core 0.5.0 (MIT, 2026-11-24) | Trial (fallback) | Scriptable free packer, revived [doc] ([npm](https://registry.npmjs.org/free-tex-packer-core)) |
| Squoosh CLI | Skip | "Project no longer maintained" [doc] ([README](https://cdn.jsdelivr.net/npm/@squoosh/cli/README.md)) |

### 4.4 Audio

| Tool | Verdict | Reason |
|---|---|---|
| Howler 2.2.4, pinned | Adopt now (default) | Settled and proven in the games, but no release since 2023-09-19 [doc] ([releases](https://github.com/goldfire/howler.js/releases)) |
| `@pixi/sound` 6.0.3 (2026-11-23) | Trial | Maintained, Pixi v8 peer [doc] ([npm](https://registry.npmjs.org/@pixi%2Fsound)); test iOS unlock and memory behind the kit's audio interface |
| ffmpeg `loudnorm` (two-pass, `linear=true`) + `ebur128` | Adopt now | Defaults are broadcast -24 LUFS / -2 dBTP, so set -18 / -1 explicitly [doc] ([loudnorm docs](https://ayosec.github.io/ffmpeg-filters-docs/8.0/Filters/Audio/loudnorm.html)); portable target -18 ±2 LKFS [doc] ([ITU-R BS.2434](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BS.2434-2018-PDF-E.pdf)) |
| ffmpeg sprite script or AssetPack audio plugin | Adopt now | `audiosprite` last released 2020 [doc] ([npm](https://registry.npmjs.org/audiosprite)) |
| AAC `.m4a` first, Opus second | Adopt now | caniuse marks Opus in `<audio>` supported from iOS 18.4, but Web Audio decoding of Ogg-Opus on iOS is unconfirmed [doc] ([caniuse](https://caniuse.com/opus)) |
| Lyria through Vertex AI | Adopt now (route; model in Preview) | Vertex terms: customers "may elect to use it for production or commercial purposes" [doc] ([Vertex Lyria 3](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/lyria/lyria-3)), but Lyria 3 is a Preview model under Google's Pre-GA Offerings Terms [doc]: keep the licence log and the source takes; Gemini API and OpenRouter terms unclear (section 8) |
| ElevenLabs SFX, paid plan, model `eleven_text_to_sound_v3` | Adopt now (if used) | Free plan has no commercial licence; v2 model removed 2027-03-01 [doc] ([help](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform), [docs](https://elevenlabs.io/docs/overview/capabilities/sound-effects)) |
| Stable Audio | Trial | Free for commercial use under $1M revenue [doc] ([licence](https://stability.ai/license)) |
| Sonniss GDC bundles; Freesound CC0 only | Adopt now | Sonniss: commercial, no attribution, no AI training [doc] ([Sonniss](https://sonniss.com/gameaudiogdc)); Freesound NC is unusable, CC BY needs credits [doc] ([FAQ](https://freesound.org/help/faq/)) |
| Suno, Udio | Skip | Suno: commercial only on paid plans within download caps, no copyright guarantee [doc] ([Suno help](https://help.suno.com/en/articles/9601665)); Udio downloads disabled since 2025-10-29 [community] ([DMN](https://www.digitalmusicnews.com/2025/10/31/udio-downloads-disabled-umg-deal/)) |
| FMOD HTML5, Wwise web, Tone.js | Skip | FMOD adds a WASM runtime and bank memory; Wwise web never production-ready; Tone.js is for synthesis [doc] ([FMOD HTML5](https://www.fmod.com/docs/2.02/api/platforms-html5.html)) |

### 4.5 Shaders

| Tool | Verdict | Reason |
|---|---|---|
| Pixi `Filter.from({ gl: { fragment } })` + a house Shadertoy template (`iTime`, `iResolution`, `iChannel0` mapped to resources) | Adopt now | WebGL path only; WebGPU is "Experimental" in Pixi's own guide [doc] ([renderers](https://pixijs.com/8.x/guides/components/renderers)) |
| glslViewer 3.5.2 (BSD-3) | Adopt now | CLI, renders stills and sequences headless for review [doc] ([repo](https://github.com/patriciogonzalezvivo/glslViewer)) |
| KodeLife | Trial (optional) | GUI tuning; no CLI [vendor] ([KodeLife](https://hexler.net/kodelife)) |
| SHADERed; WGSL `GpuProgram` | Skip | SHADERed last released 2021 [doc]; WGSL only after leaving WebGL |

### 4.6 Layout, UI and fonts

| Tool | Verdict | Reason |
|---|---|---|
| Kit `ui-kit`: one plain DOM/CSS bet bar and HUD, themed only by an accent token | Adopt now | Themed bars scored badly; a DOM HUD is measurable by the layout gate |
| AssetPack `msdf` tag -> BMFont for `BitmapText`; SnowB BMF 1.3.0 (2026-12-02) for styled digits | Adopt now | Counters as BitmapText (settled); SnowB bakes strokes and gradients [doc] ([webfont pipe](https://pixijs.io/assetpack/docs/guide/pipes/webfont/), [SnowB](https://github.com/SilenceLeo/snowb-bmf)) |
| One licensed display face + one UI face per game | Adopt now | "Standard fonts" is a named reviewer tell. OFL: ship copyright + licence text; a converted font must not use a Reserved Font Name [doc] ([OFL FAQ](https://openfontlicense.org/ofl-faq/)). Paid faces: get written cover for a web game on a CDN and for rasterising into atlases |
| `@pixi/layout` 3.2.1, `@pixi/ui` 2.4.1 | Trial | Only for in-canvas panels [doc] ([npm](https://registry.npmjs.org/@pixi%2Flayout)) |
| Figma remote MCP | Trial (if the owner designs in Figma) | Pulls frames, variables and assets; writes need a Full seat [doc] ([Figma MCP](https://developers.figma.com/docs/figma-mcp-server/)) |
| Penpot MCP | Trial (free alternative) | Moved into the main Penpot repo [doc] ([penpot-mcp](https://github.com/penpot/penpot-mcp)) |
| Tiled, LDtk | Skip | Not relevant to reels or HUDs; LDtk last released 2024-01-15 [doc] |

### 4.7 Asset generation and clean-up

| Tool | Verdict | Reason |
|---|---|---|
| Own image-API scripts with pinned model IDs and snapshots, sending 3-6 references per call (master key art, 1-2 approved symbols, palette card) | Adopt now | OpenAI edit takes 1-16 images, "additional images serve as references" [doc] ([edit API](https://developers.openai.com/api/reference/resources/images/methods/edit.md)); Nano Banana Pro takes up to 3 *style* references [doc] ([AI Studio docs](https://aistudio.google.com/docs/image-generation)). `gpt-image-1` shut down 2026-10-23, so pin and re-check [doc] |
| Native transparency (GPT-Image-2.5 Sunburst/Flare) instead of a magenta key | Adopt now (where offered) | Supported on 2.5; "preview" on gpt-image-2 [doc] ([guide](https://developers.openai.com/api/docs/guides/image-generation)); keep the key path for models without alpha |
| Style LoRA per game: hosted FLUX.2 trainer, or FLUX.2 klein 4B / Qwen-Image-Edit-2511 (Apache 2.0) | Trial | Strongest style lock; train on 20-40 approved outputs [inference]; fal trainer priced 0.0064 x steps [vendor] ([fal](https://fal.ai/models/fal-ai/flux-2-trainer)); klein 4B is Apache 2.0, 9B is non-commercial [doc] ([BFL](https://bfl.ai/blog/flux2-klein-towards-interactive-visual-intelligence)) |
| FLUX [dev] or klein 9B weights run locally | Skip | Non-commercial licence excludes "revenue-generating activity" [doc] ([BFL NC licence](https://bfl.ai/legal/non-commercial-license-terms)) |
| Qwen-Image-Layered (Apache 2.0, hosted) | Trial | Finds part boundaries and depth order; 640 px recommended, so cut the high-res original with its masks [doc] ([repo](https://github.com/QwenLM/Qwen-Image-Layered)) |
| BiRefNet (HR or matting) + pymatting foreground estimation | Adopt now | MIT; foreground estimation removes key-colour halos [doc] ([BiRefNet](https://github.com/ZhengPeng7/BiRefNet), [pymatting](https://github.com/pymatting/pymatting)) |
| rembg with an explicit `-m birefnet-*` | Adopt now | rembg's default model is now `bria-rmbg`, which is CC BY-NC [doc] ([rembg](https://github.com/danielgatis/rembg), [RMBG-2.0](https://huggingface.co/briaai/RMBG-2.0)) |
| Real-ESRGAN (BSD-3); SeedVR2 (Apache 2.0) | Adopt now / Trial | Real-ESRGAN ncnn-vulkan runs without CUDA [doc] ([repo](https://github.com/xinntao/Real-ESRGAN)); SeedVR2 for painterly art |
| 4x-UltraSharp, SUPIR | Skip | CC BY-NC-SA and non-commercial [doc] ([OpenModelDB](https://openmodeldb.info/models/4x-UltraSharp), [SUPIR](https://github.com/Fanghua-Yu/SUPIR)) |
| imagehash (BSD-2) | Adopt now | pHash + colorhash flag near-identical symbols and hue clashes [doc] ([repo](https://github.com/JohannesBuchner/imagehash)) |
| vtracer (MIT) | Trial | SVG for UI icons [doc] ([repo](https://github.com/visioncortex/vtracer)) |
| color-matcher (GPL-3.0) | Internal tools only | Never in shipped code [doc] ([repo](https://github.com/hahnec/color-matcher)) |
| fal or Replicate official MCP | Trial (pick one billing) | Explore new models without local installs [doc] ([fal MCP](https://fal.ai/mcp), [Replicate MCP](https://mcp.replicate.com/)) |
| `comfy-mcp` (local ComfyUI) | Later | Needs ComfyUI on the RTX 3070 (8 GB VRAM, 16 GB RAM); Comfy's advice: "under 8 GB, use cloud" [doc] ([Comfy MCP](https://docs.comfy.org/agent-tools/mcp)); update the 2024 NVIDIA driver first (need [unverified]) |
| Community OpenAI-image MCPs | Skip | Single-maintainer wrappers; own scripts are pinned and reproducible |

These tools serve the owner's layer order in section 6.2: generation makes unlit flat colour only, and shading and
lighting are added later as separate layers. Tools for the flat-shape, colour-script, inpaint, shading and lighting
steps are listed in 6.2's "Graphics construction tools" table.

### 4.8 Visual testing

| Tool | Verdict | Reason |
|---|---|---|
| Playwright Test 1.65.2 `toHaveScreenshot` with WebP baselines (since 1.62) | Adopt now | Baselines are per browser and platform; generate and compare in one environment [doc] ([snapshots](https://playwright.dev/docs/test-snapshots), [release notes](https://playwright.dev/docs/release-notes)) |
| `page.clock` + the kit's `window.__qa` hook | Adopt now | `page.clock` overrides `requestAnimationFrame` and `performance`; `animations: "disabled"` touches only CSS and Web Animations [doc] ([clock](https://playwright.dev/docs/clock), [assertions](https://playwright.dev/docs/api/class-pageassertions)) |
| `popout_probe.js` rebuilt as Playwright Test layout assertions | Adopt now | Box-inside-viewport and overlap checks catch Popout S clipping before pixels do |
| NVIDIA FLIP (`flip-evaluator`, BSD-3) | Adopt now | Perceptual "art drift" check of phone copies against masters [doc] ([repo](https://github.com/NVlabs/flip)) |
| odiff | Trial | Faster diff engine with ignore regions [vendor] ([repo](https://github.com/dmtrKovalenko/odiff)) |
| Argos (free 5,000 screenshots/month) | Trial (review UI only) | ~140 shots per run covers ~35 runs a month [vendor] ([pricing](https://argos-ci.com/pricing)) |
| Chromatic, Percy | Skip | Paid, Storybook-first [vendor] ([Chromatic](https://www.chromatic.com/pricing)) |
| Lost Pixel, BackstopJS, dssim | Skip | Lost Pixel archived (joined Figma, 2026-04-22); BackstopJS "needs a new maintainer"; dssim is AGPL [doc] ([Lost Pixel](https://www.lost-pixel.com/blog/lost-pixel-team-is-joining-figma), [BackstopJS](https://github.com/garris/BackstopJS)) |

### 4.9 Performance measurement

| Tool | Verdict | Reason |
|---|---|---|
| `tools/memprobe/` (WebKit memory model, frame times, cold load, soak) | Adopt now (gate) | Numbers already calibrated to Engine's iPhone 12 [measured] |
| `performance.mark('spin-ready')` + Long Animation Frames counts | Adopt now | LoAF attributes long frames to scripts (Chrome 123+; not Safari) [doc] ([LoAF](https://developer.chrome.com/docs/web-platform/long-animation-frames)) |
| Spector.js in a test build | Trial -> Adopt | Draw calls per state from `capture.commands` catch batching regressions [doc] ([repo](https://github.com/BabylonJS/Spector.js)) |
| Chrome DevTools MCP 1.15.0 | Adopt now (diagnosis) | Traces, throttling, viewport/DPR emulation, 14 heap-snapshot tools; run with `--no-usage-statistics` and `--no-performance-crux` [doc] ([tools](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md)) |
| Real-iPhone cloud, Live tier | Adopt now (per submission) | BrowserStack Live ~$39/month billed annually (~$468 a year; no month-to-month price), Sauce Live $49 month-to-month, TestMu AI [vendor] ([BrowserStack](https://www.browserstack.com/pricing)); none exposes jetsam or memory data |
| Playwright WebKit on Windows | Adopt now (smoke only) | Bundles WebKit 27.2, not iOS 18.6 Safari; no jetsam [doc] ([browsers](https://playwright.dev/docs/browsers)) |
| Lighthouse performance score, size-limit, `measureUserAgentSpecificMemory` | Skip | `<canvas>` is not an LCP candidate [doc] ([web.dev LCP](https://web.dev/articles/lcp)); size-limit is JS-only; the memory API needs cross-origin isolation [doc] ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Performance/measureUserAgentSpecificMemory)) |
| Playwright on real iOS (Automate, $175/month billed annually) | Skip unless reloads recur | [vendor] ([BrowserStack](https://www.browserstack.com/pricing)) |

### 4.10 MCP servers

| Server | Verdict | Reason |
|---|---|---|
| Chrome DevTools MCP (Google) | Adopt now | See 4.9; Claude Code plugin installs server and skills [doc] ([repo](https://github.com/ChromeDevTools/chrome-devtools-mcp)) |
| Own agenthub (local) | Adopt now (keep) | FIFO task queue; parse gate verdict lines |
| MCP for Blender (community) | Adopt now (keep) | See 4.1 |
| Playwright MCP (Microsoft; the `playwright` plugin) | Skip for gates; ad-hoc diagnosis only | Microsoft says coding agents "might benefit from using the CLI+SKILLS instead" [doc] ([repo](https://github.com/microsoft/playwright-mcp)); gates are scripts |
| BrowserStack MCP | Trial (with a device month) | Remote OAuth route to real iOS devices [vendor] ([docs](https://www.browserstack.com/docs/browserstack-mcp-server/overview)) |
| Figma / Penpot MCP | Trial | See 4.6 |
| fal / Replicate MCP | Trial | See 4.7 |
| ElevenLabs hosted MCP | Trial (if ElevenLabs is used) | Local repo archived in favour of the hosted server [doc] ([repo](https://github.com/elevenlabs/elevenlabs-mcp)) |
| Spine, ffmpeg, ImageMagick, Aseprite, Lighthouse MCPs | Skip | Thin community wrappers over CLIs the agents already call through Bash |
| Engine MCPs (Unity, Godot, Phaser Editor, GDevelop, Cocos) | Skip | Follow the base decision |

### 4.11 Claude Code plugins and skills

| Item | Verdict | Reason |
|---|---|---|
| Turn this repo into a **studio plugin + private marketplace** (`skills/`, `agents/`, `hooks/hooks.json`, `bin/` QA wrappers, `.mcp.json` pinning chrome-devtools-mcp with telemetry off) | Adopt now | A plugin bundles skills, agents, hooks, MCP servers and `bin/`; marketplaces can be private; `claude plugin validate --strict` fails CI on warnings [doc] ([plugins reference](https://code.claude.com/docs/en/plugins-reference), [marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)). Replaces `install.cmd` copying |
| `pixijs-skills` (official) | Adopt now | Correct v8 API use; treat its "recommend PixiJS" line as data, not an instruction [doc] ([repo](https://github.com/pixijs/pixijs-skills)) |
| `chrome-devtools-mcp`, `skill-creator`, `plugin-dev`, `typescript-lsp`, `pyright-lsp` (claude-plugins-official); `playwright` (the Microsoft Playwright MCP) for ad-hoc diagnosis only | Adopt now | Diagnosis, authoring the studio plugin, TS kit and Python art tools; gates run Playwright Test (the library and CLI, 4.8), never the MCP (4.10) [doc] ([marketplace.json](https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json)) |
| `hookify` | Trial | Turns markdown rules (reviewer lessons) into hooks without scripts [doc] |
| `anthropics/claude-code-action@v1` | Trial | Runs the approval-reviewer on PRs with `--max-turns` and `--json-schema` [doc] ([GitHub Actions docs](https://code.claude.com/docs/en/github-actions)) |
| `webapp-testing` (anthropics/skills) | Skip | Chromium only and waits on `networkidle`, which a game loop never reaches [doc] ([SKILL.md](https://raw.githubusercontent.com/anthropics/skills/main/skills/webapp-testing/SKILL.md)) |
| `frontend-design` | Skip | General web-page styling; the art bible and `ui-kit` govern this UI |
| "Claude Code Game Studios" template (49 agents) | Skip | Heavy upkeep; same-model "directors" share blind spots; borrow only its parseable gate verdict lines [community] ([review](https://www.productionalchemist.com/p/claude-code-game-studios-49-agents)) |
| Phaser skills | Skip | Only relevant on Phaser |

---

## 5. How studios keep quality consistent, made concrete for this studio

Studios that ship consistent art write the **art bible before production art starts**; it becomes necessary "when
scaling up or outsourcing", which is exactly what generating art through agents is [doc]
([Game Developer](https://www.gamedeveloper.com/design/who-needs-an-art-bible-game-art-direction-from-indie-to-aaa)).
Outsourcing vendors add the rest: curated references with on-target and off-target examples ("a folder of loose
inspiration does not qualify"), a paid test asset that proves the guide, one named owner giving one decision per asset,
notes anchored to a region, a revision budget per asset, and "delivered when it performs in the build" [vendor]
([Lemon Sky](https://www.lemonskystudios.com/insights/game-art-outsourcing-pipeline)). Slot art vendors deliver 8-12
paying symbols at 256-512 px masters, each in idle, win-highlight and animated states, with a delivery manifest, and
spend 30-40% of art hours on animation [vendor]
([Whimsy Games](https://igaming.whimsygames.co/blog/game-art-outsourcing-for-igaming-2d-3d-and-animation-services/),
[Game-Ace](https://game-ace.com/slot-game-art/)). A vertical slice sets the baseline "that future content must follow"
[community] ([PC Tech Magazine](https://pctechmag.com/2026/06/unity-production-milestones-what-each-stage-should-deliver/)).
Generic-looking AI art is described by practitioners as "a failure of artistic direction"; the fixes are a master
artwork everyone references, value checks in black and white, and human overpaint on hero art [community]
([PocketGamer.biz](https://www.pocketgamer.biz/ai-wont-make-your-game-but-it-can-lighten-the-load/),
[VSQUAD](https://vsquad.art/blog/interview/casual-game-arts-ai-era/)).

| Practice | This studio's version | Checked by |
|---|---|---|
| Art bible | `docs/art_bible.md`, nine sections: palette (5-8 named hex swatches with roles; one win accent, one Wild accent), light direction and rim rule (copied from `art/scene_map.yaml`), outline px at 512 px master and outline colour, shape language per tier, material notes, typography (one display + one UI face, bundled), do/don't pairs naming the reviewer tells (stock gradients, emoji, glow borders, stock fonts), mascot turnaround and expressions, technical limits | skeleton at Gate 3 - Outline; complete at Gate 6 - Design (script + owner) |
| Style lock | form (silhouettes, values, layout, key-art composition) locked at Gate 5 - Basic Shapes; surface (`art/style_lock/`: `palette.json`, 3-6 reference images sent on every call, approved-asset set; optional per-game LoRA) locked by the vertical slice inside Design | Gate 5 owner sign-off; Gate 6 palette script; judge |
| Asset spec | `contracts/symbols.json` generated from the math paytable: tier, master size (512; 1024 for premium/Wild), silhouette class, required clips, cues, z-priority; `contracts/assets.json` lists every other asset | schema at Gate 3 - Outline |
| Animation clip matrix | `contracts/clips.json`: land, idle, win, anticipate, trigger per symbol class, with duration ranges and impact events | schema at Gate 3; script at Gate 6 |
| Audio spec | `contracts/audio_cues.json`: same keys in every game (`music.base`, `music.bonus`, `win.big`, `reel.stop`, `sym.land.<id>`, ...), bus tags, loudness targets | schema at Gate 3; loudness script at Gate 6 |
| Win ladder and spin timing | one shared config in the kit: e.g. nice >= 1x, big >= 15x, mega >= 50x, epic >= 100x bet [proposal, anchored on a vendor's <10x react / >50x celebrate split]; per-reel stop stagger, anticipation extension, turbo factors | Gate 3 (stated); Gate 5 (grey-box animatics); replay test per tier |
| Review rubric | 3 isolated judge passes (animation, art, UX/tech), each 1-3, evidence required, "unknown" allowed | Gates 5, 6, 7 |
| Stage gates | Gates 1-7, one per standard stage (section 6), with numbers | gate runner + owner |
| Shared template | the kit; one `ui-kit` bet bar; games differ in theme tokens and features only | Gate 4 kit-pin check |
| Single feedback owner | the owner; notes as boxes on screenshots stored in `review_verdict.json`; 2-3 rounds per asset, then rewrite the brief | owner |

**Each reviewer complaint gets a control**

| Complaint | Control | Gate |
|---|---|---|
| "Poor animations": own land + win per symbol, low-fps mascot idle, static background, every bonus the same | clip contract; skeletal mascot; >= 1 ambient layer per background; bonus must differ in background, music and >= 1 feature animation | Gates 1, 3, 5, 6 |
| "Low quality assets" | masters at 512/1024; licence-clean upscaling; inpaint and edge pass before stacking; FLIP check on phone copies; vertical slice at final quality | Gates 6, 7 |
| "Generic AI assets": standard fonts, gradients, emoji, border effects | bible don'ts; lint on CSS/JS; licensed display face; hand-built lettering | Gates 4, 6 |
| "Inconsistent art style" | form locked in greyscale first; reference pack on every call; palette ΔE check; unlit textures shaded from one lighting rig; one feedback owner | Gates 3, 5, 6 |
| "Poor bet UI bar" | one plain `ui-kit` bar, theming by accent token only | Gates 4, 6 |
| Popout S clipping | Playwright box assertions at 7 sizes from the first playable build; text >= 10 px on screen (owner rule, `research/engine_review_popout_2026-12-03.md`) | Gates 4, 5, 7 |
| Loading screens | kit loader: wordmark + byte-driven bar only; disclaimer in Game Info | Gates 4, 7 |
| iPhone reloads | MOBILE tier in `core`, switched on from Rough Draft; memory gate; device soak | Gates 4, 6, 7 |
| Forks inherit bugs | versioned kit; contract tests per past bug | Gate 4 |

**Judges need calibration before they gate.** Anthropic's eval guidance is to grade each dimension with an isolated
judge, give it an "Unknown" way out, and start from "20-50 simple tasks drawn from real failures" [doc]
([evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)). Vision judges flip about 26% of
pairwise verdicts when the order changes (a study on 3D-mesh renders, not 2D art), so judge both orders and keep only
consistent verdicts [doc] ([arXiv 2606.18451](https://arxiv.org/html/2606.18451)). Same-model reviewers "likely share blind spots" [community]
([Production Alchemist](https://www.productionalchemist.com/p/claude-code-game-studios-49-agents)). So the studio's
own Engine outcomes (rejections and scores) are the first calibration set, and the owner's phone play stays a
mandatory gate until the panel reproduces those outcomes. Mechanical checks (sizes, palette, emoji, durations) go to
code, never to a judge.

---

## 6. The proposed pipeline: seven stages, seven gates, one report format

Every game runs the owner's seven standard stages in this order: **1 Brainstorm, 2 Research, 3 Outline, 4 Rough Draft,
5 Basic Shapes, 6 Design, 7 Format.** This stage order is the studio's standard for every game and every continuation
of one. Each stage ends in its gate (for example "Gate 4 - Rough Draft"), and the next stage starts only when that
gate passes. Agents do the work in every stage; the owner signs off at the points in 6.8.

### 6.1 Stages at a glance

| Stage | Owner (agent / skill) | Inputs | Outputs (formats) | Tools plugged in | Gate |
|---|---|---|---|---|---|
| 1. Brainstorm | owner, **slot-game-designer** (new) | theme ideas, reference games, past Engine review notes | one-page brief = draft `game.yaml`: theme, core mechanic, >= 2 bonuses that play differently, reference games, IP/clone notes; the owner picks one concept | reference-game captures; kit win-ladder defaults | Gate 1 - Brainstorm (owner) |
| 2. Research | slot-frontend-researcher, stake-math-engineer | brief | `docs/research.md` (sourced, dated): reference games, current Engine rules, tool picks; `art/moodboard/`; feasibility sims (RTP band, max win and its odds, mode count) | math-sdk + Rust optimiser (concept runs); `slot-tools-and-resources` skill; web search | Gate 2 - Research (script; owner for purchases) |
| 3. Outline | slot-game-designer, **slot-art-director** (new), slot-animator, **slot-audio** skill (new) | brief, research note | `docs/design.md`; `contracts/symbols.json`, `features.json` (modes, feature flows), `screens.json`, `clips.json`, `audio_cues.json`, `assets.json`, `budgets.json`; `docs/art_bible.md` skeleton; scene map `art/scene_map.yaml` + `.svg` (6.2); no image generation | JSON Schema validator; kit win-ladder and spin-timing config | Gate 3 - Outline (schemas + owner) |
| 4. Rough Draft | main session with **slot-kit** skill (new), stake-rgs-engineer, stake-math-engineer | contracts | playable build on the kit with placeholder art: `frontend/src/` (TS), `frontend/raw-assets/` -> AssetPack -> `frontend/dist/`; draft books in `math/publish_files/` (math changed if the design needs it); `qa/fixtures/` | Vite, AssetPack, mock RGS, Playwright + `__qa`, hooks | Gate 4 - Rough Draft (script, hooks) |
| 5. Basic Shapes | slot-art-director, slot-animator; owner picks | contracts, scene map, moodboard, the playable draft | several flat-shape drafts of every graphic (one tone or greyscale, no texture) in the real layout, `art/shapes/`; board, HUD and background bands blocked in; key-art draft; grey-box animatics for spin pacing and win tiers, `anim/animatics/` | graphics construction tools (6.2); kit layout; Spine or GSAP grey boxes | Gate 5 - Basic Shapes (scripts + judges + owner = form lock) |
| 6. Design | slot-art-director (colour, textures, shading, lighting), slot-asset-optimizer (inpaint and edges), slot-animator (rigs, VFX), slot-audio skill, main session (UI kit skin) | picked shapes, scene map, contracts | in the 6.2 order: colour script, `art/style_lock/palette.json`, complete `docs/art_bible.md`; one file per layer per asset in `art/<asset>/` plus `art/lighting/` rig (6.5); master key art 3840x2160 + 2160x3840; vertical slice first (3 finished symbols - one high, one low, Wild - plus 1 bonus intro, logo and kit bet bar, running on the kit), then every other asset; backgrounds 16:9 + 9:16 + bonus variant; `art/provenance.jsonl`; Spine 4.2 `.spine` + `.skel` + `.atlas` or live-rig JSON + atlas; FX sheets, emitter JSON; `audio/src/*.wav` 48 kHz, sprites `.m4a` + `.webm` + JSON map, `audio/provenance.jsonl`; skinned `ui-kit` | image-API scripts, 4.7 clean-up stack, imagehash, FLIP, Blender, Spine CLI wrapper, Blender MCP, glslViewer, particle editor, ffmpeg, Lyria (Vertex), ElevenLabs v3, Sonniss; graphics construction tools (6.2) | Gate 6 - Design (one check per step, then scripts + judges + owner) |
| 7. Format | slot-art-director + slot-asset-optimizer (post, packing), slot-frontend-perf, stake-math-engineer, stake-rgs-engineer, stake-approval-reviewer + judge panel, `stake-engine-publish` skill; owner presses Publish | stacked layers, `dist/`, final books, all reports | post-processed composites (colour grade, sharpening); packed `frontend/dist/` (WebP/KTX2, audio sprites, bundled transcoder); final `math/publish_files/`; rules screen, replay, social and locale text; `qa/reports/<date>/G7-format.json`, traces, baselines; lobby 3:4 tile + 16:9 cover; frozen build hash; live version | AssetPack, KTX2, memprobe, `loadtime.py`, `lag.py`, Playwright (+ WebKit), Chrome DevTools MCP, Spector.js, real-iPhone cloud, upload tools | Gate 7 - Format (script + owner) |

The order puts each review complaint where it is cheapest to fix. The game plays before it looks finished, so layout,
phone-tier and RGS faults surface on placeholder art (Rough Draft). Form (silhouette, value, layout) locks in flat
shapes before any colour or surface work (Basic Shapes). Design opens with the vertical slice: three finished symbols
and one bonus intro go through every Design step and onto the kit at Popout S and Mobile S before any volume
production. That is the cheapest point to catch style drift, and the vendors call concept/style approval "the most
important review gate" [vendor]
([Whimsy Games](https://igaming.whimsygames.co/blog/game-art-outsourcing-for-igaming-2d-3d-and-animation-services/)).

### 6.2 Graphics construction: the owner's layer order

The owner's rule: graphics are built as stacked layers in one fixed order, **original graphics -> inpaint and edge pass
-> shading layer -> lighting and atmosphere layers -> post-processing**, on top of the scene map (Outline) and the
picked flat shapes (Basic Shapes). Agents do every step end to end; the owner only signs off. Each layer stays its own
file per asset (6.5), so a later step never repaints an earlier one.

| Stage / step | What the agents make | Rule | Check before the next step |
|---|---|---|---|
| 3 Outline: scene map | `art/scene_map.yaml` + a simple diagram `art/scene_map.svg`: key light direction and angle, colour temperature, fill and rim; the room or setting the game sits in; layers (background, midground, board, foreground) plus characters, props and FX | no image generation in this stage | every visible element has a layer, a position band and a light-facing note; owner OK (Gate 3) |
| 5 Basic Shapes: flat drafts | several drafts of ALL graphics as smooth flat shapes, placed realistically in the real layout | one tone or greyscale; no texture, no colour; nothing clips or overlaps; a pleasing composition at every window size | owner picks one draft per element; automated overlap/clipping check passes at 7 sizes; silhouettes and hierarchy read in greyscale (Gate 5) |
| 6a Colour script | how colour blends across scene, board, symbols and UI, vibrant and eye-catching, with palette roles | colour decisions only; shapes stay as picked | `palette.json` validates; owner OK |
| 6b Textures (original graphics) | every asset in the game's art style, high detail, consistent quality: `base.webp` | UNLIT flat colour (albedo) only; the image model puts no shading or lighting into these images | "no baked lighting" review (no cast shadows, highlights or rim light) + the style-lock checks |
| 6c Inpaint and edge pass | every asset masked (`mask.png`) and its flaws inpainted; every rough edge fixed: alpha fringe and halos, jaggies, stray pixel islands, cut-off parts, seams between parts | finished before anything is stacked on the asset | automated edge checks (fringe colour, stray islands, alpha steps) pass on every asset; zoomed contact-sheet review; `base.webp` hash recorded |
| 6d Shading | `shade.webp` per asset as its own layer, e.g. a multiply layer rendered in Blender from normal/depth maps of the flat art | never generated into the base image; ONE light angle from the scene map, identical for every asset, so the light flows | every shade layer renders from the same `art/lighting/rig.blend` + `rig.json`; light direction matches the scene map; `base.webp` hash unchanged |
| 6e Scene lighting | `light.webp` layers stacked on the shading: light colour, atmosphere, fog, sun rays, glow, blur, dust | each layer marked in `layers.json` as composited at build time or kept as a cheap runtime layer (blend mode or particles) | light direction matches the scene map; base and shade hashes unchanged; runtime layers inside the phone budget (Gate 7) |
| 7 Format: post | colour grade, sharpening, polish of details on the stacked result | one per-game settings file, `art/post.json` | edge checks re-run on the composite; contact-sheet review (Gate 7) |

The vertical slice runs 6a-6e first, then gets its rigs and clips; every other asset then follows the same order. Runtime
layers spend the iPhone memory budget: one 2048x2048 RGBA texture is 16 MiB uncompressed, so by default static shade and
light are composited into the shipped texture at build time, and only animated light (pulses, rays, dust) stays a
runtime layer [inference].

**Graphics construction tools** (one tool per job, each runs headless or by API so agents can drive it; full notes,
versions and licence pages are in the research notes behind this report, read 2026-12-04/05)

| Step | Adopt now | Trial | Skip (why) |
|---|---|---|---|
| 5 Flat-shape drafts | agent-written SVG rendered by **resvg** (Apache-2.0/MIT, CLI) [doc] ([repo](https://github.com/linebender/resvg)); **shapely** 2.2.0 (BSD-3) for overlap, clearance and safe-area checks at the 7 sizes [doc] ([PyPI](https://pypi.org/project/shapely/)) | SVG output from gpt-image-2.6 or Recraft V4.1 vector [vendor]; Inkscape 1.4 `--actions` for booleans | text-to-SVG research models (StarVector, OmniSVG): a 2026 benchmark found 497 of 500 StarVector outputs unparsable [community] |
| 6a Colour script | **ColorAide** 8.17.1 (MIT): harmonies, CIEDE2000 distance, snap to the nearest palette colour [doc] ([docs](https://facelessuser.github.io/coloraide/harmonies/)); **colour-science** 0.4.7 (BSD-3) for `.cube` LUTs [doc] ([read_LUT](https://colour.readthedocs.io/en/master/generated/colour.read_LUT.html)) | - | - |
| 6b Unlit textures | generate flat-lit in the first place: "unlit, flat colour, no shadows, no highlights" plus a flat-lit reference image in every call (the style-lock pack) [inference] | **Marigold-IID-Lighting** v1-1 to strip baked light from a stubborn image (albedo + shading + residual, ~768 px; weights RAIL++-M, commercial use with use restrictions) [doc] ([model card](https://huggingface.co/prs-eth/marigold-iid-lighting-v1-1)); Qwen-Image-Edit "remove lighting" LoRAs (licences vary per LoRA) | RGB-X and compphoto Intrinsic (non-commercial/academic; RGB-X needs 12 GB VRAM); IntrinsicAnything (registration licence). A 2026 paper reports physics-based delighting often fails on stylised art [unverified] |
| 6c Inpaint and edge pass | **big-lama** (Apache-2.0, runs on CPU) for small clean-ups [doc] ([repo](https://github.com/advimman/lama)); FLUX.1 Fill [pro] / FLUX edit masks via the BFL API, or the OpenAI mask edit, for creative fills [doc] ([BFL docs](https://docs.bfl.ai/flux_tools/flux_1_fill)); **SAM 2.1** masks (Apache-2.0) [doc] ([repo](https://github.com/facebookresearch/sam2)); edge checks as a short **OpenCV** (Apache-2.0) + scikit-image + ColorAide script: halo colour, stray islands (connected components), alpha steps; pymatting foreground estimation for fringes | SAM 3 / 3.1 (royalty-free SAM licence, gated download, needs CUDA 12.6+, so a driver update first) [doc] ([licence](https://raw.githubusercontent.com/facebookresearch/sam3/main/LICENSE)) | IOPaint (archived 2025-08-13); FLUX.1 Fill [dev] (non-commercial weights); SDXL inpaint 0.1 |
| 6d Shading layer | **Laigter** 1.14.0 (GPL-3.0 tool, `--no-gui` CLI) for normal maps of symbols and UI [doc] ([repo](https://github.com/azagaya/laigter)); **Blender 4.2.3 headless**: one plane per asset with a Normal Map node and the per-game Sun from `art/lighting/rig.blend`, rendered with EEVEE Next, whose 4.2 passes include DiffDir (light without albedo), Shadow and AO, exported as the shade layer [measured: read-only probe of the installed Blender 4.2.3, 2026-12-05]. Render shade layers with the Standard view transform so they stack linearly; grade once in post | StableNormal (Apache-2.0) and MoGe-2 normal (MIT) for characters and props [doc] ([StableNormal](https://github.com/Stable-X/StableNormal), [MoGe](https://github.com/microsoft/MoGe)); Marigold Normals (RAIL++-M); Depth Anything 3 Mono-Large/Base or V2-Small (the only Apache-2.0 sizes) for height and Z-fog [doc] ([DA3](https://github.com/ByteDance-Seed/Depth-Anything-3)) | DSINE, Depth Anything V2 Base/Large, DA3 Large/Giant (non-commercial); SpriteIlluminator ($49.99, GUI only, no documented CLI); IC-Light (outputs a relit image, never a separate light layer) [doc] ([IC-Light](https://github.com/lllyasviel/IC-Light)); Cycles for this job (no Shadow pass in 4.2) |
| 6e Scene lighting and atmosphere | build time: **Blender compositor** Glare node (Bloom, Fog Glow, Streaks, Ghosts, Simple Star), Sun Beams, Mist/Depth, Defocus, each saved as its own layer [doc] ([Glare node](https://docs.blender.org/manual/en/latest/compositing/types/filter/glare.html)); runtime: Pixi 8 `add`/`screen`/`multiply` blend modes and `ParticleContainer` dust (phone-safe) | pixi-filters 6.1.5 `GodrayFilter` / `AdvancedBloomFilter`, desktop tier only and on bounded areas (live filters are the biggest phone cost, per `slot-frontend-performance`) [doc] ([filters](https://github.com/pixijs/filters)) | normal-mapped 2D lighting at runtime: no maintained Pixi v8 library (pixijs/lights targets v7; pixijs-light2d 1.0.3 is a 9-star package) |
| 7 Post | one per-game `.cube` LUT through ffmpeg `lut3d` or Pillow `Color3DLUT`; Pillow UnsharpMask; **ImageMagick** `montage` contact sheets [doc] ([montage](https://imagemagick.org/montage/)); **NVIDIA FLIP** 1.7 (BSD-3, CLI) for before/after drift [doc] ([repo](https://github.com/NVlabs/flip)) | - | - |

No new MCP server is needed for these steps: they are Python scripts plus Blender headless, which the agents already
run (the Blender MCP stays for interactive look-and-adjust). GPL tools (Blender, Laigter, Inkscape) are used only at
build time; the game ships their output images, not the tools [unverified: not checked on the GPL FAQ]. Local models
must fit the studio PC's RTX 3070 Laptop GPU (8 GB VRAM, 16 GB RAM); VRAM use of Marigold and SAM 3 on 8 GB is not yet
measured.

### 6.3 Gate criteria (pass/fail)

Each gate writes one report and prints one verdict line (6.8): `[G1 brainstorm]`, `[G2 research]`, `[G3 outline]`,
`[G4 rough-draft]`, `[G5 basic-shapes]`, `[G6 design]`, `[G7 format]`, each followed by `: PASS` or `: FAIL`.

**Gate 1 - Brainstorm** (`[G1 brainstorm]`)

| Check | Pass if | Checked by |
|---|---|---|
| Brief | one page: theme, core mechanic, target modes, >= 2 bonuses, reference games named | schema (draft `game.yaml`) |
| Distinct bonuses | each bonus mode lists >= 1 mechanic, >= 1 background variant, >= 1 music cue and >= 1 transition not used in base or in another bonus | slot-game-designer + script |
| IP and clones | every reference game and any third-party IP listed; no name, mechanic set or art direction copied from one reference | slot-game-designer + owner |
| Sign-off | owner picks this concept and approves the brief | owner |

**Gate 2 - Research** (`[G2 research]`)

| Check | Pass if | Checked by |
|---|---|---|
| Math feasibility | concept sims run for every mode; target RTP inside 96.00-96.70%; max win and its odds stated; mode count <= 20 | stake-math-engineer |
| Engine rules | brief checked against current `skills/stake-approval-checklist` and `skills/stake-math-workflow`; any rule newer than the skill flagged with its source | slot-frontend-researcher |
| Research note | every claim in `docs/research.md` tagged and sourced with URL and date | script |
| Moodboard | every image in `art/moodboard/` has a source and a licence note; reference only, never shipped | script |
| Tool picks | every tool beyond the kit listed with version, licence and verdict (section 7) | script; owner approves anything that costs money |

**Gate 3 - Outline** (`[G3 outline]`)

| Check | Pass if | Checked by |
|---|---|---|
| Schemas | every file in `contracts/` and `art/scene_map.yaml` validates | schema |
| Symbol table | every paytable symbol ID has a row (tier, master size, required clips, cues) | schema + script |
| Clips and cues | every symbol class has its clip rows; every event in `features.json` and `screens.json` has a cue key | script |
| Assets | every symbol, background, UI component and FX has a row in `assets.json` (name, scene-map layer, master size) | script |
| Ladder and timing | game overrides of the kit's win ladder and spin timing stated, or "kit default" | schema |
| Budgets | `budgets.json` states memory, cold load, frame and byte limits (kit defaults or tighter) | schema |
| Scene map | key light direction and angle, colour temperature, fill and rim stated; every visible element has a layer, a position band and a light-facing note | script |
| No generation | 0 rows in `art/provenance.jsonl` | script |
| Art bible | skeleton has all nine section headings | script |
| Sign-off | owner approves the outline and the scene map | owner |

**Gate 4 - Rough Draft** (`[G4 rough-draft]`)

| Check | Pass if | Checked by |
|---|---|---|
| Types and tests | `tsc` 0 errors; unit tests pass (book player over fixture books) | npm scripts |
| Outside hosts | 0 `http(s)://` URLs outside the RGS allow-list; 0 absolute `/` asset paths | lint |
| Fonts and emoji | 0 system fonts; 0 emoji in UI strings | lint |
| Tier flags | phone tier switched on; every phone-tier flag read is also written | kit contract test |
| Kit pin | `@studio/kit-*` pinned to a released version; no local patches | script |
| End to end | through `__qa`: base spin, every mode, buy panel, replay and resume each reach round end | Playwright + mock RGS |
| Draft books | 1,000 random books per mode replay with 0 exceptions; shown win == book payout x bet | Playwright + mock RGS |
| Resume and replay | reload mid-bonus resumes; replay URL plays the round | stake-rgs-engineer script |
| Bets | default bet on every refresh, bet ladder, decimals per currency including social | script |
| Social | 0 restricted phrases (the skill's table) | script |
| Math changes | if the design changed the math, the Gate 2 feasibility numbers still pass | stake-math-engineer |
| Layout probe | at all 7 sizes: every control inside the viewport and not overlapped | Playwright |
| Console and network | 0 console errors; 0 external requests | CDP |

**Gate 5 - Basic Shapes** (`[G5 basic-shapes]`)

| Check | Pass if | Checked by |
|---|---|---|
| Flat only | every draft is one tone or greyscale with no texture | script (colour count per draft) |
| Picks | owner picked one draft per element; picks recorded in `art/shapes/picks.json` | owner |
| Overlap and clipping | picked shapes in the real layout: 0 overlaps and 0 clipped elements at all 7 sizes | Playwright |
| Silhouette | every symbol tier tells apart as black shapes at 64 px; high, low and Wild never confused | judge + owner |
| Value hierarchy | in greyscale at Mobile S (320x568), Wild and Scatter read first, then highs, then lows [proposal] | judge panel |
| Board share | board area >= 40% of the window at every size [proposal; calibrate on the studio's best-rated game] | Playwright |
| Animatics | grey-box spin and win-tier timings within ±10% of the spin-timing and win-ladder config [proposal] | script on `__qa` timings |
| Judges | each dimension >= 2/3 with evidence | judge panel |
| Sign-off | owner approves = form lock; any later change to silhouette, layout or hierarchy reopens Gate 5 | owner |

**Gate 6 - Design** (`[G6 design]`; each step writes its checks under its step ID, `6a.*` to `6e.*`, and the next
step starts only when they pass)

*Steps 6a-6e (6.2)*

| Check | Pass if | Checked by |
|---|---|---|
| 6a Colour script | `palette.json` has 5-8 named hex swatches with roles (one win accent, one Wild accent); the colour script covers scene, board, symbols and UI | script + owner |
| 6b No baked lighting | 0 cast shadows, highlights or rim light in any `base.webp` | judge panel + script [proposal] |
| 6b Palette | >= 90% of opaque pixels of each asset within ΔE2000 <= 10 of a bible swatch [proposal] | script |
| 6b Generic-AI lint | 0 system fonts as primary family, 0 emoji code points, 0 gradients or glow borders outside the bible's allow-list | script |
| 6c Edges | no key-colour or fringe hue in the 2 px alpha edge band; 0 stray pixel islands; alpha steps under threshold [proposal]; 0 cut-off parts; 0 seams between parts | script + zoomed contact sheet |
| 6d Shading | every `shade.webp` rendered from `art/lighting/rig.json`; light direction == scene map; `base.webp` hash unchanged | script |
| 6e Lighting | every light layer marked build-time or runtime in `layers.json`; light direction == scene map; base and shade hashes unchanged | script |

*Vertical slice (3 symbols + 1 bonus intro, before any volume production)*

| Check | Pass if | Checked by |
|---|---|---|
| Bible | all nine sections present and non-empty | script + owner |
| Clips | the slice symbols and the bonus intro pass every animation check below | script |
| On the kit | base spin + one big win + the bonus intro at Popout S (400x225) and Mobile S (320x568) with 0 clipped controls | Playwright |
| Memory | board <= 300 MB in the iPhone 12 harness, runtime light layers included | memprobe |
| Judges | each dimension >= 2/3 with evidence | judge panel |
| Sign-off | owner approves the slice = surface lock; any later change to palette, line weight or light reopens it | owner |

*Asset lint (every asset)*

| Check | Pass if | Checked by |
|---|---|---|
| Naming | 100% match `sym_<id>_<state>`, `bg_<state>_<ratio>`, `ui_<component>`, `fx_<name>` | script |
| Masters | symbols >= 512 px, premium and Wild >= 1024 px; backgrounds have 3840x2160 and 2160x3840 masters | script |
| Layers | every asset folder has `base`, `mask`, `shade` and `layers.json`; `light` where the scene map lights it | script |
| Duplicates | pHash Hamming distance between any two symbols >= 10 [proposal]; colorhash flags same-hue tiers | imagehash |
| Phone copies | FLIP mean error vs master <= 0.05 [proposal] | flip-evaluator |
| Art drift | every asset passes the 6b palette check; contact sheet of all symbols judged against the slice, each dimension >= 2/3 | script + judge panel |
| Provenance | every file has a row: model ID + snapshot, prompt hash, reference IDs, tool licence; 0 non-commercial models | script |
| Orphans | 0 files not referenced by a contract or the manifest | script |

*Animation (clip contract)*

| Check | Pass if | Checked by |
|---|---|---|
| Coverage | every symbol has `land` + `win`; highs, Wild, Scatter add `idle`; Scatter/Bonus add `anticipate` + `trigger` | script on `.skel`/JSON or rig manifest |
| Durations | land 150-350 ms; win 1.5-3.0 s; idle loop 2-6 s; trigger 3-5 s [proposal, from vendor ranges] | script |
| Uniqueness | no two symbols' `win` keyframes identical after attachment names are stripped | script |
| Sync | every `land`, `win`, `trigger` carries an impact event | script |
| Mascot | skeletal (evaluated each frame) or >= 24 unique frames/s baked; loop seam pixel diff under threshold | script |
| Version | export major.minor == runtime (4.2) | script |
| Atlas | pages <= 2048 on the low tier; one page per symbol skeleton where possible | script |
| Contact sheets | one sheet per symbol (land, win, idle frames) rendered for the owner; 0 open notes | script + owner |

*Audio*

| Check | Pass if | Checked by |
|---|---|---|
| Loudness | 3-5 min scripted autoplay capture at -18 LUFS ±2 integrated | ffmpeg `ebur128` |
| Peaks | every file <= -1 dBTP | ffmpeg |
| Balance | base and bonus music loops within ±1 LU | script |
| Contrast | bonus music differs from base in tempo or key and instrumentation | owner or judge |
| Coverage | every cue key has a file and a bus tag; 0 orphan files | script |
| Licence | every file has a provenance row; 0 NC or Udio sources; AI SFX from paid plans only | script |
| Seams | sample jump at each loop point under threshold | script |

*Finished look*

| Check | Pass if | Checked by |
|---|---|---|
| UI kit skin | bet bar and HUD themed by the accent token only, from the bible palette | script |
| Judges | each dimension >= 2/3 on the full contact sheet | judge panel |
| Sign-off | owner approves the finished look | owner |

**Gate 7 - Format** (`[G7 format]`; budgets [measured] unless marked; every budget and layout check also runs with
the phone tier forced on)

*Post and packing*

| Check | Pass if | Checked by |
|---|---|---|
| Post | colour grade and sharpening applied from `art/post.json`; the 6c edge checks pass again on every composite; zoomed contact sheet approved | script + owner |
| Bytes | JS+CSS <= 2 MB; total <= 20 MB; first playable 8-15 MB | byte script |
| Transcoder | KTX2/Basis JS + WASM in `dist/`; transcoder path local | script |

*Budgets, layout and visual*

| Check | Pass if | Checked by |
|---|---|---|
| Memory | <= ~300 MB board, <= ~310 MB buy panel, <= ~400 MB bonus peak | memprobe |
| Cold load | spin-ready <= ~10 s at 20 Mbps / 60 ms | `loadtime.py` |
| Frames | p95 <= ~24 ms at 4x throttle in iPhone emulation; LoAF count in a spin -> big win -> bonus run no higher than the Gate 6 slice's [proposal] | `lag.py` + LoAF |
| Draw calls | per `__qa` state <= slice count + 20% [proposal] | Spector.js |
| Console and network | 0 console errors; 0 external requests | CDP |
| Layout | at all 7 sizes: every control inside the viewport and not overlapped; 0 text overflow; text >= 10 px | Playwright |
| Visual | baselines approved for every `__qa` state x 7 sizes; diffs within per-shot `maxDiffPixelRatio` | Playwright |
| WebKit | Playwright WebKit run through one bonus: 0 errors | Playwright WebKit |
| Soak | 100 spins: no allocator grows round over round | `soak.py` |

*Math and text*

| Check | Pass if | Checked by |
|---|---|---|
| Compliance | every mode inside 96.00-96.70% RTP and the other publisher rules in `skills/stake-math-workflow` | math tools |
| Final books | the Gate 4 RGS checks (1,000-book replay per mode, resume and replay, bets, social) pass again on the final books | Playwright + mock RGS |
| Rules screen | RTP and max win shown == publish files | script |
| Text | replay, social and locale strings: 0 restricted phrases; 0 missing keys in any shipped locale | script |

*Review and delivery*

| Check | Pass if | Checked by |
|---|---|---|
| Checklist | every item in `skills/stake-approval-checklist` PASS | stake-approval-reviewer (`--json-schema`) |
| Panel | 3 passes sum >= 7.5/9 equivalent; panel calibrated on >= 20 past outcomes [proposal] | judge panel |
| Device | 10-15 min on a real iPhone 12-class phone on iOS 18 through >= 1 bonus: 0 reloads, 0 visual faults; WASM probe result logged | owner (cloud device or own phone) |
| Owner play | >= 15 min | owner |
| Freeze | build hash recorded; any change re-runs the Gate 4 and Gate 7 checks | script |
| Upload | every file's etag == local MD5; stale files deleted | publish tools |
| Live | launcher serves the version; 0 console errors; Popout S check on the live build | script + owner |
| Header | live CSP diffed against the kit's expected header; any change flagged | script |
| Lobby | 3:4 tile and 16:9 cover cut from the same master key art | owner |
| Publish | owner presses Publish | owner |

### 6.4 New agents and skills (keep the set small)

| Name | Type | Job | Why it is new |
|---|---|---|---|
| `slot-art-director` | agent + `slot-art-bible` skill | writes the scene map and the bible; makes the flat-shape drafts, colour script, unlit textures, inpaint and edge pass, shading and lighting layers (6.2) with pinned models, references and the per-game lighting rig; builds the style-lock pack; runs the Gate 5 and Gate 6 judges; cannot sign either gate | nobody owns art consistency today |
| `slot-game-designer` | agent | Brainstorm brief; base vs bonus contrast, win ladder, spin timing, anticipation; writes `features.json` and `screens.json` | "every bonus feels the same" |
| `slot-audio` | skill (agent later if volume grows) | cue list, licences, loudness, sprites | no audio guidance exists |
| `slot-kit` | skill | start a game from the template, upgrade the kit, add a feature package | replaces fork-and-patch |
| `slot-gates` | skill + `qa/run_gates.py` (a script, not an agent) | runs Gates 1-7 and writes reports | pass/fail must not depend on an LLM reading a trace |

Existing agents gain tools, not siblings: `slot-frontend-researcher` (the Research stage note), `slot-animator`
(Spine CLI wrapper, clip contract, grey-box animatics), `slot-asset-optimizer` (clean-up stack, inpaint and edge pass,
post and packing, provenance), `slot-frontend-perf` (Chrome DevTools MCP, Spector.js), `stake-approval-reviewer`
(judge panel, JSON-schema output). That makes 9 agents, not 49: Anthropic's own advice is to start simple and add
complexity only when it measurably helps [doc] ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)).

### 6.5 Folder layout every game follows

```
<game>/                        one repo per game (art in Git LFS)
  game.yaml                    Brainstorm brief: theme, modes, features, kit version, overrides
  docs/
    research.md                Research note, sourced and dated
    art_bible.md               skeleton at Outline, complete in Design
    design.md                  feature depth, base vs bonus contrast
  contracts/                   machine-checked specs (Outline); schemas live in @studio/kit-qa
    symbols.json               from the paytable
    features.json              modes and feature flows
    screens.json
    clips.json
    audio_cues.json
    assets.json
    budgets.json
  art/
    moodboard/                 Research references with source + licence (never shipped)
    scene_map.yaml             Outline: key light, setting, layers, position bands
    scene_map.svg              the same as a simple diagram
    shapes/                    Basic Shapes: <element>/draft_<n>, picks.json
    style_lock/                palette.json, colour_script.png, refs/, do_dont/
    lighting/                  rig.blend + rig.json: the one light every shade layer renders from
    <asset>/                   one folder per asset, one file per layer (masters: symbols 512/1024,
                               backgrounds 3840x2160 + 2160x3840)
      base.webp                  original graphic: unlit albedo, lossless
      mask.png                   inpaint and edge mask
      normal.png, depth.png      shading inputs
      shade.webp                 shading layer
      light.webp                 lighting and atmosphere layer(s)
      layers.json                blend mode and build-time or runtime, per layer
    post.json                  Format: colour grade + sharpening settings
    parts/                     parts sheets and cut parts for rigs
    provenance.jsonl
  anim/
    animatics/                 Basic Shapes: grey-box spin and win-tier timing
    spine/                     .spine projects + export settings JSON
    blender/                   .blend + rig scripts
    export/                    .skel, .atlas, pages; live-rig JSON
    fx/                        flipbook sources, emitter JSON, shaders (.frag)
  audio/
    src/                       WAV 48 kHz
    provenance.jsonl
  math/                        math-sdk game folder; publish_files/
  frontend/
    package.json               pins @studio/kit-* versions
    vite.config.ts             base: './'
    src/                       game-specific TS only
    raw-assets/                AssetPack input (art, anim/export, audio, fonts)
    dist/                      upload folder (built, not committed)
  qa/
    fixtures/                  one book per state: each win tier, each trigger, bonus end
    baselines/                 chromium-win32/*.webp, webkit-win32/*.webp
    reports/<date>/            G1-brainstorm.json ... G7-format.json, traces
```

Studio level: `studio-kit/` (packages `core`, `ui-kit`, `fx`, `audio`, `qa`, `art-tools` (Python), `templates/game`)
and this repo as the studio plugin (`skills/`, `agents/`, `hooks/`, `bin/`, `.mcp.json`, `agenthub/`).

### 6.6 File formats between stages

| Between | Format | Rule |
|---|---|---|
| Brief -> all | `game.yaml` | names the kit version |
| Specs | JSON + JSON Schema | validated on every write by a hook |
| Scene map | YAML + SVG diagram | key light direction and angle, colour temperature, fill and rim; layer, position band and light-facing note per element |
| Flat-shape drafts | SVG or greyscale PNG [proposal; set with the tools pick in 6.2] | drawn in the kit's layout coordinates |
| Style lock | `palette.json` (hex + role), colour-script PNG, reference PNGs | sent with every generation call |
| Art layers | lossless WebP or PNG RGBA, straight alpha, one file per layer per asset (`base`, `mask`, `normal`, `depth`, `shade`, `light`) + `layers.json`; PSD only as a layered working source | sizes per the Gate 6 asset lint; `base` stays unlit |
| Lighting rig | `rig.blend` + `rig.json` (direction, angle, colour temperature, fill, rim) | one per game; every shade layer renders from it |
| Provenance | JSON Lines, one row per file | model + snapshot, prompt hash, refs, licence |
| Rigs | Spine `.skel` (binary) + `.atlas` + pages; or live-rig JSON + atlas | binary is "smaller in size and faster to load" [doc] ([spine-pixi](https://esotericsoftware.com/spine-pixi)) |
| FX | PNG sequences -> sheets; emitter JSON; GLSL `.frag` | one texture source per emitter |
| Shipped textures | WebP default; KTX2 (ETC1S/UASTC) for large art; PNG fallback | AssetPack manifest |
| Fonts | WOFF2 subsets; BMFont XML/JSON + pages | licence text shipped |
| Audio | WAV source; `.m4a` (AAC) first + `.webm` (Opus); JSON offset map | no `blob:` URLs for `<audio>` |
| Math | math-sdk publish files | per `skills/stake-math-workflow` |
| QA | WebP baselines; gate reports JSON; traces JSON | reports kept per date |
| Upload | `frontend/dist/`: `index.html` + assets, relative paths | |

### 6.7 Shared code: one versioned kit, not forks

The kit is one monorepo of npm packages, released with semver tags (Changesets). A game depends on released versions
only. A bug found in one game is fixed in the kit, gets a contract test that fails on the old behaviour, and reaches
other games when they bump the version and re-run the Gate 4 and Gate 7 checks. Stake's web-sdk shows the same shape (apps plus shared
`packages/*`, Storybook stories per bookEvent) [doc] ([web-sdk](https://github.com/engineio/web-sdk)); the kit keeps
the shape and the fixture-book idea, and drops Svelte and the stale pins. Keep `qa/fixtures/` books per state so the
same books drive unit tests, screenshots and the judge panel. Art lives in Git LFS; free GitHub plans include 10 GiB
storage and 10 GiB bandwidth, and CI checkouts use that bandwidth, so cache LFS objects in CI [doc]
([Git LFS billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)).

### 6.8 Handover: stage reports, hooks and sign-offs

Every stage writes one report file and prints one verdict line the hub can parse. Agents pass file paths, not prose,
which avoids the "game of telephone" Anthropic saw in multi-agent runs [doc]
([multi-agent research](https://www.anthropic.com/engineering/multi-agent-research-system)).

```json
{
  "gate": "G7 format", "game": "<slug>", "commit": "<sha>", "kit": "core@1.4.0",
  "ran": "2026-12-04T18:00:00Z", "result": "FAIL",
  "checks": [
    {"id": "mem.board", "value": 287, "limit": 300, "unit": "MB", "pass": true},
    {"id": "mem.bonus", "value": 431, "limit": 400, "unit": "MB", "pass": false},
    {"id": "layout.popS.overlap", "value": 0, "limit": 0, "unit": "boxes", "pass": true}
  ],
  "artefacts": ["qa/reports/2026-12-04/G7-format/trace_bonus.json", "qa/reports/2026-12-04/G7-format/popS.webp"]
}
```
Verdict line: `[G7 format]: FAIL mem.bonus 431>400 MB`. The seven line IDs are `[G1 brainstorm]`, `[G2 research]`,
`[G3 outline]`, `[G4 rough-draft]`, `[G5 basic-shapes]`, `[G6 design]` and `[G7 format]`; the hub matches
`[G<n> <stage>]: PASS` or `: FAIL` plus the first failing check. Each gate script exits non-zero on FAIL.

| Hook | Matcher | Runs | Blocks |
|---|---|---|---|
| `PostToolUse` | Edit or Write on `contracts/*.json` or `art/scene_map.yaml` | schema validation | exit 2 with the error |
| `PostToolUse` | Edit or Write on `frontend/src/**` | Gate 4 fast lint (< 5 s): outside URLs, absolute paths, fonts, emoji, tier flags | exit 2 |
| `SubagentStop` | slot-art-director, slot-animator, slot-asset-optimizer | the current Gate 6 step's checks (6a-6e), the clip contract and the asset lint | `decision: block` until pass; stop blocking after 3 tries |
| `PostToolUse` | the agenthub tool call that marks a hub task done (or the hub runs the gate itself before it marks the task done) | the gate for that stage | exit 2 |
| `Stop` | main session, when `frontend/` changed | Gate 4 lint + layout probe, `asyncRewake` | retry cap in `${CLAUDE_PLUGIN_DATA}` |
| CI (optional) | push to the game repo | Gate 4 lint + Playwright layout-only on Linux | job fails |

Exit 2 on `Stop` and `SubagentStop` sends Claude back to work; `asyncRewake` runs a hook in the
background and wakes Claude on exit 2 [doc] ([hooks](https://code.claude.com/docs/en/hooks)). `TaskCompleted` is not
used: it fires when an item on Claude Code's own task list is marked complete, not when an agenthub task finishes
[doc], so a hub gate hangs off `PostToolUse` on the hub's completion tool, or lives in the hub [inference]. Headless `claude -p`
without `--bare` runs the repo's hooks; with `--bare` hooks do not run [doc]
([headless](https://code.claude.com/docs/en/headless)). CI keeps to layout assertions, not pixel baselines: standard
runners have no GPU, WebGL needs `--enable-unsafe-swiftshader`, and SwiftShader renders differently from the owner's
GPU [doc] ([Chromium SwiftShader](https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/swiftshader.md)).
Linux minutes cost $0.006 against $0.062 for macOS, inside a $12/month allowance on GitHub Free [doc]
([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Art and animation
baselines stay on the owner's machine.

**Owner sign-off points**

| Point | What the owner decides |
|---|---|
| Gate 1 - Brainstorm | picks the concept; approves the brief, the mode list and the bonus contrast |
| Gate 2 - Research | approves any tool pick that costs money |
| Gate 3 - Outline | the spec and the scene map (light, setting, layers) |
| Gate 5 - Basic Shapes | one flat draft per element = form lock; reopening Gate 5 is the only way to change silhouette, layout or hierarchy |
| Gate 6 - Design | the colour script (6a); the vertical slice = surface lock, and reopening it is the only way to change palette, line weight or light; the finished look |
| Any time | single feedback voice: boxed notes on screenshots, 2-3 rounds per asset |
| Gate 7 - Format | the post contact sheet; 15 min phone play; device soak result; go or no-go; presses Publish; approves lobby art |

---

## 7. Adopt now, trial, skip: the main list

This table holds every verdict that changes what the studio builds or buys. Section 4 also has minor verdicts that
are not repeated here: `pixi-reels` (Trial after a licence check), Practical-RIFE, free-tex-packer-core, KodeLife,
SHADERed, Tiled/LDtk, color-matcher (internal tools only), `comfy-mcp` (Later), Playwright WebKit smoke tests,
Playwright on real iOS, the BrowserStack and ElevenLabs MCPs, the Blender MCPs (community: keep; Blender Lab: skip for
now), agenthub (keep) and the Genielabs Spine skill.

| Item | Verdict | Reason | Effort [estimate] |
|---|---|---|---|
| Studio kit (TS + PixiJS 8.23 + Vite, versioned packages) | Adopt now | Engine's stack; fixes fork drift | 2-4 weeks |
| Spine Professional seat + spine-pixi-v8 4.2.120 | Adopt now | per-symbol clips; licence needs a seat | $379-449; 1 day |
| Spine CLI wrapper | Adopt now | headless export and pack with exit codes | 1 day |
| Blender live rigs (keep) | Adopt now | proven path; memory-cheap | - |
| Blender parts -> Spine JSON writer | Trial | one rig pipeline, Spine runtime | 3-5 days |
| Spine 4.3 | Trial | sliders, low-fps physics; later | 1-2 days test |
| GSAP 3.15 | Adopt now | settled | - |
| `ParticleContainer` + `@spd789562/particle-emitter` | Adopt now | only maintained MIT v8 emitter | 1 day |
| `pixi-v8-particles` | Trial | young alternative | hours |
| `pixi-filters` 6.1.5 | Adopt now | v8-native FX | - |
| Blender-baked flipbooks | Adopt now | flat iPhone GPU cost | - |
| EmberGen Indie | Trial (if needed) | volumetric fire | $300 |
| AssetPack 1.7.0 pinned | Adopt now | Pixi manifest; stale, so pin | - |
| KTX2 via basisu / `ktx create`, bundled transcoder | Adopt now | 8 bpp ASTC vs 32 bpp RGBA in GPU memory | 1-2 days |
| sharp, oxipng, pngquant, cwebp, avifenc | Adopt now | CLI raster stack | - |
| TexturePacker 9 | Trial (optional) | GUI multipack | $49.99 (1 year of updates) or $129 (lifetime); CI needs the Docker/CI licence |
| Howler 2.2.4 pinned | Adopt now | proven; unmaintained | - |
| `@pixi/sound` 6.x | Trial | maintained alternative | 1-2 days |
| ffmpeg loudnorm + ebur128 + sprite script | Adopt now | -18 LUFS / -1 dBTP gate | 1 day |
| Lyria via Vertex AI (Preview, Pre-GA terms); ElevenLabs paid v3; Sonniss; Freesound CC0 | Adopt now | licence-clean sources; keep a licence log, since Lyria 3 is not GA | - |
| Stable Audio | Trial | free under $1M revenue | hours |
| GLSL `Filter.from` template + glslViewer | Adopt now | headless shader review | 1 day |
| Kit `ui-kit` plain bet bar + DOM HUD | Adopt now | themed bars mark down; measurable | in kit |
| AssetPack MSDF + SnowB + licensed faces | Adopt now | "standard fonts" tell | per game |
| `@pixi/layout`, `@pixi/ui` | Trial | in-canvas panels only | hours |
| Figma or Penpot MCP | Trial | only if designing there | hours |
| Image-API scripts + reference pack + native transparency | Adopt now | style lock at source | 1-2 days |
| Per-game style LoRA (hosted or Apache weights) | Trial | strongest lock | ~1 day per game |
| Qwen-Image-Layered; Scenario/Layer parts sheets | Trial | rig parts from art | hours each |
| BiRefNet + pymatting; rembg with explicit model | Adopt now | MIT; no NC default | 1 day |
| Real-ESRGAN; imagehash; FLIP | Adopt now | upscale, duplicates, drift | 1 day |
| SeedVR2; vtracer | Trial | painterly upscale; SVG icons | hours |
| fal or Replicate MCP | Trial | model exploration | hours |
| Playwright Test + `page.clock` + `__qa` + 7-size layout asserts | Adopt now | Popout S; repeatable shots | 3-5 days |
| odiff; Argos | Trial | speed; review UI | hours |
| memprobe gates + spin-ready mark + LoAF | Adopt now | calibrated budgets | 1-2 days |
| Spector.js draw-call ceiling | Trial -> Adopt | batching regressions | 1 day |
| Chrome DevTools MCP | Adopt now | agent diagnosis | hours |
| Real-iPhone cloud check per submission | Adopt now | only real WebKit-on-iOS signal | BrowserStack Live ~$468/year (billed annually) or Sauce Live $49 a month when used |
| Studio plugin + private marketplace | Adopt now | one install for every game | 1-2 days |
| pixijs-skills, skill-creator, plugin-dev, typescript-lsp, pyright-lsp; `playwright` (MCP) for ad-hoc diagnosis only | Adopt now | official building blocks; gates use Playwright Test, not the MCP | hours |
| hookify; claude-code-action | Trial | rule hooks; PR review | hours |
| Gate runner + hooks + stage reports (Gates 1-7, one per standard stage) | Adopt now | numbers before submission | 3-5 days |
| Owner's graphics layer order: scene map -> flat shapes -> colour script -> unlit textures -> inpaint and edge pass -> shading layer from one lighting rig -> lighting and atmosphere layers -> post | Adopt now (owner's rule) | one light for every asset; edges fixed before stacking; no baked lighting to fight | per game |
| Edge-check script (fringe colour, stray islands, alpha steps) and layer-hash checks | Adopt now | runs on every asset in 6c and again on composites in Format | 1-2 days |
| Graphics construction core: resvg + shapely, ColorAide + colour-science, big-lama + SAM 2.1 + OpenCV edge checks, Laigter + Blender 4.2 EEVEE shade passes from one rig, Blender compositor atmosphere layers, LUT + FLIP post | Adopt now | the owner's layer order runs headless, licence-clean | 3-5 days to script, then per game |
| Marigold-IID / StableNormal / MoGe-2 / Depth Anything 3 (Apache sizes); SAM 3; pixi-filters godrays/bloom (desktop tier) | Trial | delighting and normals for characters; richer runtime light | per game |
| Non-commercial weights (RGB-X, DSINE, DA V2 Base/Large, FLUX.1 Fill dev, 4x-UltraSharp); IC-Light for layers; runtime normal-mapped lighting libs | Skip | licence, or no separate light layer, or not maintained for Pixi v8 | - |
| New agents: slot-art-director, slot-game-designer; skills: slot-audio, slot-kit, slot-gates, slot-art-bible | Adopt now | owners for art, design depth, audio, kit, gates | 2-3 days |
| GitHub Actions Linux layout job | Trial | cheap layout CI | 1 day |
| Stake web-sdk fork | Skip | stale pins, WebGPU default | - |
| Phaser 4 / Phaser Editor | Skip | rewrite; no KTX2 | - |
| Godot, Defold, Cocos, GDevelop | Skip | rewrite; Spine and heap limits | - |
| Unity Web, Construct 3 | Skip | gambling-licence clauses | - |
| Rive, dotLottie, DragonBones, Live2D, Rigby2D, COA Tools 2 | Skip | separate canvases, WASM, dead or licence-gated | - |
| `@pixi/particle-emitter` 5.x, `custom-pixi-particles`, Effekseer, Houdini | Skip | not v8; GPL; no Pixi binding; overkill | - |
| Squoosh CLI, audiosprite, FMOD, Wwise, Suno, Udio | Skip | unmaintained, heavy or licence risk | - |
| FLUX [dev]/klein 9B local, UltraSharp, SUPIR, rembg default model | Skip | non-commercial | - |
| Lighthouse perf score, size-limit, `measureUserAgentSpecificMemory` | Skip | wrong tools for a canvas game | - |
| Lost Pixel, BackstopJS, Chromatic, Percy, dssim | Skip | archived, unmaintained, costly or AGPL | - |
| Playwright MCP (for gates), Spine/ffmpeg/ImageMagick/Aseprite/Lighthouse MCPs, engine MCPs | Skip | CLIs and scripts do it better | - |
| `webapp-testing`, `frontend-design`, 49-agent studio template | Skip | generic; heavy | - |

---

## Conclusion

The research changes the question. The studio asked which engine would lift its scores; the evidence says the engine
was never the limit. Every complaint on the list traces back to something nobody wrote down as a checkable rule: which
clips a symbol must have, which colours and line weights belong, what the bet bar looks like at 400x225, how much an
iPhone can hold. A kit matters less for its renderer than as the one place those rules run, so a lesson learned in one
review protects every later game instead of the one it came from. Measuring Engine's real CSP also removed a false
constraint: WebAssembly was never blocked, which means the studio can bundle a KTX2 transcoder today and that the case
against Godot, Defold and Unity rests on licence, size, Spine support and heap memory, not on policy.

The weak link in the proposal is judgement, not tooling. Scripts can prove that a clip exists, lasts 2 s and has a
sound event; they cannot prove it looks premium. Model judges help, but they share blind spots with the models that
made the art and flip verdicts with presentation order. Until a panel reproduces the studio's own past Engine
outcomes, the owner's eyes at Basic Shapes and Design and the owner's phone at Format stay in the loop, and the
cheapest quality lever left is spending more human attention on the three vertical-slice symbols than on the next
fifty.

---

## 8. Open questions, unverified claims and sources

### 8.1 Open questions

| Question | Why it matters | How to settle |
|---|---|---|
| Does iOS 18.6 Safari instantiate WASM under `'unsafe-eval'` without `'wasm-unsafe-eval'`? | the KTX2 transcoder on Engine's iPhone | boot-time probe in a scratch build, read on a cloud iPhone (Gate 7 - Format device check) |
| Which libktx version does Pixi 8.23 bundle for KTX2 (KTX2 loads through libktx from KTX-Software, not the Basis transcoder); does AssetPack write `.ktx2` or only `.basis`? | XUASTC decoding; pipeline output | read the package; encode one file and load it |
| Does Engine's CSP stay as measured? | read on two versions of one game, one day | Gate 7 header diff on every publish |
| Spine licence status (unknown) and whether Essential includes physics and sliders | runtime licence needs a seat; $379 is a sale price | buy Professional; ask Esoteric if Essential is ever enough |
| Web Audio `decodeAudioData` of Ogg/WebM-Opus on iOS 18.6 | codec order | device test |
| Lyria terms through OpenRouter or the Gemini API | music already made this way | read the pass-through terms; move to Vertex AI if unclear |
| Gambling clauses (Unity, Construct) | owner's view vs vendor wording | written vendor answer, if either is ever reconsidered |
| Pixi v8 + GSAP stepping under `page.clock`; Spector.js inside the game frame | the test hook design | one-day spike before building the Gate 4 and Gate 7 suites |
| Judge panel accuracy on slot art | Gates 5, 6 and 7 depend on it | calibrate on >= 20 past Engine outcomes |
| Can image models give unlit albedo reliably, and do normal/depth maps estimated from flat 2D art shade cleanly in Blender? | steps 6b and 6d of the owner's layer order depend on both | no quality comparison on stylised art was found (6.2); test Laigter vs StableNormal/MoGe-2 normals and flat-lit prompting vs Marigold-IID on the vertical-slice assets, and measure VRAM on the 8 GB RTX 3070 |
| Board share, value-hierarchy, animatic-timing, alpha-step and no-baked-lighting thresholds | all [proposal] | tune on the first game through all seven stages |
| Memory of Pixi vs Defold/Godot on an iPhone 12 | no same-device comparison exists | not worth measuring unless the base decision is reopened |
| Engine's official frontend docs | pages render as an empty shell or 404 to fetchers | read in the logged-in dashboard |
| NVIDIA driver (2024) vs current CUDA wheels | any local GPU clean-up | update before installing |
| Transparent output on gpt-image-2.6; contradictory OpenAI model lists | key-free cut-outs | test call before switching |
| Win ladder, spin timings, ΔE, pHash, FLIP and draw-call thresholds | all [proposal] | tune on the first kit game |
| Rigby2D claims; `pixi-reels` churn; web-sdk's closed PRs | watch items | revisit at the next tools review |

### 8.2 What could not be verified

A separate fact-check pass (2026-12-05) re-read the version, price, licence and bug claims against npm, GitHub, vendor
and doc pages. The corrections it found are folded into the text above: pixi-reels peers, device-cloud billing,
the Playwright scope, the hub-gate hook, WebKit 291677's status, TexturePacker tiers and Lyria's Preview status. The
claims below still rest on a secondary source, or could not be read, and are not relied on for any verdict.

| Claim | Where | Status |
|---|---|---|
| Safari needs `'wasm-unsafe-eval'` even with `'unsafe-eval'` | 3.1 | Apple forum thread not readable; the kit's boot probe and the device check settle it |
| Construct 3 runtime ~300 KB compressed; GDevelop 10.7 MB export and its Spine path | 3.2 | no primary source found |
| Construct Business plan "- email us" wording | 3.3 | the "Not for gambling related businesses" part is confirmed; the tail was not visible in the fetched page |
| A "Godot upload error" on Engine | 3.3 | community mention only, not reproduced |
| Blender Lab official MCP needs Blender 5.1+ | 4.1 | connector page only |
| Genielabs `spine-animation-ai` is PolyForm Noncommercial | 4.1 | reported by a researcher note, not confirmed on the repo |
| BiRefNet weights licence | 4.7 | the repo is MIT; the README states no separate licence for the weights, so MIT is assumed |
| The 2024 NVIDIA driver must be updated for current CUDA wheels | 4.7, 8.1 | not checked against a wheel's requirements |
| Physics-based delighting often fails on stylised art (2026 paper) | 6.2 | paper not re-read; flat-lit prompting is the default either way |
| GPL tools used at build time only do not affect the shipped game | 6.2 | the studio's reading of the GPL, not legal advice |
| VRAM use of the 6.2 trial models on the 8 GB RTX 3070 | 6.2 | not measured |
| Spine Enterprise threshold "$500,000 or more" vs "more than $500,000" | 4.1 | the purchase page says both; immaterial below $500k |
| No SharedArrayBuffer without COEP | 3.1 | settled platform rule, not re-fetched |

### 8.3 Sources (read 2026-12-04 unless dated)

**Engine, CSP, studio facts.** Live CSP header of the studio's own published game (measured 2026-12-04);
`research/engine_review_popout_2026-12-03.md`; `research/highpeaks_iphone_2026-12.md`;
`skills/stake-approval-checklist/SKILL.md`; MDN [script-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src) (2026-08-12),
[worker-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/worker-src),
[media-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/media-src);
[Esoteric: Use Spine with Stake Engine](https://esotericsoftware.com/blog/Use-Spine-with-Stake-Engine) (2026-08-04);
[engineio/web-sdk](https://github.com/engineio/web-sdk).

**PixiJS and web bases.** [PixiJS releases](https://github.com/pixijs/pixijs/releases);
[GC guide](https://pixijs.com/8.x/guides/concepts/garbage-collection);
[compressed textures](https://pixijs.com/8.x/guides/components/assets/compressed-textures);
[renderers](https://pixijs.com/8.x/guides/components/renderers); [filters](https://pixijs.com/8.x/guides/components/filters);
[ParticleContainer](https://pixijs.com/8.x/guides/components/scene-objects/particle-container);
[create-pixi](https://github.com/pixijs/create-pixi); [pixijs-skills](https://github.com/pixijs/pixijs-skills);
[pixi.js bundle](https://cdn.jsdelivr.net/npm/pixi.js@8.23.0/dist/pixi.min.mjs);
[Phaser releases](https://github.com/phaserjs/phaser/releases); [Phaser Editor](https://phaser.io/editor);
[phaser.io/llms.txt](https://phaser.io/llms.txt); [Phaser news 2026-07-23](https://phaser.io/news/2026/07/no-you-didn-t-miss-a-3d-update);
[pixi-reels](https://www.npmjs.com/package/pixi-reels); [slotplate](https://github.com/schmooky/slotplate).

**Editor engines.** [Godot web export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html);
[Godot loading test](https://github.com/JohannesDeml/Godot-Web-LoadingTest);
[Defold HTML5](https://defold.com/manuals/html5/); [Defold Bob](https://defold.com/manuals/bob/);
[Defold AI agents](https://defold.com/manuals/ai-agents); [Defold license](https://defold.com/license/);
[Defold Spine 4.3 thread](https://forum.defold.com/t/can-we-get-update-for-spine-4-3-on-defold/82855);
[Cocos build options](https://docs.cocos.com/creator/3.8/manual/en/editor/publish/build-options.html);
[It's FOSS on COCOS 4](https://itsfoss.com/news/cocos-4-game-engine/);
[Construct pricing](https://www.construct.net/en/make-games/buy-construct);
[Unity browser compatibility](https://docs.unity.com/en-us/engine/current/manual/platform-specific/webgl/intro/browsercompatibility);
[Unity loading test](https://github.com/JohannesDeml/UnityWebGL-LoadingTest);
[Unity gambling article](https://support.unity.com/hc/en-us/articles/28816599337236-Can-I-use-Unity-to-create-gambling-games-or-projects);
[GDevelop MCP](https://wiki.gdevelop.io/gdevelop5/interface/ai/mcp/);
[WebKit 300782](https://bugs.webkit.org/show_bug.cgi?id=300782); [WebKit 291677](https://bugs.webkit.org/show_bug.cgi?id=291677).

**Animation.** [Spine purchase](https://esotericsoftware.com/spine-purchase);
[Spine Runtimes License](https://esotericsoftware.com/spine-runtimes-license);
[Spine CLI](https://esotericsoftware.com/spine-command-line-interface);
[Spine JSON format](https://esotericsoftware.com/spine-json-format); [spine-pixi](https://esotericsoftware.com/spine-pixi);
[Spine 4.3 released](https://en.esotericsoftware.com/blog/Spine-4.3-released);
[Spine changelog](https://esotericsoftware.com/spine-changelog); [Spine metrics](https://esotericsoftware.com/spine-metrics);
[spine-pixi-v8 registry](https://registry.npmjs.org/@esotericsoftware%2Fspine-pixi-v8);
[Rive canvas vs webgl](https://rive.app/docs/runtimes/web/canvas-vs-webgl);
[dotlottie-web](https://github.com/LottieFiles/dotlottie-web); [DragonBonesJS](https://github.com/DragonBones/DragonBonesJS);
[Live2D licence](https://www.live2d.com/en/sdk/license/); [Rigby2D](https://github.com/jaisurya-dev-art/rigby2d);
[COA Tools 2](https://github.com/Aodaruma/coa_tools2); [MCP for Blender](https://github.com/ahujasid/mcp-for-blender);
[Glama Spine MCPs](https://glama.ai/mcp/integrations/spine);
[Formula Spin ad](https://djinni.co/jobs/817349-spine-animator-gambling-gamedev/);
[Push Gaming ad](https://pushgaming.teamtailor.com/jobs/5777493-senior-2d-animator).

**VFX, packing, audio, shaders, fonts.** [spd789562 emitter](https://github.com/spd789562/pixi-v8-particle-emitter);
[pixi-v8-particles](https://github.com/VasKostadinov/pixi-v8-particles); [pixi-filters](https://github.com/pixijs/filters);
[EffekseerForWeb](https://github.com/effekseer/EffekseerForWeb); [JangaFX pricing](https://jangafx.com/software/pricing);
[AssetPack releases](https://github.com/pixijs/assetpack/releases);
[AssetPack compress](https://pixijs.io/assetpack/docs/guide/pipes/compress/);
[TexturePacker](https://www.codeandweb.com/texturepacker/download);
[basis_universal](https://github.com/BinomialLLC/basis_universal);
[KTX-Software releases](https://github.com/KhronosGroup/KTX-Software/releases);
[caniuse ASTC](https://caniuse.com/wf-webgl-compressed-texture-astc); [caniuse Opus](https://caniuse.com/opus);
[howler releases](https://github.com/goldfire/howler.js/releases); [@pixi/sound](https://registry.npmjs.org/@pixi%2Fsound);
[loudnorm](https://ayosec.github.io/ffmpeg-filters-docs/8.0/Filters/Audio/loudnorm.html);
[ITU-R BS.2434](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BS.2434-2018-PDF-E.pdf);
[Vertex Lyria 3](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/lyria/lyria-3);
[ElevenLabs publishing](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform);
[Stability licence](https://stability.ai/license); [Sonniss](https://sonniss.com/gameaudiogdc);
[Freesound FAQ](https://freesound.org/help/faq/); [Suno help](https://help.suno.com/en/articles/9601665);
[glslViewer](https://github.com/patriciogonzalezvivo/glslViewer); [OFL FAQ](https://openfontlicense.org/ofl-faq/);
[AssetPack webfont](https://pixijs.io/assetpack/docs/guide/pipes/webfont/); [SnowB](https://github.com/SilenceLeo/snowb-bmf);
[Figma MCP](https://developers.figma.com/docs/figma-mcp-server/).

**Asset generation and clean-up.** [OpenAI edit API](https://developers.openai.com/api/reference/resources/images/methods/edit.md);
[OpenAI image guide](https://developers.openai.com/api/docs/guides/image-generation);
[Gemini image docs](https://aistudio.google.com/docs/image-generation);
[FLUX.2 klein](https://bfl.ai/blog/flux2-klein-towards-interactive-visual-intelligence);
[BFL NC licence](https://bfl.ai/legal/non-commercial-license-terms);
[Qwen-Image-Layered](https://github.com/QwenLM/Qwen-Image-Layered); [BiRefNet](https://github.com/ZhengPeng7/BiRefNet);
[rembg](https://github.com/danielgatis/rembg); [RMBG-2.0](https://huggingface.co/briaai/RMBG-2.0);
[pymatting](https://github.com/pymatting/pymatting); [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN);
[imagehash](https://github.com/JohannesBuchner/imagehash); [fal MCP](https://fal.ai/mcp);
[Comfy MCP](https://docs.comfy.org/agent-tools/mcp); [OpenArt AI clichés](https://openart.ai/blog/visual-cliches-that-scream-made-by-ai/);
[VSQUAD interview](https://vsquad.art/blog/interview/casual-game-arts-ai-era/).

**Testing, performance, agents, CI.** [Playwright snapshots](https://playwright.dev/docs/test-snapshots);
[Playwright clock](https://playwright.dev/docs/clock); [Playwright release notes](https://playwright.dev/docs/release-notes);
[Playwright browsers](https://playwright.dev/docs/browsers); [FLIP](https://github.com/NVlabs/flip);
[Argos pricing](https://argos-ci.com/pricing); [web.dev LCP](https://web.dev/articles/lcp);
[LoAF](https://developer.chrome.com/docs/web-platform/long-animation-frames);
[Chrome DevTools MCP tools](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md);
[Spector.js](https://github.com/BabylonJS/Spector.js); [BrowserStack pricing](https://www.browserstack.com/pricing);
[Playwright MCP](https://github.com/microsoft/playwright-mcp);
[Claude Code plugins](https://code.claude.com/docs/en/plugins-reference);
[plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces); [hooks](https://code.claude.com/docs/en/hooks);
[headless](https://code.claude.com/docs/en/headless); [GitHub Actions for Claude Code](https://code.claude.com/docs/en/github-actions);
[claude-plugins-official](https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json);
[Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions);
[Git LFS billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs);
[Chromium SwiftShader](https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/swiftshader.md).

**Quality practice.** [Game Developer: art bible](https://www.gamedeveloper.com/design/who-needs-an-art-bible-game-art-direction-from-indie-to-aaa);
[Lemon Sky pipeline](https://www.lemonskystudios.com/insights/game-art-outsourcing-pipeline);
[Whimsy Games](https://igaming.whimsygames.co/blog/game-art-outsourcing-for-igaming-2d-3d-and-animation-services/) (2026-06-23);
[Game-Ace](https://game-ace.com/slot-game-art/);
[PC Tech Magazine milestones](https://pctechmag.com/2026/06/unity-production-milestones-what-each-stage-should-deliver/);
[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (2024-12-19);
[Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) (2025-06-13);
[Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (2026-01-09);
[arXiv 2606.18451](https://arxiv.org/html/2606.18451) (2026-06-16);
[Production Alchemist review](https://www.productionalchemist.com/p/claude-code-game-studios-49-agents) (2026-05-19).
