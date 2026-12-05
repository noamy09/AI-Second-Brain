---
name: "slide-deck"
description: "Use when creating, redesigning, distilling, copy-trimming, or fixing an interactive HTML presentation or workshop slide deck with spatial SVG visuals, a guiding narrative spine, and a pre-build visual style approval gate. Do NOT use when explaining code, diffs, or implementation plans visually inside chat or implementation_plan.md (use show-me), or when authoring standard Obsidian notes, memories, or skills (use note-architect)."
aliases:
  - "slide-deck"
up: "[[AI-OS/Maps/skill-map.md|skill-map]]"
related:
  - "[[AI-OS/Skills/note-architect/SKILL.md|note-architect]]"
  - "[[AI-OS/Skills/show-me/SKILL.md|show-me]]"
  - "[[AI-OS/Skills/project-bootstrap/SKILL.md|project-bootstrap]]"
created: 2026-11-21
collections:
  - ai-os
  - skills
tags:
  - read-only
  - skill
---
# 🤖 Skill: Interactive Visual Slide Deck Architect (`slide-deck`)

## Objective & Trigger Boundaries
Design, build, distill, and verify self-contained interactive HTML slide decks driven by a clear logical spine, user-approved visual styling, dynamic spatial SVG diagrams, and minimal on-slide copy.
- **Use when:** Creating a new interactive HTML/SVG slide deck, distilling or restructuring a bloated deck, trimming noisy slide copy, repairing broken controls/modals, or aligning a deck's progression around a team or architectural narrative.
- **Do NOT use when:** Visualizing code changes, diffs, or file trees inside chat or `implementation_plan.md` (use [[AI-OS/Skills/show-me/SKILL.md|show-me]]), authoring standard Second Brain notes/memories/skills (use [[AI-OS/Skills/note-architect/SKILL.md|note-architect]]), or building pure data dashboards/apps pulling live GCP telemetry without slide-deck storytelling.

## Execution Protocol

### Phase 1 · Audience, Guiding Spine & Narrative Budget (Before Design)
1. **Clarify Audience & Action Horizon:** Establish who is in the room, their baseline familiarity with the subject, and the real call-to-action horizon (e.g., personal → team → institutionalized adoption over weeks rather than defaulting to executive multi-quarter rollouts).
2. **Define the Guiding Spine:** Organize the presentation around an explicit **4–5 stage logical backbone** (for example, Inside → Out dependency order or Problem → Mechanism → Control → Scale → Safety) so every listener understands *why* each slide follows the previous one.
3. **Enforce Zero Repetition:** Never reteach the same concept across multiple slides in slightly different styles. Keep topic weight proportional—give supporting sub-topics one crisp, high-signal slide instead of letting a single sub-concept dominate the deck.

### Phase 2 · Content-Suited Style Discovery & Visual Proof Gate (Before Coding Slides)
Never assume a fixed visual aesthetic, color palette, or surface texture across decks. Always run this discovery and approval loop before writing slide markup:
1. **Offer 3–4 Content-Suited Style Directions:** Based on the deck's topic, tone, and audience, ask the user (via `ask_question` or structured options) to choose a style—or request a custom mix—using the explicit `(Motifs, Color Palette, Typography & Surface Feel)` format:
   - *Style Option A — (Motifs: ..., Color Palette: ..., Typography & Surface Feel: ...)*
   - *Style Option B — (Motifs: ..., Color Palette: ..., Typography & Surface Feel: ...)*
   - *Style Option C — (Motifs: ..., Color Palette: ..., Typography & Surface Feel: ...)*
   - *Style Option D (optional) — (Motifs: ..., Color Palette: ..., Typography & Surface Feel: ...)*
2. **Generate a Visual Style Proof First:** Once the user picks a direction, create a concrete visual preview **before implementing the deck**:
   - Either render a sample slide/style board via `image-generator`, **OR**
   - Generate a standalone SVG/HTML style tile displaying the canvas background, color palette swatches, heading/monospace typography hierarchy, a representative diagram node, and the spine motif rendered in the chosen style.
3. **Obtain Explicit Style Approval:** Show the visual proof to the user and pause for approval (refining motifs, palette contrast, typography, or surfaces if requested) before generating the full presentation.

### Phase 3 · Persistent Spine Motif & Spatial SVG Design Grammar
1. **Spine Blueprint Slide:** Immediately after the Cover (and optional opening story/hook), include a dedicated **Blueprint slide** showing the simplified 4–5 stage flow as clickable diagram cards with optional adoption/altitude brackets underneath.
2. **Persistent Advancing HUD Spine (`#deck-spine`):** Place a compact, clickable stage tracker in the top HUD synchronized via per-slide `data-spine` attributes:
   - `hidden` on Cover / opening hook
   - `0` overview highlight on Blueprint
   - `N` or `N.S` active glow + connector progress + sub-pips on content slides
   - `complete` all-stages-lit on the closing CTA slide
   Keep it horizontally centered with clear spacing from side HUD controls so it adds zero vertical height to slide canvases.
3. **Spatial Diagram Variety Over Button/Card Grids:** Replace repetitive rows of horizontal feature cards or bulleted lists with varied, interactive SVG spatial metaphors matched to each concept:
   - Orbital constellation (overview/cover)
   - Animated chapter storybook + bottom punchline ribbon (opening analogy)
   - Proportional layered iceberg / stacked strata + circular feedback loop with animated trace (hidden overhead & cyclic runtime)
   - Live segmented capacity meter bidirectionally coupled to a dynamically warping curve + slider (budget vs. decay)
   - Precedence cascade diagram synced to a unified diff / clean-target toggle (scoped rules)
   - Clickable multi-tier funnel / progressive filter synced to an inspector viewport (lazy loading)
   - Inline color-annotated before/after comparison + radial arc gauge + scatter visual (input craft impact)
   - Full-canvas cloud/system topology diagram inside a boundary perimeter + compact live inspector bar (architecture)
   - Multi-step animated flow / kill-chain with dynamic sliding breaker marker (risk & mitigation)
   - Concentric containment rings rendered outer-to-inner for clean hit-testing + policy snippet viewer (defense in depth)
   - Rising trajectory curve with clickable milestone deliverables matching the target timeline (closing CTA)

### Phase 4 · Ruthless Copy Minimalism
1. **Zero Micro-Chatter:** Omit per-slide module eyebrows (the persistent top HUD pill already displays the module), omit corner click instructions (`"Click any node"`), and remove redundant tag pills or takeaway banners that duplicate text right beside them.
2. **Tight Node & Switch Budgets:** Keep SVG diagram nodes to **1–2 crisp lines** (`Title` + short descriptor) and interactive toggles to single clean rows (`Title` + numeric delta).
3. **Opt-In Depth (`#example-modal` & `#notes-drawer`):** Keep slide canvases visual and airy. Offload full JSON/config examples, step-by-step rationales, and presenter narratives into `#example-modal` triggers and `data-notes` speaker cues.

### Phase 5 · Single-File Engineering & Interactive Guardrails
1. **Portable Packaging & Backups:** Build as a single self-contained HTML file (HTML5 + utility CSS CDN + Fonts + Vanilla JS + inline SVGs). Before major rewrites or structural distilling of an existing deck, preserve a versioned backup (`*_v<N>_*_backup.html`).
2. **Complete Keyboard & Accessibility Parity:** Bind `ArrowLeft`/`ArrowRight`, `PageUp`/`PageDown`, `Home`/`End`, `G` (overview grid), `N` (speaker cues), `F` (fullscreen / focus-mode), and `Escape` (layered dismiss), guarding `input[type="range"]`, editable fields, and `Space` on focused controls. Attach `Enter`/`Space` handlers to every `.svg-interactive[role="button"]` node.
3. **Clean State Hygiene:** Reset active intervals/timers and close `#example-modal` and `#overview-modal` inside `goToSlide()`. In `toggleFullscreen()`, verify `document.fullscreenElement` after `await requestFullscreen()` before returning so restricted iframes/webviews fall through cleanly to `body.focus-mode` + toast.
4. **Sequential Edits on Large HTML Files:** When modifying a large single-file HTML deck, issue `edit_file` calls **sequentially** (never concurrent parallel edits against the same file) to avoid read-modify-write race truncation.

## Subagent & Parallel Delegation Guidance
- **Main Thread:** Execute audience/spine planning, Phase 2 style proposals, sequential HTML/SVG/JS edits, static validation scripts, and `.brain/` continuity updates directly.
- **`image-generator` Subagent (Phase 2 Option):** Invoke when rendering a raster concept slide/style board as the pre-build visual style proof.
- **`browser` Subagent (`Model: "flash"`):** Delegate live `1280×800` verification across all slides, `#deck-spine` progression/clearance, modals, interactive SVG nodes, and visual screenshot inspection.

## Failure Recovery & Fallback Protocol
- **Truncated `<script>` or Concurrent Edit Loss:** Never trust manual edits on multi-thousand-line single-file decks without running the static Node syntax/closing-tag script immediately afterward.
- **SVG Text Overflow & Ring Hit-Testing:** Check container containment programmatically (`textRect` inside parent `<rect>`/`<polygon>`); for concentric circles, compute horizontal chord width (`2 * sqrt(r² - dy²)`) before choosing `y` and `font-size`, and render outer rings before inner rings so overlapping center elements do not shadow exposed ring hit targets.
- **Windows Sandbox Local Verification Server:** On Windows, launch any temporary local HTTP server (`127.0.0.1`) with `BypassSandbox: true` and `IsDaemon: true` so the `browser` subagent can reach it, inspect screenshots directly via `read_file`, and kill the daemon cleanly via `manage_task` before concluding.
- **`image-generator` Unavailable:** Fall back seamlessly to rendering a standalone interactive SVG/HTML style tile as the Phase 2 visual proof.

## Verification & Self-Check Gate
Never mark a deck task complete until both verification gates pass after the **final** edit:
1. **Static Node Validation:** Verify closing `</script></body></html>`, exact expected slide count, `#deck-spine` + valid per-slide `data-spine` attributes, JS syntax via `new Function()`, declaration of 100% of inline `on*` handlers, and complete `slideBlockExamples` modal coverage across all triggers.
2. **Live `1280×800` Browser & Screenshot Check:** Confirm `0` console errors and `0` uncaught `pageerror`s, desktop `1280×800` viewport fit, zero horizontal overlap around `#deck-spine` in `#deck-header`, `0` pairwise SVG `<text>` overlaps or shape overflows, working simulators/modals/keyboard jumps, and direct visual inspection of key screenshots via `read_file`.

## Second Brain Continuity & Dependency Handoff
- **Project Memory:** Bootstrap and maintain `.brain/context.md`, `.brain/decisions.md`, and `.brain/changelog.md` via [[AI-OS/Skills/project-bootstrap/SKILL.md|project-bootstrap]] whenever working on a slide-deck repository.
- **Skill Registry:** Registered in [[AI-OS/Maps/skill-map.md|skill-map]].
