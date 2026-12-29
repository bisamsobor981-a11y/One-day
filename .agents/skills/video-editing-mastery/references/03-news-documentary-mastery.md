# News-Channel Style Documentary & Current Affairs Explainer Mastery

This playbook governs broadcast-grade news documentaries, investigative explainers, and visual journalism (inspired by BBC/DW/Al Jazeera documentary packages and Vox/editorial motion explainers). Credibility, clarity, and typographic discipline come first.

---

## 1. Journalistic Narrative Structure & Framing

- **The 5W1H Spine:** Within the opening 30–45 seconds, ground the viewer in **Who, What, Where, When**—then spend the body answering **Why** and **How**.
- **Verify Every Claim Visually:** Whenever the narrator cites a report, law, tweet, satellite shift, or official statement, show the **primary evidence** on screen with a highlighted excerpt and legible source citation (`Source: ... | Year`).
- **Balanced Pacing:** News documentaries move brisker than cinema documentaries (`3–6s` average shot duration during explainers) while slowing down deliberately (`6–12s`) for eyewitness testimony, impact statistics, or on-the-ground footage.
- **Clear Chapter Anchors:** Separate multi-part investigations with concise, restrained chapter cards (`Part 01: ...`, `Timeline: 2019–2024`) lasting `2.0–3.0 seconds`.

---

## 2. Broadcast Lower Thirds — Zero-Mistake Design & Motion Spec

Lower thirds are the #1 giveaway between amateur edits and broadcast-network quality. Follow these exact tolerances:

| Property | Broadcast Standard (1920x1080 Base; scale proportionally for 4K) |
| :--- | :--- |
| **Title Safe Area** | Minimum **5% inset** from all edges (`>= 96 px` left, right, and bottom at 1080p). Backing plate top around `Y ~ 820 px`. Never hug screen edges. |
| **Typography** | Medium-weight condensed sans-serif (`>= 400` weight: **Inter, Montserrat Medium, Barlow, Roboto, Noto Sans / Noto Sans Devanagari**). **Ban `< 300` thin weights & hairline serifs** (they strobe/flicker under broadcast compression). |
| **Visual Hierarchy** | **Name / Primary Line:** 20–30% larger & heavier (`24–32 px` at 1080p scale, or `42–54 px` for full broadcast legibility). **Role / Location Line:** smaller, lighter weight or muted grey (`#CBD5E1`), letter-spaced. Anchor with a thin solid **3–4 px brand accent bar**. |
| **Contrast & Backing Plate** | Minimum **4.5:1 contrast ratio**. Always place text over a solid or **85–95% opaque backing plate**—never rely on underlying video brightness. |
| **Animation Timing** | Build-in: **12–18 frames** (`15f` default at 25/30fps). Build-out: **8–12 frames** (exits slightly faster than entries). Hold on screen: **4–8 seconds** (long enough to read twice comfortably). |
| **Easing & Discipline** | **Cubic Bezier ease-in-out ONLY.** **Zero** elastic bounce, spring overshoot, 3D spin, or particle bursts. Max **one motion per element** (wipe or slide reveal, never both). |

### News-Specific Graphics Elements
- **Location / Dateline Tag (Top-Left or Top-Right Safe Zone):** Compact high-contrast pill (`NEW DELHI | ARCHIVE 2022` or `GROUND REPORT`) at `~72–96 px` inset.
- **Archival / Courtesy Bug:** Small unobtrusive corner credit (`Credit: Reuters / File Footage` or `Representative Visual`) whenever showing third-party or reconstructed footage.
- **Breaking / Developing Ticker:** Only use when emulating live TV news format; keep scrolling speed steady and readable (`~120–160 px/sec` at 1080p), never competing with main lower thirds.

---

## 3. Editorial Explainer Motion Graphics (Vox / Investigative Style)

Every animated element must **explain the narration**, never merely decorate it. Establish a **5-Line Visual System** before cutting: *Background surface/paper, Color palette (2–3 tones), Cutout/photo style, Typeface pair, Single accent highlight color.*

### The 10 Core Editorial Moves & Exact Timings (at 24 fps; scale proportionally for 30 fps)
1. **Highlighted Label (`>= 1.5s` hold, `6–8f` swipe):** 2–6 uppercase bold words on a solid highlighter block (e.g., near-black text on pale yellow `#FDE047` or cream -> ~13:1 contrast). Position in a clean quiet band (`~7–8%` of frame width height). Must tell the core point even on mute.
2. **Document Zoom (`2–4s`):** Archival newspaper, PDF, or court record rests on textured background; slow camera push-in while a translucent marker highlights the exact spoken phrase. Always render text sharp (never blurry zoomed thumbnails).
3. **Data-Verified Maps (`2–5s`, one camera move per shot):**
   - **Rule:** Never rely on AI-hallucinated maps—borders, coastlines, and city names MUST come from real geographic data (Natural Earth, OSM/QGIS, GEOlayers, or verified cartographic SVGs).
   - Typeset place names as clean vector/text layers above the map, never baked inside distorted imagery.
   - Trace routes with clean dashed/solid stroke animations + subtle drop shadow.
4. **Hand-Drawn Annotations (`8–15 frames` draw-on):** Circles, arrows, brackets, and underlines in a single brand accent color pointing straight to the face, clause, or detail named in voiceover.
5. **Growing Data Charts (`1–2s` build + `>= 1.5s` hold on final value):** Animate bars, trend lines, or counters cleanly from `0` to the verified figure; **always cite source + year at bottom corner**.
6. **Layered Parallax Push-In (Full shot duration):** Separate foreground cutout from background texture so a `5–10%` slow push-in creates natural 2.5D depth without 3D distortion.
7. **Tactile Paper / Cutout Transitions (`12–24 frames`):** Slides, tears, or folder flips timed to natural pauses in narration—avoid mushy morphs.
8. **Shape/Motion Match Transitions:** Carry eye focus across two scenes via shared circles, horizontal bars, or directional sweeps.
9. **Multi-Crop Punch-In:** Extract 2–3 distinct framings (wide context -> specific detail -> tight subject) from one high-res photograph/collage, timed directly to spoken nouns.
10. **Subtle Paper/Grain Texture & Stepped Motion:** Overlay low-opacity paper/film grain (`5–12%` opacity) and optionally step graphic animations at `12 fps` inside a `24 fps` timeline for tactile editorial warmth—**never strobe faster than 3 flashes/sec (WCAG 2.3.1)**.

---

## 4. News Documentary Verification & Safety Rules

- **Zero Spelling/Data Errors:** Double-check every proper noun, official title, currency unit, percentage, and date against primary sources before rendering.
- **Privacy & Legal Blurring:** Blur/pixelate license plates, uninvolved bystanders/minors, private phone numbers, and confidential screens unless legally cleared.
- **No Misleading Staging:** Clearly label dramatizations, AI visualizations, or illustrative graphics (`Illustrative Visual`) so journalistic trust is never compromised.
