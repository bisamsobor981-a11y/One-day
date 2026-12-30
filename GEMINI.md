# One day — Video Editing Project Guidelines

## Project Identity & Execution Gate
- **Purpose:** This project (**One day**) is dedicated exclusively to **professional video editing** across the categories defined by the user.
- **Strict Execution Rule:** **NEVER start creating, rendering, or editing a video automatically.** Only gather/update editing skills, workflows, or assets when instructed, and begin actual video editing **only when the user explicitly says to start** (typically one video/topic at a time).
- **Expandable Scope:** The user plans to add more video editing categories over time. Keep only the confirmed categories active until the user adds new ones.

## Confirmed Video Editing Categories (Current)
1. **Documentary Video Editing (All Topics)** — History, science/tech, true crime/mystery, geopolitics, biography, business/case studies, social/investigative explainers.
2. **News-Channel Style Documentary & Current Affairs Explainers** — Broadcast journalism standards, lower thirds, archival document zooms, maps, data charts, editorial motion graphics.
3. **Motivational Video Editing** — High-retention opening hooks, emotional 3-act/4-phase arc, voice-first sidechain music ducking, risers/impacts, kinetic typography/captions, contrast-graded B-roll.

## Required Workflow When Editing Is Requested
1. Load the `video-editing-mastery` skill (`lookup_skill` + relevant `references/*.md` including `06-viewer-psychology-retention.md`).
2. **Audit User Voiceover First:** The default narration source is the user's own recorded voiceover (AI TTS only if explicitly requested). Run `scripts/vo_audit.py` + listen/inspect delivery immediately upon receipt and give honest feedback if the audio or hook feels weak before cutting.
3. Confirm the **Pre-Edit Brief** (or apply creative autonomy when requested: genre/sub-style, retention hook, cutout/visual collage & SFX plan, `16:9`/`9:16`, `-14 LUFS`, Devanagari fonts) before final export.
4. Execute with **Zero-Mistake 5-Gate QC** (Picture, Sound, Text/Captions, Legal/Brand, Exported File verification) before marking any video complete.
