# workflow: Claude Code skills, agents and a local agent hub for Stake Engine slot frontends

Know-how for building HTML5 slot games for Stake Engine (Engine / engine.io) that run as efficiently as possible, packaged for Claude Code. It comes from:
- the engine.io Discord, April 2025 to November 2026;
- official docs (PixiJS v8, Spine, Stake Engine);
- profiling work on our own games.

## What's here

| Folder | Contents |
|---|---|
| `skills/` | 15 Claude Code skills, each a `SKILL.md` (see the list below) |
| `agents/` | 7 specialist subagents that preload those skills and share the same safety rules |
| `agenthub/` | Local MCP task hub, so any number of Claude Code sessions can queue work for the agents |
| `research/` | The sourced research the skills are built from: the web report, Discord digests (summaries only, no raw message dumps), our own review rounds with numbers, the base / tools / pipeline study ([2d_base_tools_pipeline_2026-12-04.md](research/2d_base_tools_pipeline_2026-12-04.md)), and the Juice Dojo polish lessons: tossed-in entrances, bonus pacing, Blender liquid splashes, real sound, parallel sessions ([juice_dojo_polish_2026-12.md](research/juice_dojo_polish_2026-12.md)), the Slay Ride (now Holly Haze) rework ([slayride_rework_2026-12.md](research/slayride_rework_2026-12.md)) and Broadway on Nashville's two rounds: flat art made painted, overlaps, a living room, sound by measurement ([broadway_rework_2026-12.md](research/broadway_rework_2026-12.md)); the Coconuts rework: pixel art, sound, stuck symbols, a boost mode ([coconuts_rework_2026-12.md](research/coconuts_rework_2026-12.md)), and Mr. & Mrs. Claus: art that must not be touched, a couple of drawn characters, a figure seated in a painted room, every freeze named ([mrs_claus_rework_2026-12.md](research/mrs_claus_rework_2026-12.md)); the Juice Dojo rework: the player's own cut, skip, rolling paper, inked lettering, particle juice, a lens ([juice_dojo_rework_2026-12.md](research/juice_dojo_rework_2026-12.md)) |
| `tools/` | `qa_shots.py`: photograph an animation mid-flight in headless Chrome (the browser pane freezes them); `memprobe/`: measure a game the way an iPhone sees it (WebKit memory model, frame times, throttled cold loads, real-WebKit rounds); `frametrace/`: what stops the picture, by name: graphics programs built, what each thread did in a gap, CPU time, builds side by side over a slow line; `popout_probe.js`: Engine's window sizes (Popout S/L, desktop, phone) headless, with what is cut off; `money_check.py`: every amount on every frame against the book; `engine_upload/github_upload_tab.js`: upload a pushed commit from the logged-in dashboard tab; `engine_upload/bundle_sha.py`: is every file on Engine the commit's; `engine_upload/disk_pack.py` + `disk_upload_tab.js`: a whole build from a local commit when the repo is private; `stake_upload.py`: upload from disk; `art_guard.py`: was a drawing changed that should not be; `private_words.py`: does a push publish a private word, pictures' hidden notes included; `empty_glyphs.py`: which letters a font lists but does not draw. See [tools/README.md](tools/README.md) |

**Skills**
- `slot-frontend-performance`: Pixi v8 settings, batching, masks and filters, upload/GC hitches, DOM/CSS compositor traps, phone lag, a fast loading screen, first-use freezes by name, the measurement workflow
- `slot-ios-webkit-memory`: why a game reloads or crashes on iPhone (every iOS browser is WebKit), the light MOBILE tier that fixes it, the memory budget that passes on Engine's iPhone 12, phone-tier traps, measuring without an iPhone
- `slot-animation-pipeline`: Spine 4.2 (spine-pixi-v8), rigs, sprite sheets, GSAP, shader FX, budgets, the reviewer quality bar; pieces thrown onto the board on solved arcs, capping book speed ramps, liquid splashes and wet wall residue simulated in Blender, real cut faces on 3D fruit, non-synthetic sound; rigging painted art in Blender with Rigify / Jiggle Physics / bone heat, blending a character into a layered scene, procedural smoke and flame, beards and hair as layers of their own, two characters that answer each other, looking at animation mid-flight; a swipe or click that never changes the result, skipping one wave at a time, paper that rolls, live glints, motion blur and glow
- `slot-frontend-stack`: TS + PixiJS v8 + Vite, web-sdk vs custom, the asset pipeline (AssetPack, KTX2/WebP, Howler, fonts), CDN/CSP constraints
- `slot-generated-art`: generated art that ships unstretched (OpenRouter / Gemini 3 Pro Image sizes and costs, keying magenta, lengthening a banner or plate by its own middle, swapping a sky without breaking cut layers, a handwriting font from a generated sheet, owners' style calls) and what to do when the owner forbids changing the art
- `slot-painted-detail`: art that "lacks detail", looks pixelated or script made, objects that overlap: find the cause, go back to the masters, painters without bought pictures, a town modelled and inked, symbols lit in the rig, layering rules with numbers
- `slot-sound`: a slot's sound by measurement: one list of names, silent and late moments, landings by weight and material, effects by physical modelling, a bed that never loops, levels, ducking, music that comes back, recording the running game, phone speakers, decoded memory
- `slot-pixel-art`: a pixel-art slot with one pixel size on every window, scenery and characters made with code and Blender (no art credit), one model lit three ways, soft light and motion blur over hard pixels, one-byte palette sprites, new faces and acts on an existing rig, own typefaces
- `slot-tools-and-resources`: catalogue of official and community repos and tools, with links
- `stake-rgs-integration`: wire format, bets, exact amounts on every frame, default bet on refresh, resume, the Bet Replay window, social mode (the full restricted-phrase table), newer gotchas
- `stake-math-workflow`: math-sdk, optimisers, publish format, compliance (RTP 96.00-96.70%, buy caps, ETL), adding a boost mode without touching finished modes
- `stake-approval-checklist`: pre-submission QA plus a "don't ship this" list of real reported bugs
- `slot-rework-takes`: rework a sloppy or "AI made" front end with a team of agents, several scored takes per element, the list of tells, prompts, how to split the work
- `stake-engine-publish`: upload, verify and publish on studio.engine.io from the logged-in dashboard tab (public repo, private repo, big books), delete stale files, files Engine clears by age, check the launcher serves it, point the review to the new versions and resubmit, answer a reviewer's issues, lobby tile and cover art
- `agenthub`: how to hand tasks to the hub

**Agents**
- `slot-frontend-perf`
- `slot-animator`
- `slot-asset-optimizer`
- `stake-rgs-engineer`
- `stake-math-engineer`
- `stake-approval-reviewer` (read-only)
- `slot-frontend-researcher` (read-only)

## Pipeline every game follows
**Base (decided 2026-12-05):** every new game is built on one versioned studio kit: TypeScript + PixiJS 8.23 + Vite, Spine 4.2 through `spine-pixi-v8` 4.2.120, GSAP, Howler and AssetPack, with a plain shared HUD and bet bar.

Brainstorm -> Research -> Outline -> Rough Draft -> Basic Shapes -> Design -> Format, each stage ending in a gate with pass/fail criteria. Which agent owns each stage, the files it hands on, the folder layout, and which tools to adopt now, trial or skip are all in [research/2d_base_tools_pipeline_2026-12-04.md](research/2d_base_tools_pipeline_2026-12-04.md). It also compares the bases to build on: PixiJS v8 studio kit, web-sdk, Phaser 4, Godot, Defold, Cocos, Construct, Unity.

## Install
```
install.cmd
```
This copies `skills/*` to `%USERPROFILE%\.claude\skills\` and `agents/*.md` to `%USERPROFILE%\.claude\agents\`. On macOS or Linux, copy the same folders into `~/.claude/`.

## Agent hub (optional)
```
agenthub\start_hub.cmd
claude mcp add --transport http --scope user agenthub http://127.0.0.1:8799/mcp
claude auth login        # once, so headless workers have a login of their own
```
Full details are in [agenthub/README.md](agenthub/README.md).

Summary of how it works and why it's safe:
- Python standard library only.
- Listens on 127.0.0.1 only, with Host/Origin checks against DNS rebinding.
- Makes no network calls of its own.
- Never stores keys, and strips secret-looking environment variables from workers.
- Runs tasks one at a time per agent, in submit order (FIFO), with optional `after` dependencies.
- Each task runs through `claude -p --agent <name>` in Claude Code's `auto` permission mode.

## Freshness
The rules change often. The RTP band, star thresholds and bet limits shown were correct on 2026-11-08; the social-mode table and replay-window requirements on 2026-11-16; the Blender add-on notes (4.2.3, Jiggle Physics 4.5.3) on 2026-11-23; the loading-screen, Popout S and Route C publishing notes on 2026-12-03; the iPhone 12 memory budget and phone-tier traps on 2026-12-01; the base/tool comparison, tool versions and prices, and Engine's CDN security policy (read from a live game's headers) on 2026-12-04; the Slay Ride rework notes (hands, scenes, takes, first-use freezes, image service errors) on 2026-12-22; the Broadway on Nashville notes (painted detail, layering, sound, living room, rehearsal race, WIN in a bonus) on 2026-12-24; the Mr. & Mrs. Claus notes (graphics programs, Route D uploads tested against a pretend Engine only in their cleaned-up form, art rules) on 2026-12-24. The money, unique-name and send-back notes (Holly Haze) and the Coconuts notes (pixel art, sound, stuck symbols, boost mode, resubmitting) are from 2026-12-24, and so are the Juice Dojo rework notes (Engine clearing old draft files, player's cut, skip, paper, inked letters, lens). Re-check https://studio.engine.io/docs and the approval guidelines before relying on them.
