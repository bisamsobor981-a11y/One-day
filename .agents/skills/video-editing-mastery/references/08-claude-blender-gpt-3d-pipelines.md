# 08 — Claude, Blender & GPT Video Architectures (2026 Studio Reference)

Exact technical contracts for building deterministic motion graphics, 3D animations, 2.5D parallax reels, and viral style clones using **Claude (`HyperFrames` / `Three.js` / `Remotion`)**, **Blender (`bpy` headless / `blender-mcp`)**, and **GPT (`Video Code Studio` Forensics)**.

---

## 1. The Pure-Code Deterministic Rendering Contract (Claude / HyperFrames / Three.js)

Instead of letting a video diffusion model hallucinate blurry text or jittery UI, modern coding-agent pipelines write the scene as **pure function-of-time code**:

1. **Deterministic Clock Contract (`renderFrame(t)`):**
   - Every visual coordinate, camera position, light orbit, and particle location MUST be a closed-form or seeded function of `t` seconds (or `frameIndex`).
   - **Forbidden inside render scenes:** `Date.now()`, unseeded `Math.random()`, `requestAnimationFrame`, `setInterval`, `clock.getDelta()`, `play()`/`pause()` on `<video>` tags, or live external CDN network fetches that could stall a frame.
2. **Engine Selection Matrix:**
   - **HTML/CSS + GSAP (`HyperFrames` style):** Fast editorial explainers, kinetic typography, SaaS/app promos, broadcast HUD overlays, chart reveals. Use `left: 0; top: 0` positioning + GPU `transform` (`translate3d`, `scale`, `rotate`), never animate `top`/`left`/`width`/`height` jitter.
   - **Three.js / WebGL (`window.seek(t)` + Headless Chrome):** Stylised 3D product reveals, neon/cyberpunk camera flythroughs, isometric data worlds, toon/cel-shaded mascots, volumetric particles (`preserveDrawingBuffer: true`, `ACESFilmicToneMapping`, HDR emissive colors multiplied `3..6×` for `UnrealBloomPass`). HTML/CSS `<div class="title">` sits above WebGL canvas for crisp type!
   - **Remotion (`React`):** Data-driven multi-episode templates where props/JSON generate personalized scenes (`interpolate`, `spring` with zero CSS transition clashes).
   - **2.5D Perspective Parallax Engine (`banana3-25d` style):** Decompose 1 hero image into `L1` (inpainted opaque background plate, optional subtle optical DOF `blur_sigma 0.6–1.5`) + `L2..LN` native RGBA layers. Drive with 6 camera presets (`push_in`, `pull_out`, `pan_drift`, `dolly_zoom` Hitchcock lock on hero Z, `aerial_roll`, `figure8_loop`). Always run ECC alignment + Original Pixel Grafting so faces/details stay 100% locked to source artwork.
   - **Headless Blender (`bpy` Cycles CPU + OIDN):** True 3D characters (`Milo` rig), claymation, photoreal PBR physics (rigid body/cloth/fluid), glass refraction, caustics, and isometric 3D diorama worlds.

---

## 2. Headless Blender (`bpy`) & 14 Art-Style Technical Specs

Run cleanly without a display server (`EEVEE` requires OpenGL GUI; always default to **Cycles CPU** on cloud Linux VMs — note: Ubuntu `4.0.2` apt builds compile without OpenImageDenoiser, so explicitly set `S.cycles.use_denoising = False` unless upstream OIDN binary is installed):
```bash
blender -b -P scene.py -- --res 1080x1920 --fps 30 --secs 8 --samples 64 --out out.mp4
```

### Critical `bpy` Rules (Blender 3.6 → 4.5 Compatible)
- Always call `bpy.ops.wm.read_factory_settings(use_empty=True)` first, and guard denoising cleanly (`S.cycles.use_denoising = False` on Ubuntu apt `4.0.2`).
- Always convert Hex sRGB colors to **linear RGB** (`((c + 0.055)/1.055)**2.4`) before setting node colors.
- **Blender 4.0+ Principled BSDF Alias Guard:** Use a helper checking `(new_name, legacy_name)`, e.g. `('Coat Weight', 'Clearcoat')`, `('Specular IOR Level', 'Specular')`, `('Transmission Weight', 'Transmission')`, `('Sheen Weight', 'Sheen')`.
- **Coordinate System Reminder:** In Blender, **Z is UP** (and `-Y` looks into front). Set camera `TRACK_TO` empty target (`TRACK_NEGATIVE_Z`, `UP_Y`) instead of guessing Euler rotations.
- **Lookdev Stills Gate (`--still N`):** Render ONE PNG lookdev frame (`samples=96`) and verify colors/shadows/exposure (`AgX` / `Filmic Medium High Contrast`) before multi-frame animation. Offer 25% resolution draft preview (`270x480 @ 12 fps`) for timing approval first.
- **Organic Keyframing:**
  1. Set blocking keys first (`CONSTANT` interpolation on anticipation/contact/extreme/settle).
  2. Switch to `'BEZIER'` with `'AUTO_CLAMPED'` handles, plus explicit **overshoot keyframes** (5–8% past target before settling back).
  3. Add subtle `NOISE` F-curve modifier (`strength=0.012, scale=8`) on scale-Z for living micro-breath; bake physics caches (`bpy.ops.ptcache.bake_all(bake=True)`) before render.

### Condensed Material & Geometry Bibles (Never Mix Styles in One Shot)
- **Puffy / Bubbly:** Zero sharp edges! Bevel (`width ~30%`, `segments=6`) **before** Subsurf (`levels=2, render=3`); eyes placed `60%` up the head; `Roughness 0.42, Sheen 0.6, Coat 0.25`. Soft giant area lights (`3–4m`).
- **Claymation:** Bevel `15%` + Subsurf `2` + `Noise Texture -> Bump (scale 8, detail 4, strength 0.02)`; `Roughness 0.90, Specular 0.20`; render **Motion Blur OFF** and hold/key poses every **2 frames ("on twos" at 12 fps look)**.
- **Low-Poly Flat:** `8–12` segment primitives, **Shade Smooth OFF**, zero bevel, `Roughness 0.80`, one crisp low sun (`15–30°`) for graphic hard shadows.
- **Isometric Diorama:** Orthographic camera (`Blender rot (55.3°, 0°, 45°)` / `Three.js atan(1/sqrt(2)) = 35.264°` elevation); camera holds steady (`<=1°` drift) while miniature world animates inside.
- **Neon / Cyberpunk:** Base `#0A0A12` (`Metallic 0.8, Roughness 0.3`), neon shades **ONLY as Emission (`strength 5–15`)**, wet glossy floor (`Roughness 0.1`), dark world (`0.05–0.1`), Compositor Fog Glow bloom (`threshold 1.0`).
- **Cel / Anime:** `Shader to RGB -> 2-stop Color Ramp`, inverted-hull/Freestyle ink outlines (`3–5px`), 2–3 frame snappy smear scales (`3×` along motion) + 1–2 frame white impact flashes.
- **Realistic PBR:** `1–3mm` micro-bevels on every edge so highlights catch, Metallic strictly `0.0` or `1.0` (never `0.5`), `128–512` Cycles samples + OIDN denoiser, motivated key + `15%` rim separation + subtle handheld camera noise (`±0.15°`).

---

## 3. GPT / Big-Model Video Forensics & Style-Cloning Workflow (`GPT-code-video-skills`)

When the user drops a reference Reel/Short or says *"is type ka video bana do"*, execute this 4-step forensic loop BEFORE editing:

1. **Signal + Visual Deconstruction (`DOSSIER`):**
   - Cut cadence & shot length rhythm (e.g. `1.2s hook -> 2.1s rapid B-roll -> 3.0s diagram`).
   - Source lineage split: distinguish **Real Footage / Product Photo** (preserve exact pixels, animate in code) vs **Pure-Code Motion** (re-implement directly in HTML/Three.js/Blender) vs **Gen-AI Clean Plate** (re-prompt cleanly).
   - Palette Hex extraction, Font family & caption safe height (`>= 2%` frame height), Camera curve (`push-in`, `whip-pan`, `splineAt`), and SFX/BPM alignment (`±2 frames` tolerance).
2. **Audio-First Frame Lock Rule:**
   - **Never** invent fixed visual timelines before measuring voiceover timestamps. Trim only genuine dead air cleanly (`-47 dB` RMS gate with `90ms` lead + `140ms` tail breath guards so consonant openings/endings never chop off!). Derive `[start_frame, end_frame)` directly from measured audio beats.
3. **4 Static Prompt Sanitization Redlines (Before Sending to Any Image/Video AI):**
   - **Block non-physical UI-drag hallucinations:** Never ask an AI video generator to animate UI dragging/resizing/zooming UI boxes — render UI/collage motion in deterministic code!
   - **Enforce Clean Plates:** Strip any positive mention of captions, stickers, corner logos, or borders from AI prompts so generated plates are pure full-bleed visuals.
   - **Positive Phrasing Only:** Rewrite `"no box / no extra hand / without text"` into `"minimal bare surface, single subject cleanly centered"`.
   - **Purge Subject Swap Leftovers:** When adapting a template to a new topic/product, delete all old subject adjectives/colors so zero cross-contamination occurs.
4. **Cinematic Easing Discipline (Zero Linear Motion):**
   - Camera: `easeInOutSine` / `easeInOutCubic` / `easeInOutQuint` (`72–120f` push-ins); **Keep camera moving across cuts** (`linear` midpoint velocity into cuts, ease to rest only on final hold!).
   - Entrances & UI Pops: `easeOutCubic` / `easeOutBack` (`s=1.70158`), staggered by `0.15–0.30s` (`4–9f`), never all appearing at once.
   - Gravity / Drop: `easeInCubic` fall -> `2–3f` impact squash + micro-shake -> `6–8f` overshoot settle.
