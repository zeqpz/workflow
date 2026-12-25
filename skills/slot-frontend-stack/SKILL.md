---
name: slot-frontend-stack
description: Pick and set up the language, framework, build and asset pipeline for a Stake Engine slot frontend (TypeScript + PixiJS v8 + Vite, web-sdk/Svelte vs custom, ts-client, AssetPack, KTX2/WebP, Howler, fonts), with the iframe/CDN constraints that break builds. Use when starting a new game frontend, choosing tech, setting up the build, or deciding whether WASM/WebGPU/Phaser/Unity is worth it.
---

# Slot frontend stack

Sources: engine.io Discord 2025-2026, Pixi v8 docs, research in `Documents\fallslotsga\research\`.

## Recommendation
- **Studio decision (2026-12-05): every new game builds on the studio kit.** TypeScript + PixiJS v8 (WebGL renderer) + Vite, pinned: `pixi.js` 8.23.0, `@esotericsoftware/spine-pixi-v8` 4.2.120 (Spine 4.2 editor; needs Pixi >= 8.16), GSAP 3.15.1, Howler 2.2.4, `@assetpack/core` 1.7.0. Kit packages: `core`, `ui-kit`, `fx`, `audio`, `qa` (+ `art-tools`, `templates/game`). Until the kit repo exists, start from the newest split-file game with the same pins. Plan, gates and folder layout: `research/2d_base_tools_pipeline_2026-12-04.md` in the workflow repo.
- Wire calls: the official **ts-client** (npm `stake-engine`) or a mirror of it.
- The official **web-sdk** (Svelte 5/SvelteKit, pixi-svelte, XState, Storybook, Howler) is a reference, not a library: teams fork it and live in it. Borrow its patterns (book event `sequence()` playback, Authenticate.svelte for auth/replay/resume). Storybook on native Windows is painfully slow - use WSL.
- Any static `index.html` bundle is allowed (Vue/React/Phaser/plain DOM all shipped). Unity/Godot/Defold web: out, but NOT because of CSP (it allows WASM). Unity: licence for gambling-related projects only via Unity Sales (BiRP build 3.3-3.8 MB). Godot: ~6.3 MB, Spine on web needs custom engine templates, Safari WebGL2 issues. Defold: Spine 4.2 only, 256 MB default WASM heap against a ~300 MB iPhone budget.
- **WASM**: not for the client game logic (the RGS returns precomputed books). Only for offline math and the KTX2/Basis transcoder, which must be bundled (below). **WebGPU**: not yet (iOS flicker, Safari 26 bugs). **Phaser 4**: fine but no reason to migrate.
- Plain DOM/CSS + canvas hybrids work (our fallslotsga/slotsgame) but watch compositor costs (see slot-frontend-performance).

## Build constraints (break on the CDN otherwise)
- Served at `<cdn>/<gameUUID>/<version>/index.html`: Vite `base: './'`, relative paths everywhere (incl. rules/paytable `<img>`). Prefer Vite+Svelte over SvelteKit (base-path pain).
- CSP (live header of our own published game, measured 2026-12-04; it cannot be extended):
  - Reachable: the game folder, `data:` and Engine's RGS hosts (`connect-src`). Google Fonts pass `style-src`/`font-src`, but bundle fonts anyway (reviewers flag external requests and "standard fonts"). No CDNs, no analytics.
  - Allowed: inline scripts, `eval`/`new Function`, `blob:` scripts and workers, WebAssembly (`script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:`). Still `import 'pixi.js/unsafe-eval'` as insurance against a tighter CSP.
  - Blocked: `blob:` and `data:` URLs in `<audio>`/`<video>` (`media-src` falls back to `'self'`); SharedArrayBuffer and WASM threads (no COEP).
  - Pixi fetches its KTX2/Basis transcoders from jsDelivr by default, which CSP refuses: bundle the transcoder JS + WASM in the game folder and point `setKTXTranscoderPath` / `setBasisTranscoderPath` at it; probe `WebAssembly.instantiate` at boot and fall back to WebP.
- Read params from the query string (`sessionID`, `rgs_url`, `lang`, `currency`, `device`, `social`, `replay`...).
- Fill 100% of the iframe; CSS breakpoints over the `device` param; safe areas.

## Asset pipeline
- **AssetPack** (`@assetpack/core`, Node >= 20): atlases, @0.5x/1x resolutions, WebP/AVIF/KTX2, mipmaps, ffmpeg audio, Spine, webfonts/MSDF, Pixi manifest. Or TexturePacker (paid) / free-tex-packer.
- Images: WebP default (never ship PNG+WebP duplicates); KTX2/Basis (`import 'pixi.js/ktx2'`, sources ordered ktx2, basis, png) for large art to cut VRAM ~4x - test old iPhones.
- Audio: SFX as one Howler sprite; 96-128 kbps; formats `['webm','m4a']` or m4a+mp3 (Opus on iOS inconsistent); no `blob:`/`data:` URLs for `<audio>` (Engine's CSP blocks them on every device); music `html5:true`. Audio is usually the biggest chunk.
- Fonts: WOFF2 subset, preload, await `document.fonts` before laying out text; BitmapFont for numbers (BMFont / SnowB / AssetPack MSDF). Check a display font for empty letters (`tools/empty_glyphs.py`) and give its `@font-face` a `unicode-range`. Custom fonts avoid the "generic AI" flag.
- Bundles: `load` (tiny loader) -> `base` -> background `bonus`; prepare-upload before each scene.

## Local dev
- Mock RGS serving books locally (our `frontend/mock_rgs.py`) or Stake Dev Tool (Rust local RGS, multi-resolution QA view, forced events) https://github.com/Stake-Dev-Tool/stake-dev-tool, or mnemoo tools local server https://github.com/mnemoo/tools.
- Delta-time everything; cap the ticker (high-refresh screens).
- Agent help: the official `pixijs` skill (merged into one skill in Pixi 8.23.0) ships in the npm package and as the `pixijs/pixijs-skills` Claude Code plugin; it keeps v8 API usage correct.
