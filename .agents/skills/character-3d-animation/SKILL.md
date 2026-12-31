---
name: character-3d-animation
description: Production playbook for 2D/3D virtual characters, Blender headless 3D scenes, Three.js WebGL renders, 2.5D depth parallax, and crystal-clear code-driven animation (Puffy, Claymation, Low-Poly, Voxel, Isometric Diorama, Neon/Cyberpunk, Cel/Anime, Cartoon Bold, PBR). Activate whenever the user asks for character storytelling, 3D explainer shorts (Zack D Films / Fern style), 2.5D parallax, or Blender/Three.js animated visuals—never begin rendering until the user confirms style and topic.
---

# Character & 3D Animation Playbook

Complete pipeline synthesized from `Pro 3D Animator`, `Cinematic 3D Video`, `CharAI`, `ClaudeAnimationBase`, `Banana3 2.5D Parallax`, and `HyperFrames` for crystal-clear character & 3D visuals.

> **Strict Execution Gate:** Never start rendering or generating animation assets until the user specifies or confirms the video topic, style, and voiceover/audio source.

## 1. Choose the Right Production Path

| User Goal / Style | Recommended Engine | Key Quality Rule |
|---|---|---|
| **3D Diorama / Zack D Films / Fern / Product / Physics** | **Blender (`blender -b -P scene.py`)** Cycles CPU + OIDN OR **Three.js + Headless Chrome (`--scale 2`)** | Never default gray `#808080`; sRGB-to-linear hex conversion; Blender 4.x input alias guard; lookdev single frame first |
| **Horror Storytelling Visuals & Characters (`Wansee` / `Llama Arts` / 3D Dread)** | **Blender Volumetric Dark Fantasy / Retro PS1** OR **2.5D Parallax Flashlight Layers + Multi-Expression Character Sheet** | Lock victim & entity silhouette/clothing across shots; `SPOT` flashlight beam + `Principled Volume` fog + `#7FD8FF` moonlight rim; slow dolly creep, 3–4f panic blinks, silence-drop scares (`09-horror-storytelling-mastery.md`) |
| **Crystal-Clear UI / Editorial / Neon Motion** | **Three.js (`window.seek(t)`)** + **HTML/CSS HUD Overlays** (or `HyperFrames` GSAP timeline) | Never bake text into AI generators; render HTML typography over WebGL canvas; HDR emissive `color * 3..6` + bloom |
| **2D Virtual Character Storytelling** | **Code-Animated 2D Character Rig (`CharAI` / SVG / Canvas)** | 31 emotion acts (anticipation -> target -> overshoot), 3–4f blinks, eyes lead head turns by 2f, volume-preserving squash/stretch (`1/sqrt(s)`) |
| **Flat Art / Photo to 3D Depth Reel** | **2.5D Multi-Plane Parallax (`L1..LN`)** | Separate 3–6 Z planes (`L1` inpainted bg + `blurred DOF`), ECC alignment + Original Pixel Grafting, 6 camera presets (`dolly_zoom`, `push_in`, `aerial_roll`, etc.) |

## 2. Ten Non-Negotiables for Crystal-Clear Pro Results

1. **Zero Linear Motion:** Every camera or object move uses explicit easing (`easeOutCubic`, `easeOutBack`, `easeInOutSine`, `easeInCubic` for drops). `linear` is allowed ONLY for turntables or mid-cut momentum!
2. **Fast Actions, Slow Meanings ("One Read at a Time"):** Never stack two events at once. Anticipate (`4–6f`) -> snappy action (`3–8f`) -> hold (`12f`+) so mobile viewers register the point.
3. **Volume-Preserving Squash & Stretch:** Scaling Y by `s` requires scaling X & Z by `1 / sqrt(s)`. Anchor pivots at floor contact points (`ORIGIN_CURSOR`).
4. **Clean Plates & HTML Type Separation:** Keep AI scenes 100% free of rendered text/watermarks; composite Devanagari & English graphics separately at `1080×1920` or `2×` SSAA downsample (`yuv420p`, `bt709`).
5. **Style Consistency & Contact Shadows:** Stick to **1 of the 14 Art Style Bibles** per project (see [08-claude-blender-gpt-3d-pipelines.md](../video-editing-mastery/references/08-claude-blender-gpt-3d-pipelines.md)). Ground every character with tight contact shadows or soft bottom alpha feathering.
6. **Three-Point + Rim Lighting:** Key light + cool/warm counter fill + colored back **Rim Light (`10–20%`)** to carve crisp edges away from dark/colored backdrops.
7. **Lookdev & Contact Sheet Gate:** Always inspect 1 high-sample Lookdev PNG + an 8–12 frame still grid BEFORE executing long renders.
8. **Camera Motion Across Cuts:** Maintain slight velocity across internal scene cuts; ease to complete rest only on final holds. Never freeze world ambience (subtle dust/light drift/breathing keeps frames alive).
9. **Consistent Character Bible:** Lock exact silhouette, outfit, hair, and facial archetype across all scenes.
10. **Audio ±2 Frames Sync:** Sync risers before impacts (`sub_impact`, `whoosh`), voiceover first (measure duration -> drive frame counts), peak `< -1.0 dBTP`, `-14.0 LUFS` for Reels/YouTube.

## Detailed Technical Recipes

Read [07-2026-viral-styles-character-visuals.md](../video-editing-mastery/references/07-2026-viral-styles-character-visuals.md) and [08-claude-blender-gpt-3d-pipelines.md](../video-editing-mastery/references/08-claude-blender-gpt-3d-pipelines.md) in the workspace `video-editing-mastery` reference library for full `bpy` shaders, 14 material/palette presets, easing math, and 2D acting rules.
