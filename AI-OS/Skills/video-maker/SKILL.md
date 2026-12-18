---
name: "video-maker"
description: "Use when creating, storyboarding, generating, fixing continuity in, or assembling story-driven AI animated videos, short films, or programmatic motion-graphics videos (Google Flow / Omni 1.2 Flash / Veo, Nano Banana keyframes, FFmpeg assembly, RTL subtitles). Do NOT use when creating interactive HTML/SVG slide decks (use slide-deck), visualizing code/diffs/plans in chat or implementation_plan.md (use show-me), or authoring standard Obsidian notes, memories, or skills (use note-architect)."
aliases:
  - "video-maker"
up: "[[AI-OS/Maps/skill-map.md|skill-map]]"
related:
  - "[[AI-OS/Skills/note-architect/SKILL.md|note-architect]]"
  - "[[AI-OS/Skills/show-me/SKILL.md|show-me]]"
  - "[[AI-OS/Skills/slide-deck/SKILL.md|slide-deck]]"
created: 2026-12-17
collections:
  - ai-os
  - skills
tags:
  - read-only
  - skill
---
# 🤖 Skill: End-to-End AI Video & Animation Producer (`video-maker`)

## Objective & Trigger Boundaries
Design, storyboard, generate, audit, and assemble cohesive, continuity-locked animated videos or motion-graphics shorts end-to-end with minimal context bloat, zero wasted generation credits, and deterministic FFmpeg post-production.
- **Use when:** Creating or fixing a story-driven AI animated short (Google Flow `Omni 1.2 Flash` / `Veo`, `image-generator` / Nano Banana keyframes & Ingredients, FFmpeg assembly, burned-in RTL/LTR subtitles) or a programmatic motion-graphics explainer (Motion Canvas, Manim, or Remotion).
- **Do NOT use when:** Building interactive HTML/SVG slide decks (use [[AI-OS/Skills/slide-deck/SKILL.md|slide-deck]]), visualizing code changes/diffs in chat or `implementation_plan.md` (use [[AI-OS/Skills/show-me/SKILL.md|show-me]]), or authoring standard Second Brain notes, memories, or skills (use [[AI-OS/Skills/note-architect/SKILL.md|note-architect]]).

## Execution Protocol

### Phase 0 · Modality & Engine Router (Never Force the Wrong Tool)
Select the production engine before generating any assets:
1. **Story-Driven / Character / Cinematic Video:** Use the **Generative Video Pipeline** (`image-generator` reference sheet & keyframes $\rightarrow$ Google Flow `Omni 1.2 Flash` on consumer Pro plans, or Vertex AI / Gemini API `Veo` for programmatic billing $\rightarrow$ local FFmpeg assembly).
2. **Motion Graphics / UI Explainers / Diagrams / Kinetic Typography:** Use a **Programmatic Code Engine**:
   - **Motion Canvas** (MIT-licensed — safe for org/work use, clean timeline coroutines) or **Manim** (MIT-licensed — best for math/vector architecture diagrams).
   - **Remotion** (React/TS) only for personal projects or teams of $\le 3$ people; always flag Remotion's paid Company License for larger organizations.
3. **Zero-Credit / Offline Fallback:** **2.5D Animated Storybook** (`image-generator` illustrations + FFmpeg/Motion Canvas camera pans, parallax, audio, and captions).

### Phase 1 · Brief, Spatial Geography, Manifest & Tooling Pre-Flight
1. **Lock Creative & Technical Spec:** Clarify story/beats, aspect ratio (`9:16` vertical vs `16:9` widescreen), target duration, visual style, language/RTL needs, phonetic pronunciation of acronyms/slang (for TTS fallback), and **spatial geography / 180-degree eye-line map** (lock which side exits, counters, and characters occupy across every shot).
2. **Create `production_manifest.md` (Context-Lean Anchor):** Write a single workspace manifest containing verbatim **Character Identity Blocks** (`[Name, Age/Build, Hair, Wardrobe/Patch, Key Prop]`), the spatial map, shot table, Flow project URL, and verified speech timestamps. Update and slice-read this manifest instead of repeating long prompts in chat.
3. **Verify Local Assembly Tooling:** Confirm `ffmpeg` and `ffprobe` exist with `libass` (`ass`/`subtitles`), `libfribidi`, `libharfbuzz`, and `libx264` support (`ffmpeg -hide_banner -filters | Select-String "ass|subtitles"`). On Windows, use the full `Gyan.FFmpeg` build (e.g., `winget install Gyan.FFmpeg`).

### Phase 2 · Reference-First Anchor Assets & Storyboard Approval Gate (0 Video Credits)
1. **Master Character & Environment Reference Sheet:** Generate one wide landscape reference sheet first (cleanly separated standing three-quarter character designs on neutral parchment + bottom setting/palette strip) and verify every defining detail via `read_file`.
2. **Crop Pixel-Exact Flow Ingredients:** Use FFmpeg `crop=...` on the verified master sheet to slice individual `ing_<character>.jpg` and `ing_<location>.jpg` files with zero AI regeneration drift.
3. **Generate Conditioned Keyframes With Continuity Rules:** Generate target-aspect (`9:16` or `16:9`) keyframes conditioned on the master sheet, enforcing:
   - **Prop-State Frame-0 Hygiene:** Never draw a character already wearing or holding a prop that is handed to them during the shot (prevents double-vest / duplicate-prop merges).
   - **Subtitle Safe Zones:** Leave the bottom ~15% uncluttered on dialogue shots so burned-in captions never cover faces or hands.
   - **Directional Continuity:** Characters face their actual movement/exit direction matching the Phase 1 spatial map.
   - **In-Scene Text QA:** Inspect every non-English/Hebrew sign letter-for-letter via `read_file`; composite clean stenciled text with Python/Pillow if image generation distorts any character.
4. **Hard Gate 1 (Storyboard Carousel Approval):** Copy verified assets into the conversation artifact directory and present an interactive ` ````carousel ` `storyboard.md` artifact for explicit user approval **before** spending any video credits. Flush verified asset paths to `production_manifest.md` and recommend `/compact` before Phase 3 on multi-shot projects.

### Phase 3 · Continuity-First Clip Generation (Google Flow / API)
1. **Single Batch Upload:** Because browser sandboxes block automated `setInputFiles` on protected Google Flow hosts, stage all Ingredients and keyframes in one clean folder (`assets/flow_upload/`) so the user performs a single drag-and-drop into the Flow project URL.
2. **Verbatim Identity Blocks:** Reuse identical word-for-word character descriptions in every prompt.
3. **Multi-Beat Continuity:** Combine shared-space dialogue shots into **one continuous up-to-15s `Omni 1.2 Flash` take** (or Flow `Extend` / Scene Builder) so voice timbre, lighting, and counter layout stay unbroken across beats.
4. **One Action Per Beat:** Limit each 4–6s segment to one dominant camera move and one clear physical prop action.
5. **Scale-Lock / Anti-Morph Rule:** NEVER use Start + End frame interpolation across mismatched camera scales (e.g., hand close-up $\rightarrow$ full body)—it forces double-exposure ghost dissolves. Use **Start-frame-only** clean cinematic cuts instead.
6. **Conversational Editing First:** When a generated clip works except for one localized flaw (e.g., an extra hat/accessory), patch it using Flow's conversational video edit before burning credits on a blind re-roll.
7. **Live Text Inserts:** Animate sign/map inserts gently (`4s` drifting dust motes + subtle light shimmer, `"keep every letter razor-sharp and unaltered"`) instead of flat frozen stills; fall back to supersampled FFmpeg push-in + subtle grain only if any letter warps.
8. **Positive Diegetic Audio Only:** Never write `"no music"` (negative prompts leak). Prompt dry diegetic room/environment SFX and spoken dialogue only (with phonetic cues/niqqud for tricky Hebrew/non-English words) so clips do not generate clashing songs.

### Phase 4 · Isolated Raw Clip QA & Speech/TTS Gate
1. **Disposable Critic Review:** Run raw clip QA through a `video-qa-critic` subagent using `1fps` downscaled contact sheets (`360px` wide `tile` grid) plus raw `.mp4`/`.mp3` inspection against `production_manifest.md`.
2. **Distill Once, Never Re-Read:** Log pass/fail verdicts, defect timestamps, and exact speech onset/offset seconds into `production_manifest.md`; never reload already-verified raw media in the main thread.
3. **Selective Retakes & TTS Fallback:** Retake only failing clips (max 1–2 retakes per shot). If native spoken dialogue mispronounces a line, synthesize Neural TTS (e.g., `edge-tts` `he-IL-AvriNeural` with explicit niqqud), verify by listening, and duck diegetic room tone underneath.
4. **Checkpoint:** Recommend `/compact` before Phase 5 on >60s or heavy-retake projects.

### Phase 5 · Unified Soundtrack, J/L-Cut Assembly & Burned-In Subtitles (FFmpeg)
1. **One Continuous Score:** Mix ONE unbroken orchestral/ambient score bed across the full timeline (`acrossfade` stems, low-passed ~`3.2 kHz`, dynamically ducked during dialogue via `volume='if(between(t,...),0.22,0.52)':eval=frame`) so music never resets at cuts.
2. **J/L-Cut Ambient Overlaps:** Overlap diegetic clip audio `0.20–0.30s` across visual cuts (`adelay` + `amix` + micro `afade`), normalize with `loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000`, and end on a clean hard cut to black + silence.
3. **RTL Subtitles & Windows Non-ASCII Path Guardrail:** Author `.ass` subtitles in UTF-8 with real Unicode `U+202B` (RLE) / `U+202C` (PDF) bytes (never literal `\u202B` text), `Arial Bold`, dark ink outline, and bottom safe margin (`MarginV ≈ 11%` of height). Always execute FFmpeg from the workspace root using **relative ASCII paths** (`ass=subtitles/captions_he.ass`) so Windows `libass` never fails on Hebrew/non-ASCII directory names.

### Phase 6 · End-to-End Watch-Through & Deliverable Handoff
Confirm `ffprobe` specs, have `video-qa-critic` watch the complete final `.mp4`, inspect full-res extracted PNGs for every in-scene text sign, every subtitle cue, and the black end frame, and deliver clickable `file://` links.

## Subagent & Parallel Delegation Guidance
Apply a **Thin Orchestrator + Disposable Subagents** pattern so multimodal payloads never bloat the main conversation:
- **`image-generator` (Parallel, 1 per asset):** Runs internal self-critique retries in isolation and returns only winning paths.
- **`browser` (`Model: "flash"`, 1 persistent tab per Flow project):** Isolates Flow DOM/UI churn. NEVER spawn a new `browser` subagent per clip (loses auth session)—reuse the idle subagent via `send_message`.
- **`video-qa-critic` (Disposable read-only `define_subagent`, `Model: "inherit"`):** Inspects raw/final `.mp4`s, contact sheets, and `.mp3` audio against `production_manifest.md`, returning a ~10-line verdict (`PASS/FAIL`, defect timestamps, exact speech onset/offset seconds, localized retake prompt). Never downgrade to `flash_lite` (misses subtle prop/speech defects).
- **`ffmpeg-assembler` (Optional disposable write subagent for >60s or complex TTS/audio builds):** Isolates FFmpeg stderr logs and loudness tuning.
- **Keep in Main Thread:** Brief alignment, `production_manifest.md` ownership, user gates, and straightforward single-command FFmpeg runs.

## Failure Recovery & Fallback Protocol
- **Flow `setInputFiles` Blocked:** Never attempt to bypass; give the user the exact Flow project URL + single `assets/flow_upload/` folder link for 1-step drag-and-drop.
- **Safety-Filter Rejection:** Soften military/action wording to non-violent graphic-novel framing (`"tactical field gear"`, `"distant muffled rumble"`) and retry once.
- **Start$\rightarrow$End Morphing:** Immediately abandon Start+End interpolation across mismatched scales; switch to Start-only cuts.
- **In-Scene Text Distortion:** If live animation warps a letter, fall back to FFmpeg supersampled `zoompan` + subtle grain on the verified keyframe (or Pillow text compositing if keyframe text distorted).
- **Hebrew / Non-English Speech Drift:** Synthesize `edge-tts` Neural voice with explicit niqqud/phonetics, verify by listening, and duck ambient audio underneath.
- **Windows Tooling Traps:** Retry `winget install Gyan.FFmpeg` outside sandbox if network-blocked; run FFmpeg from workspace root with relative ASCII paths for `ass=`/`subtitles=`.
- **Credit Guardrail:** Cap automated retakes at 1–2 per clip; escalate to the user before spending additional credits.

## Verification & Self-Check Gate
Before delivering the final video, verify:
1. `ffprobe` confirms target resolution, `24fps` (or target fps), exact duration, `h264` (`yuv420p`) video, and `aac` (`48000 Hz` stereo) audio.
2. `video-qa-critic` confirms full-video continuity (zero duplicate props/accessories, zero ghost morphs, consistent eye-line/exit direction, single continuous score without cut resets).
3. Full-res extracted PNG stills confirm every in-scene sign, every burned-in subtitle cue (exact RTL punctuation, safe bottom margin, zero face overlap), and the solid black end frame.
4. Mixed audio check confirms crisp, intelligible dialogue and accurate pronunciation of tricky terms.

## Second Brain Continuity & Dependency Handoff
- Creative media folders without `.git` are not code repositories and do not require `.brain/` bootstrapping.
- Keep single-project scripts, keyframes, and clips out of `Memories/`. Only record cross-project workstation tooling changes (e.g., local FFmpeg installs) in `Memories/` via [[AI-OS/Skills/note-architect/SKILL.md|note-architect]].
