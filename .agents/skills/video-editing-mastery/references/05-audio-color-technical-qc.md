# Audio Mixing, Color Scopes, Export Specs & 5-Gate Technical QC

Technical excellence guarantees that creative storytelling never gets ruined by distorted audio, gamma shifts, flash frames, or rejected uploads.

---

## 1. Audio Mixing & Loudness Standards

### Standard Mix Bus Processing Order (Dialogue / VO)
1. **Gain Staging:** Normalize raw speech clips around `-16` to `-18 LUFS` (peaks around `-12` to `-6 dBFS`) before mixing.
2. **High-Pass Filter:** `80–100 Hz` (`12–18 dB/oct`) to strip mic rumble and AC hum.
3. **Noise Reduction:** Gentle broadband/spectral cleanup; **stop before voice sounds thin or metallic**.
4. **Corrective EQ:** Gentle cut (`-2` to `-3 dB`) around `200–350 Hz` if boxy/muddy; gentle presence lift around `3–5 kHz` (`+1.5 dB`) if muffled; notch out harsh sibilance (`6–8 kHz`) via de-esser.
5. **Vocal Compression:** `3:1`–`4:1` ratio, `10–20 ms` attack, `80–150 ms` release, targeting `3–6 dB` gain reduction on peaks.
6. **Music & SFX Bus:** Cut `1–3 kHz` slightly (`-2 dB`) on music beds so human speech sits effortlessly in front; apply sidechain ducking (`-10` to `-15 dB` under voice).
7. **Master Bus True-Peak Limiter:** Enforce ceiling strictly per delivery spec below.

### Loudness Targets by Destination (ITU-R BS.1770 / EBU R128)

| Destination | Integrated Loudness Target | True Peak Ceiling | Notes / LRA |
| :--- | :--- | :--- | :--- |
| **YouTube / Web / Social** | **`-14.0 LUFS`** (or `-16.0 LUFS` safe web master) | **`<= -1.0` to `-1.5 dBTP`** | YouTube turns louder mixes down; `-1.5 dBTP` prevents AAC inter-sample clipping |
| **European Broadcast (EBU R128 v5.0)** | **`-23.0 LUFS`** (`±0.5 LU`) | **`<= -1.0 dBTP`** | LRA typically `4–15 LU` for documentaries; short-term max `-18 LUFS` for promos/spots |
| **US Broadcast (ATSC A/85)** | **`-24.0 LKFS`** (`±2.0 LU`, dialogue-gated) | **`<= -2.0 dBTP`** | Required for US TV / CALM Act compliance |
| **Streaming Platforms** | **`-23` to `-27 LKFS`** | **`<= -2.0 dBTP`** | Confirm exact platform spec sheet (Netflix, Prime, etc.) |

---

## 2. Color Grading & Video Scopes (Zero Broadcast Errors)

1. **Color Space Baseline:** Grade and export in **Rec.709 SDR** (`bt709` primaries, transfer, and matrix) unless HDR is explicitly commissioned.
2. **Scope Verification Order:**
   - **Luma Waveform:** Verify shadows don't crush below `0 IRE` and highlights don't clip above `100 IRE`. For broadcast compliance (**EBU R103**), keep nominal levels in **`16–235` (8-bit)** or **`64–940` (10-bit)** (preferred tolerance `5–246` / `20–984`).
   - **RGB Parade:** Align white balance across neighboring shots so skin and neutrals stay consistent from cut to cut.
   - **Vectorscope:** Confirm human skin tones cluster near the **Skin Tone Line** (between red and yellow); keep overall saturation inside safe target boxes (over-saturated reds/neon graphics smear in H.264 compression).
3. **Export Gamma Check:** Always play the rendered MP4/MOV in target players (browser/VLC/mobile) to verify no washed-out or over-dark gamma shift occurred during export.

---

## 3. Export Specifications by Platform

| Deliverable | Resolution & FPS | Video Codec & Profile | Bitrate / Quality | Audio Spec |
| :--- | :--- | :--- | :--- | :--- |
| **YouTube / Web 1080p** | `1920x1080`, constant native FPS (`24/25/30/50/60`) | **H.264 High Profile**, `yuv420p`, Progressive, keyframe ~every `1–2s` | `12–20 Mbps` (24–30 fps) or `15–25 Mbps` (50–60 fps) / `CRF 16–18` | **AAC-LC**, `48 kHz`, Stereo, `320 kbps` (min `192k`) |
| **YouTube / Web 4K UHD** | `3840x2160`, constant native FPS | **H.264 High** or **H.265**, `yuv420p`, Progressive | `35–45 Mbps` (24–30 fps) or `53–68 Mbps` (50–60 fps) | **AAC-LC**, `48 kHz`, Stereo, `320 kbps` |
| **Vertical Reels / Shorts** | `1080x1920` (native 9:16, zero pillarboxes) | **H.264 High Profile**, `yuv420p`, Progressive | `12–20 Mbps` (or `CRF 17–18`) | **AAC-LC**, `48 kHz`, Stereo, `256–320 kbps` |
| **Archive / Mezzanine Master** | Native master resolution | **Apple ProRes 422 HQ** (`.mov`) or lossless/near-lossless | Mastering grade | **24-bit 48 kHz PCM** |

---

## 4. Automated FFmpeg Engineering & QC Recipes

Use these verified commands when assembling, normalizing, or auditing edits in a Linux/CLI workflow:

### A. Inspect Media Before Cutting
```bash
ffprobe -v error -show_format -show_streams -of json input.mp4
```

### B. Automated Picture QC (Detect Stray Black Frames & Frozen Frames)
```bash
# Detect accidental black frames (even 1-2 frame gaps: d=0.04 at 25/30fps)
ffmpeg -i export.mp4 -vf "blackdetect=d=0.04:pic_th=0.95:pix_th=0.10" -an -f null -

# Detect unintended freeze frames (>= 0.5s identical frames)
ffmpeg -i export.mp4 -vf "freezedetect=n=-60dB:d=0.5" -an -f null -
```

### C. Measure True Loudness (EBU R128 / BS.1770)
```bash
ffmpeg -i export.mp4 -af "ebur128=peak=true" -vn -f null -
```

### D. Two-Pass Broadcast / Web Loudness Normalization (`loudnorm`)
```bash
# Pass 1: Measure actual integrated I, true peak TP, and LRA
ffmpeg -i master.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -vn -f null -

# Pass 2: Apply exact linear/measured normalization without re-encoding video
ffmpeg -i master.mp4 -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<THRESH>:offset=<OFFSET>:linear=true" \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart export_web.mp4
```

### E. Voice-Over Sidechain Ducking Under Music
```bash
# [0:a] = clean narration/VO, [1:a] = music bed
ffmpeg -i voice.wav -i music.wav -filter_complex \
  "[0:a]asplit=2[vo_mix][vo_sc]; \
   [1:a][vo_sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=500:makeup=1[music_ducked]; \
   [vo_mix][music_ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89" \
  -ar 48000 -c:a pcm_s24le mixed_audio.wav
```

### F. Standardize Mixed Footage to Safe 1080p Rec.709 Master
```bash
# Scale to fill 1920x1080 cleanly (no stretching) or fit inside with clean pad, forcing yuv420p & CFR
ffmpeg -i raw_clip.mov \
  -vf "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p" \
  -c:v libx264 -profile:v high -crf 18 -preset slow -g 30 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart standardized.mp4
```

### G. Hindi / Devanagari Burned-In Subtitles & Visual Frame QC
- **NEVER burn raw `.srt` with default `libass` settings for Hindi (`Devanagari`)** — default `PlayRes` (`384x288`) can clip or mis-shape leading `ि` (`matra`) glyphs.
- Always author/convert burned-in Hindi captions as **`.ass` with explicit `PlayResX: 1920`, `PlayResY: 1080`, `ScaledBorderAndShadow: yes`, `Fontname: Noto Sans Devanagari`, `Encoding: 1`** (verified with `HarfBuzz-ng` complex shaper), OR render graphics/titles as transparent PNG layers via headless Chrome (`google-chrome --headless --screenshot`) and composite with `overlay`.
```bash
# Burn in .ass subtitles cleanly and extract sample frames for visual inspection
ffmpeg -i input.mp4 -vf "ass=captions.ass,format=yuv420p" -c:v libx264 -crf 18 -c:a copy output.mp4
ffmpeg -y -ss 1.0 -i output.mp4 -frames:v 1 qc_frame_01.png
```

---

## 5. Mandatory 5-Gate Pre-Delivery QC Checklist (Pass/Fail)

Always inspect the **final exported file**, never only the NLE timeline:

1. **Picture Gate:**
   - [ ] Zero 1–2 frame flash frames, stray black frames, or frozen placeholders (`blackdetect` / `freezedetect` clean).
   - [ ] Shot-to-shot color & exposure consistency verified; no unintended export gamma shift.
   - [ ] All graphics, lower thirds, and captions inside platform safe zones.
   - [ ] **Visual Frame Inspection:** Extract representative PNG frames from the exported MP4 (covering titles, lower thirds, charts, and captions) and inspect visually to confirm zero clipped strokes or overlap.
2. **Sound Gate:**
   - [ ] Speech crystal clear on **both** studio headphones and phone/laptop speakers.
   - [ ] Stereo balance accurate (voice centered, not trapped in L or R channel only).
   - [ ] Zero clicks, pops, digital clipping, or audible ducking pumping.
   - [ ] Lip-sync holds from first frame to final frame.
   - [ ] Integrated LUFS and True Peak (`dBTP`) verified against target spec.
3. **Text & Captions Gate:**
   - [ ] Every name, designation, date, number, map label, and URL verified against written sources.
   - [ ] Zero placeholder text (`Lorem ipsum`, `TK`, `Sample Title`).
   - [ ] Devanagari (`मात्राएं`, संयुक्त अक्षर, नुक्ता) and Latin typography verified visually with zero broken glyphs.
   - [ ] Every lower third/label stays long enough to be read twice comfortably.
   - [ ] Caption file (`.srt` / `.vtt` / `.ass`, plain UTF-8) verified in sync, max 2 lines (`<= 42 chars/line`), never covering faces or lower thirds if burned in.
4. **Legal & Brand Gate:**
   - [ ] Music, archival, and stock media cleared for target platform/territory.
   - [ ] Sensitive faces, license plates, private emails, or unverified third-party logos blurred/cleared.
   - [ ] Required citations, brand colors, logos, and disclaimers verified.
5. **File & Spec Gate:**
   - [ ] Container, codec, resolution, constant FPS, color tags (`bt709`), audio `48 kHz` verified via `ffprobe`.
   - [ ] Clean descriptive filename with version (`Project_Genre_1080p_v01.mp4`).
   - [ ] Exported file played start-to-finish cleanly without playback errors.
