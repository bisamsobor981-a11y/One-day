---
name: video-editing-mastery
description: >-
  Comprehensive professional video editing mastery skill covering Documentary
  (all topics), News-Channel Style Documentary/Explainer, and Motivational video
  editing, plus audio mixing/LUFS standards, color grading scopes, motion
  graphics rules, and technical QC. Use when planning, structuring, assembling,
  grading, mixing, or quality-checking any video edit in those genres—and never
  begin an actual edit until the user explicitly instructs to execute.
---

# Video Editing Mastery

Professional, broadcast- and cinema-grade video editing playbook distilled from classic film editing literature, documentary practice, broadcast graphics standards, retention science, and technical QC specifications.

> **Strict Execution Gate:** Never start cutting, rendering, or generating a video automatically. Only prepare, store, or refine skills until the user explicitly requests a specific edit, and then edit one video at a time according to their instructions.

## Foundational Priorities (Every Edit, Every Genre)

Evaluate every cut using **Walter Murch's Rule of Six** in strict priority order—never sacrifice a higher priority for a lower one:
1. **Emotion (51%)** — Does the cut preserve or elevate how the viewer should feel?
2. **Story (23%)** — Does the cut advance the narrative or argument?
3. **Rhythm (10%)** — Does the cut land on an organic beat of speech, motion, or music?
4. **Eye Trace (7%)** — Does the viewer's focal point flow smoothly from Shot A to Shot B?
5. **2D Screen Plane (5%)** — Do composition and screen direction remain coherent?
6. **3D Space (4%)** — Is spatial continuity preserved (sacrifice last if emotion/story demand it)?

Pair this with **Edward Dmytryk's Core Mandate**: *Never make a cut without a positive reason.* Cut on action whenever possible, keep substance ahead of flashy effects, and cut ruthlessly ("kill your darlings").

## Pre-Edit Intake Checklist (Confirm Before Cutting)

Before touching a timeline or FFmpeg pipeline, lock down these 6 parameters:
1. **Genre & Sub-style:** Documentary (which topic/tone?), News-Channel Documentary, or Motivational (short reel vs long-form)?
2. **Delivery Target & Aspect Ratio:** `16:9` (1920x1080 or 3840x2160), `9:16` Shorts/Reels (1080x1920), or broadcast spec?
3. **Frame Rate:** Lock timeline to `24 fps` (cinematic/doc), `25 fps` (PAL broadcast), `30/29.97 fps` (web/NTSC), or `60 fps`—never mix mismatched FPS without deliberate conforming.
4. **Loudness Target:** Web/YouTube (`-14 LUFS` / `-1.0 to -1.5 dBTP`), EBU R128 Broadcast (`-23.0 LUFS` / `-1.0 dBTP`), or US ATSC A/85 (`-24 LKFS` / `-2.0 dBTP`).
5. **Source Assets & Language:** Script/VO, A-roll interviews, B-roll, archival stills/documents, music stems, brand kit, and script font family (e.g., Noto Sans / Inter / Noto Sans Devanagari for Hindi).
6. **Accuracy & Legal Verification:** Verified names, titles, dates, numbers, map borders, and cleared stock/music rights.

## Genre Playbooks & Reference Manuals

Load the exact manual needed for the task (via `get_skill_resources` or reading `references/`):

- **Core Film & Retention Craft:** [01-editorial-books-craft.md](./references/01-editorial-books-craft.md)
  - Distilled rules from Murch, Dmytryk, Eisenstein, Bricca, Bernard, Billinge, Hollyn, Pearlman, Bartsch, and O'Steen; J/L-cuts, cutting patterns, hooks, and retention killers.
- **Documentary Editing (All Topics):** [02-documentary-mastery.md](./references/02-documentary-mastery.md)
  - Paper edits, radio cuts, evidentiary vs verité scenes, 3-act non-fiction structure, sub-genre signatures (History, Crime/Mystery, Science/Tech, Business, Biography), Ken Burns rules, and B-roll grammar.
- **News-Channel Documentary & Explainers:** [03-news-documentary-mastery.md](./references/03-news-documentary-mastery.md)
  - Journalistic framing, broadcast lower-thirds exact specs (safe zones, sans-serif weights, 4.5:1 contrast, 12–18f non-bouncy easing), Vox-style 10 motion moves, data-driven maps/charts, and attribution rules.
- **Motivational Video Editing:** [04-motivational-mastery.md](./references/04-motivational-mastery.md)
  - 4-phase emotional arc, silence-to-swell turning points, voice-over-first sidechain ducking (`-10` to `-15 dB`), risers/impacts, kinetic typography, and 9:16 vs 16:9 safe zones.
- **Audio, Color, Export & 5-Gate Technical QC:** [05-audio-color-technical-qc.md](./references/05-audio-color-technical-qc.md)
  - Vocal EQ/compression chain, LUFS/dBTP loudness tables, Rec.709 & EBU R103 scopes, H.264/ProRes export specs, automated FFmpeg QC/mastering commands, and final pass/fail delivery gate.
- **Viewer Psychology & Retention Engineering:** [06-viewer-psychology-retention.md](./references/06-viewer-psychology-retention.md)
  - First-8s banger hook & 30s curve, 3-tier Zeigarnik open loops, Dual-Coding / Cognitive Load balance, tactile collage cadence, micro-SFX timing, and pre-edit VO diagnostic criteria.
- **2026 Viral Character & Crystal-Clear Visuals:** [07-2026-viral-styles-character-visuals.md](./references/07-2026-viral-styles-character-visuals.md)
  - 7 dominating Reels/Shorts formats (Zack D Films/Fern 3D diorama, 2D/3D hybrid parallax, `CharAI`/ink acting, White Minimal/Dark Glass, News forensic doc, AI Twin multi-shot), `2×` SSAA clarity laws, 31 character emotions, and acting cadence.
- **Claude, Blender & GPT 3D/Code Pipelines:** [08-claude-blender-gpt-3d-pipelines.md](./references/08-claude-blender-gpt-3d-pipelines.md)
  - Deterministic `window.seek(t)` (`HyperFrames`/Three.js/Remotion), headless Blender `bpy` Cycles CPU recipes across 14 art styles, and GPT 6-dimension video forensics & clean-plate prompt hygiene.
- **Horror Storytelling & Visual Character Mastery:** [09-horror-storytelling-mastery.md](./references/09-horror-storytelling-mastery.md)
  - High-level animated/3D horror craft (`Wansee` / `Llama Arts` / `Khooni Monday` / `Fern`-tier dark 3D): midnight cold opens, volumetric fog/flashlight rigs, multi-scene victim/entity identity locks, slow dolly creep & Dutch tilts, sub-bass dread + 1s silence-drop scares, and chilling Devanagari styling.

## Non-Negotiable 5-Gate Quality Control (Before Every Final Delivery)

Never deliver an edit directly from the timeline—**always inspect the exported file** end-to-end across all five gates:
1. **Picture Gate:** Zero stray 1–2 frame flash/black frames, offline clips, unintended gamma shifts, or edge-cropped titles/lower thirds.
2. **Sound Gate:** Dialogue crystal-clear on both headphones and phone/laptop speakers; music ducked cleanly under speech; zero pops, clipping, or lip-sync drift; integrated LUFS and true peak (`dBTP`) verified.
3. **Text & Captions Gate:** Every name, designation, date, number, and map label checked against written sources; zero placeholders; synced UTF-8 captions with readable dwell time.
4. **Legal & Brand Gate:** Cleared media/music licenses; sensitive faces/plates/documents masked; brand colors/fonts/disclaimers accurate.
5. **File & Spec Gate:** Exported container, codec, pixel format (`yuv420p`), constant frame rate, aspect ratio, audio sample rate (`48 kHz`), and playback integrity verified from first frame to last.

## Studio Automation Helpers (Available in `One-day/scripts/`)

When executing an approved video edit in this workspace, prefer these pre-verified helpers:
- `scripts/vo_audit.py` — Honest raw voiceover quality gate (SNR, clipping, 50/60 Hz hum, spectral balance, loudness, hook speed, and long-pause timestamps).
- `scripts/cutout.py` — AI background removal (`rembg`) + paper-collage outline + cinema drop shadow transparent RGBA PNG generator.
- `scripts/sfx_pack.py` — Generate royalty-free `48 kHz` studio SFX stems (`whoosh_soft`, `whoosh_fast`, `sub_impact`, `riser_4s`, `pop_tick`, `paper_flick`, `type_click`).
- `scripts/render_overlay.py` — Render 32-bit transparent RGBA PNG overlays (`lower-third`, `highlight-label`, `chapter-card`, `callout-stat`, `dateline-pill`, `quote-card`) with Hindi + English typography via headless Chrome.
- `scripts/srt_to_ass.py` — Convert `.srt` captions to Devanagari-safe `1080p` `.ass` subtitles (`standard` or `kinetic` mode, `16:9` or `9:16`).
- `scripts/audio_analyze.py` — Auto-transcribe speech with timestamps (`transcribe`), detect musical beat onsets (`beats`), and mix voiceover + sidechain-ducked music (`mix`).
- `scripts/qc_audit.py` — Automated 5-Gate QC (`ffprobe`, `blackdetect`, `freezedetect`, `ebur128`, plus a visual timestamped contact sheet PNG).

