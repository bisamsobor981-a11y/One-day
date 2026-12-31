---
name: viral-video-forensics
description: Reference video reverse-engineering, visual style cloning, and AI prompt sanitization workflow (adapted from GPT/Claude/Gemini Video Code Studio forensics). Use whenever the user shares a reference Reel/Short/YouTube video or names a creator style ("is type ka video chahiye", Iman Gadzhi, MagnatesMedia, Zack D Films, Fern, Vox, AI Twin) to extract exact cut cadence, palette, camera curve, 3-layer motion, and prompt blueprints before building.
---

# Viral Video Forensics & Style-Cloning Skill

Turns any viral reference video or creator style into an exact, reproducible engineering blueprint before writing a single render frame.

> **Execution Gate:** Forensics/analysis can run immediately when a reference is shared; never execute final video generation until the user confirms topic, audio/voiceover, and chosen style.

## 1. Six-Dimension Forensic Breakdown (`DOSSIER` Method)

When inspecting a reference video or style, audit these 6 concrete axes with measured frame/timestamp evidence (never guess):

1. **Source Lineage Map:** Classify every shot cleanly:
   - **Real Media / Product Photo** -> Keep exact source pixels (`Original Pixel Grafting` / crisp animated framing), NEVER redraw with Gen-AI.
   - **Pure-Code Motion Graphics** -> Reconstruct deterministically in HTML/Chrome/GSAP (`HyperFrames` pattern), Three.js, or Python/OpenCV.
   - **3D / Stylized CG** -> Recreate via headless Blender (`bpy` Cycles) or Three.js.
   - **Gen-AI Clean Plate / Twin** -> Re-prompt strictly as clean full-bleed footage (when API available), separating overlays into code.
2. **Foreground vs Packaging Separation:** Strip lower thirds, highlighter wipes, captions, stickers, progress bars, and Picture-in-Picture windows from the underlying camera footage so we log exact overlay timings independently.
3. **Cut Cadence & Retention Structure:** Measure Hook duration (`0–3s` pattern interrupt), open-loop placement (`0–8s`), average shot length (`~1.5–2.6s` for Reels), and music drop/silence windows.
4. **Audio-First Frame Timing Lock:** Always extract/measure the user's actual narration timestamps first (`scripts/vo_audit.py` + RMS silence detection at `-47 dB` with `90ms` lead / `140ms` tail breath guards) and compute shot frame bounds `[start_frame, end_frame)` from real voice beats.
5. **Visual Bible Extraction:** Record exact Hex palette (`bg`, `surface`, `primary`, `accent`, `text`), typography scale (`caption height >= 2%` of frame), lighting direction (`key + rim`), and camera curve (`push-in`, `whip-pan`, `dolly-zoom`, `orbit`).
6. **Three-Layer Motion Checklist:** Confirm Hero Action + Secondary Follow-Through + Ambient World Micro-Motion exist in every beat.

## 2. Four Static Pre-Gen Prompt Sanitization Redlines

Before sending any scene prompt to image/video AI generators (`generate_image`, Kling, Seedance, Veo, Runway):

1. **Block Non-Physical UI Drag Verbs:** Do not ask generative models to drag, resize boxes, or type crisp software UI — animate all UI/cursors/sliders cleanly in HTML/Chrome/Python code!
2. **Enforce Clean Plates Only:** Remove any positive word asking for text, subtitles, logos, borders, stickers, or multi-panel grids (`single clean frame, zero text, zero watermarks`).
3. **Affirmative Phrasing:** Rewrite negative traps (`"no extra hands, no text, no box"`) into concrete affirmative descriptions (`"hands clearly gripping bat handle, clean solid stadium backdrop"`).
4. **Purge Subject-Swap Contamination:** When replacing an athlete, creator, or product from a template, delete every residual adjective, jersey color, and prop from the previous reference.

## 3. Multi-Shot Character Consistency Lock

- **Identity Sheet First:** Lock exact face archetype, hair, attire silhouette, and neutral studio light into one master character sheet (`portrait + full body`), plus a consistent **Scene Attire Reference** so characters never change clothes mid-reel.
- **2026 External AI Video Notes:** OpenAI Sora API/app was shut down in March 2026; current top commercial generators for consistent native audio/multi-shot avatars are **Kling 3.0/4.0 Omni (`Elements 3.0` + `AI Director`)**, **Seedance 2.5**, **Google Veo 3.1 / Gemini Omni**, **Runway Gen-4.5**, and **HeyGen Avatar 6**. Locally inside this studio, our zero-API pipeline combines **Blender `bpy` + Three.js Chrome (`scale=2`) + `rembg` Cutouts + Chromium RGBA HUD + `-14 LUFS` Sound Mastering**.
