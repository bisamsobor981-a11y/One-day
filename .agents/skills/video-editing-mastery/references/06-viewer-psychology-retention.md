# Viewer Psychology & Retention Engineering Playbook

This playbook synthesizes empirical multimedia learning science, audience-retention analytics, and modern documentary storytelling craft (Vox, Johnny Harris, MagnatesMedia, Dhruv Rathee, Nitish Rajput, Mohak Mangal) so every edit maximizes watch-time without sacrificing journalistic credibility or audio-visual comfort.

---

## 1. Attention Curve & Hook Architecture

| Time Window | Viewer Brain State | Non-Negotiable Editing Target |
| :--- | :--- | :--- |
| **0.0s – 3.0s (Confirm the Click)** | Instant doubt: *"Is this clickbait or worth my time?"* | Frame 1 visual shock/contrast + immediate verbal stakes aligned with title/thumbnail. Zero slow channel logos or *"Hello friends"* greetings. |
| **3.0s – 8.0s (Banger Hook)** | Emotional scan (curiosity, shock, injustice, FOMO, awe). | Open with a sharp contrast, human stake, vivid consequence, or specific time-and-place anchor (*"3 May, 1937 — shaam ke 8 baje..."*). |
| **8.0s – 30.0s (Value Preview & Open Loop)** | Deciding whether to commit to the full runtime (benchmark: `>= 70%` retention at `0:30`). | State clearly what will be uncovered + plant the **Macro Open Loop** (**Zeigarnik Effect**) before sliding seamlessly into Act 1. |

### Five High-Retention Hook Archetypes (Pick One Per Video)
1. **The Paradox / Contrast Hook:** *"A company earning crores per minute started with a boy who couldn't afford a bicycle..."*
2. **Exact Time-Place Immersion:** Drop into a dramatic date/hour, let sparse foley/ambience breathe (`1.0–1.5s`), then drop the stakes.
3. **The Withheld Mechanism ("The Real Reason"):** Show the visible outcome first, then challenge the obvious assumption (*"People blame X, but records point somewhere else."*).
4. **Consequence / Specific Number Hook:** Anchor abstract history or policy to one concrete human or financial number shown boldly on screen.
5. **Visual Teaser / Cold Open Flash:** `4–8s` micro-montage of the climax proof (declassified file, map path, dramatic freeze-frame) followed by *"To see how it came to this..."*.

---

## 2. Zeigarnik Effect & Three-Tier Open Loops

Psychologist Bluma Zeigarnik showed that unfinished mental loops create mild cognitive tension that keeps attention active until resolved:
- **Macro Loop (Whole Video):** Opened in `0:00–0:30`, teased again at mid-point, closed only in the climax (`80–90%` mark).
- **Meso / Chapter Loops (Every Chapter Boundary):** **Never** cleanly finish Topic A before starting Topic B—that closure gives the brain permission to exit. Always end Chapter N by raising the complication of Chapter N+1 (*Bucket Brigades*: *"लेकिन यहीं कहानी में एक और मोड़ आया..."*, *"यह सिर्फ शुरुआत थी..."*) paired with an L-cut + audio riser.
- **Micro Loops (Within Scenes, `3–10s`):** Pose a sharp mini-question or highlight a redacted/blurred element right before revealing the clear graphic/cutout.

---

## 3. Cognitive Load & Dual-Coding Balance (Critical for Hindi Explainers)

Based on Paivio's **Dual-Coding Theory** and Sweller's **Cognitive Load Theory**:
1. **Pair Spoken Meaning With Synchronous Visual Evidence:** Whenever narration names a person, city, rupee figure, year, or mechanism, show the cutout, highlighted document line, or map pulse within **`<= 0.3s`** of the spoken cue.
2. **Prevent the Redundancy Effect (Never Overload Two Reading Channels):**
   - When an animated chart, map route, or annotated document already sits on screen, **DO NOT stack dense 2-line verbatim paragraphs across the same zone**.
   - Prefer **2–5 word keyword focal beats** (`highlight-label` or timed badge) aligned with speech, or place short clean subtitles strictly in the bottom `12–15%` safe band while keeping the main infographic uncluttered.
3. **Rule of One Focal Point:** Every shot/collage beat must guide the viewer's eye cleanly to **one dominant subject** (using blurred/textured dark background, white collage rim + drop shadow, or a yellow marker sweep).

---

## 4. Pacing & Pattern-Interrupt Cadence

- **Micro Visual Refresh (`3–7s`):** Swap B-roll shot, zoom level (`>= 15%` scale delta), cutout entry, map pan, or annotation sweep so static stillness never causes viewer drift (adjust slightly slower, `6–10s`, during deeply reflective verité or emotional testimony).
- **Macro Energy Reset (`25–45s`):** Shift musical stem temperature, background texture, or visual mode (e.g., from archival photo collage -> full-motion B-roll -> map zoom -> dark quote card) to restart the viewer's novelty clock.
- **Never Cut Mid-Breath on Unmotivated Rhythm:** Match cut transients slightly *on* or `2–3 frames` *before* accented speech beats or SFX hits so edits feel intentional and rhythmic.

---

## 5. Tactile Collage & Sound Design Psychology

1. **Handmade Visual Credibility (Vox / Harris / Indian Doc Craft):**
   - Paper/newsprint multiply texture (`6–12%` opacity), torn-paper or crisp white sticker borders around photographic cutouts (`scripts/cutout.py`), and dark vignette separation make 2D archival material feel 3D and thoroughly researched.
   - Slight stepped frame motion or clean linear/ease-out slide + gentle continuous drift beats cheesy bouncy transitions.
2. **Sound Shapes Emotion Before Eyes React:**
   - **Sub-Impact (`35–95 Hz`):** Weight and seriousness when a major reveal, year, or shock number lands.
   - **Soft Filtered Whoosh:** Smooths spatial movement of cutouts and arrows without harsh hiss.
   - **Tactile Paper / Typewriter Tick:** Anchors documents, legal quotes, and dateline tags in reality.
   - **Silence-to-Swell Contrast:** Dropping music completely `0.5–1.0s` before a key sentence triggers visceral focus faster than any loud sound effect.
3. **Hide the Wrap-Up:** Avoid verbal exit cues (*"To conclude"*, *"आज की वीडियो में इतना ही"*) until the final `3–5s` closing thought—viewers immediately swipe/click away at wrap-up signals.

---

## 6. Voiceover Diagnostic Gate (Honest Audit Before Editing)

Because narration carries **70%+** of documentary/motivational engagement, audit every user-supplied voiceover with `scripts/vo_audit.py` before cutting:
- **Clarity & Room Echo:** Flag thin/boxy EQ (`200–400 Hz`), mains hum (`50/60 Hz`), plosives, or excessive room echo (`SNR < 18 dB` or heavy reverb).
- **Hook Energy & Pacing:** Compare first `8s` and first `30s` WPM/energy against the rest of the read—Hindi documentary sweet spot is typically **`125–155 WPM`** (deliberate/investigative) or **`145–175 WPM`** (urgent explainer), with tight `< 0.55s` inter-phrase pauses except for intentional dramatic beats.
- **Action Policy:** If salvageable with post-processing (`highpass + EQ + de-ess + gentle denoise + pause tightening`), confirm with the user and clean it cleanly; if the opening hook or whole take is flat, muffled, or clipped, report exact timestamps and ask honestly for a fresh pickup before wasting edit hours.
