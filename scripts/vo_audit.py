#!/usr/bin/env python3
"""Objective voiceover diagnostic tool: SNR, clipping, hum, spectral balance, pacing, and hook energy audit."""
import argparse
import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np


def run_ffprobe(audio_path: Path) -> dict:
    res = subprocess.run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(audio_path)
    ], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def run_ebur128(audio_path: Path) -> dict:
    res = subprocess.run([
        "ffmpeg", "-nostdin", "-i", str(audio_path), "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"
    ], capture_output=True, text=True)
    txt = res.stderr
    summary = txt.split("Summary:")[-1] if "Summary:" in txt else txt

    def grab(pattern: str):
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None

    return {
        "integrated_lufs": grab(r"I:\s*([-\d.]+)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*([-\d.]+)\s*LU"),
        "true_peak_dbtp": grab(r"Peak:\s*([-\d.]+)\s*dBFS"),
    }


def extract_wav_array(audio_path: Path, sr: int = 16000) -> tuple[np.ndarray, int]:
    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "vo_16k.wav"
        subprocess.run([
            "ffmpeg", "-y", "-nostdin", "-i", str(audio_path),
            "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", str(wav_path)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(wav_path), "rb") as wf:
            frames = wf.readframes(wf.getnframes())
    samples = np.frombuffer(frames, dtype=np.int16).astype(np.float64) / 32768.0
    return samples, sr


def analyze_signal(samples: np.ndarray, sr: int) -> dict:
    if len(samples) < sr // 2:
        raise ValueError("Audio too short for reliable analysis (< 0.5s)")

    win = int(0.05 * sr)  # 50 ms windows
    n_win = len(samples) // win
    framed = samples[:n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(framed ** 2, axis=1) + 1e-12)
    rms_db = 20.0 * np.log10(rms + 1e-12)

    noise_floor_db = float(np.percentile(rms_db, 15))
    speech_thresh_db = max(noise_floor_db + 8.0, float(np.percentile(rms_db, 75)) - 14.0)
    voiced_mask = rms_db >= speech_thresh_db
    speech_db = float(np.median(rms_db[voiced_mask])) if np.any(voiced_mask) else float(np.median(rms_db))
    snr_db = speech_db - noise_floor_db

    clipped_samples = int(np.sum(np.abs(samples) >= 0.99))
    dc_offset = float(np.mean(samples))

    # Spectral bands over voiced segments
    voiced_samples = framed[voiced_mask].ravel() if np.any(voiced_mask) else samples
    spec = np.abs(np.fft.rfft(voiced_samples * np.hanning(len(voiced_samples)))) ** 2
    freqs = np.fft.rfftfreq(len(voiced_samples), 1.0 / sr)
    total_power = float(np.sum(spec) + 1e-12)

    def band_pct(f_lo: float, f_hi: float) -> float:
        m = (freqs >= f_lo) & (freqs < f_hi)
        return float(np.sum(spec[m]) / total_power * 100.0)

    # 50/60 Hz hum spike check relative to nearby 70-120 Hz band
    hum_50_60 = band_pct(47, 63)
    speech_core = band_pct(120, 4000)

    # Energy consistency across 15s segments (or halves if < 30s)
    chunk_len = min(len(samples) // 2, 15 * sr)
    chunks = []
    for start in range(0, len(samples) - chunk_len // 2, chunk_len):
        seg = samples[start:start + chunk_len]
        chunks.append(round(float(20.0 * np.log10(np.sqrt(np.mean(seg ** 2) + 1e-12))), 1))
    hook_8s = samples[:min(len(samples), 8 * sr)]
    hook_8s_db = round(float(20.0 * np.log10(np.sqrt(np.mean(hook_8s ** 2) + 1e-12))), 1)

    return {
        "duration_sec": round(len(samples) / sr, 2),
        "speech_rms_dbfs": round(speech_db, 1),
        "noise_floor_dbfs": round(noise_floor_db, 1),
        "estimated_snr_db": round(snr_db, 1),
        "voiced_ratio_pct": round(float(np.mean(voiced_mask) * 100.0), 1),
        "clipped_samples": clipped_samples,
        "dc_offset": round(dc_offset, 5),
        "band_pct": {
            "rumble_sub_80hz": round(band_pct(10, 80), 2),
            "hum_50_60hz": round(hum_50_60, 2),
            "mud_200_400hz": round(band_pct(200, 400), 2),
            "presence_2k_5k": round(band_pct(2000, 5000), 2),
            "sibilance_6k_7_8k": round(band_pct(6000, 7800), 2),
            "core_speech_120_4k": round(speech_core, 2),
        },
        "hook_8s_rms_dbfs": hook_8s_db,
        "chunk_15s_rms_dbfs": chunks,
        "presence_vs_mud_db": round(float(10.0 * np.log10((band_pct(2000, 5000) + 1e-6) / (band_pct(200, 400) + 1e-6))), 1),
        "sibilance_vs_presence_db": round(float(10.0 * np.log10((band_pct(6000, 7800) + 1e-6) / (band_pct(2000, 5000) + 1e-6))), 1),
    }


def analyze_pacing(samples_16k: np.ndarray, language: str | None, model_name: str, duration_sec: float) -> dict:
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    prompt = "यह एक हिंदी डॉक्यूमेंट्री और जानकारीपूर्ण वीडियो है। कृपया साफ देवनागरी लिपि में लिखें।" if language == "hi" else None
    segments_iter, info = model.transcribe(
        samples_16k.astype(np.float32),
        language=language,
        initial_prompt=prompt,
        word_timestamps=True,
        vad_filter=True,
    )
    segments = list(segments_iter)
    words = []
    for seg in segments:
        for w in (seg.words or []):
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    if not words:
        return {"detected_language": info.language, "word_count": 0, "overall_wpm": 0.0, "hook_30s_wpm": 0.0, "long_pauses": []}

    overall_wpm = len(words) / max(duration_sec / 60.0, 1e-6)
    w_8 = [w for w in words if w["start"] <= 8.0]
    w_30 = [w for w in words if w["start"] <= 30.0]
    hook_8_dur = min(duration_sec, 8.0)
    hook_30_dur = min(duration_sec, 30.0)

    long_pauses = []
    prev_end = 0.0
    for w in words:
        gap = w["start"] - prev_end
        if gap >= 0.7:
            long_pauses.append({"from_s": round(prev_end, 2), "to_s": round(w["start"], 2), "gap_s": round(gap, 2)})
        prev_end = max(prev_end, w["end"])

    return {
        "detected_language": info.language,
        "word_count": len(words),
        "overall_wpm": round(overall_wpm, 1),
        "hook_8s_wpm": round(len(w_8) / max(hook_8_dur / 60.0, 1e-6), 1),
        "hook_30s_wpm": round(len(w_30) / max(hook_30_dur / 60.0, 1e-6), 1),
        "lead_silence_sec": round(words[0]["start"], 2),
        "long_pause_count": len(long_pauses),
        "long_pauses": long_pauses[:12],
        "transcript_preview": " ".join(w["word"] for w in words[:45]),
    }


def build_verdict(sig: dict, lufs: dict, pacing: dict | None) -> dict:
    issues = []
    rerecord_flags = 0

    if sig["clipped_samples"] > 25 or (lufs.get("true_peak_dbtp") is not None and lufs["true_peak_dbtp"] > -0.2):
        issues.append("Audio clipping detected (distortion at peaks — cannot be cleanly un-clipped).")
        rerecord_flags += 1
    if sig["estimated_snr_db"] < 14.0:
        issues.append(f"Low Signal-to-Noise Ratio ({sig['estimated_snr_db']} dB < 14 dB) — heavy room/fan background noise.")
        rerecord_flags += 1
    elif sig["estimated_snr_db"] < 20.0:
        issues.append(f"Moderate background noise ({sig['estimated_snr_db']} dB SNR) — cleanable via spectral denoise + EQ.")

    if sig["noise_floor_dbfs"] > -38.0:
        issues.append(f"Elevated noise floor ({sig['noise_floor_dbfs']} dBFS).")
    if sig["band_pct"]["hum_50_60hz"] > 6.0:
        issues.append("Noticeable 50/60 Hz AC hum/buzz (fixable via notch/high-pass filter).")
    if sig["band_pct"]["rumble_sub_80hz"] > 8.0:
        issues.append("Sub-80 Hz mic rumble/handling thumps (fixable via 85 Hz high-pass).")
    if sig["band_pct"]["mud_200_400hz"] > 68.0:
        issues.append("Heavy 200-400 Hz boxiness/room mud (apply -3 dB EQ dip around 280 Hz).")
    if sig["presence_vs_mud_db"] < -22.0:
        issues.append(f"Vocal sounds muffled/distant (presence vs mud tilt {sig['presence_vs_mud_db']} dB — boost +2.5 dB @ 3.5 kHz or re-record closer to mic).")
    if sig["sibilance_vs_presence_db"] > 2.5 and sig["band_pct"]["sibilance_6k_7_8k"] > 4.0:
        issues.append("Sharp 6-8 kHz sibilance ('s/sh' hiss — apply de-esser).")

    if pacing:
        if pacing["lead_silence_sec"] > 0.6:
            issues.append(f"Slow dead opening ({pacing['lead_silence_sec']}s silence before first word — trim tight).")
        if 0 < pacing["hook_8s_wpm"] < 95.0:
            issues.append(f"Opening 8s hook feels slow ({pacing['hook_8s_wpm']} WPM) — tighten pauses or re-record punchier opening.")
        if 0 < pacing["overall_wpm"] < 105.0:
            issues.append(f"Overall narration pacing slow ({pacing['overall_wpm']} WPM) — watch for retention drag.")
        if pacing["long_pause_count"] >= 4:
            issues.append(f"{pacing['long_pause_count']} pauses >= 0.7s detected — tighten dead air during assembly.")

    if rerecord_flags > 0:
        verdict = "RERECORD_RECOMMENDED"
    elif len(issues) >= 2:
        verdict = "RESCUABLE_WITH_PROCESSING"
    else:
        verdict = "BROADCAST_READY"

    return {"verdict": verdict, "issues": issues}


def main() -> int:
    parser = argparse.ArgumentParser(description="Honest audio + pacing quality diagnostic for raw voiceovers.")
    parser.add_argument("audio", type=Path)
    parser.add_argument("--language", default=None, help="ISO language code (e.g., hi, en)")
    parser.add_argument("--model", default="base", help="faster-whisper model for pacing check")
    parser.add_argument("--skip-transcribe", action="store_true", help="Skip Whisper pacing analysis for instant DSP check")
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    probe = run_ffprobe(args.audio)
    lufs = run_ebur128(args.audio)
    samples, sr = extract_wav_array(args.audio)
    sig = analyze_signal(samples, sr)
    pacing = None if args.skip_transcribe else analyze_pacing(samples, args.language, args.model, sig["duration_sec"])
    verdict = build_verdict(sig, lufs, pacing)

    report = {
        "file": str(args.audio),
        "streams": probe.get("streams", []),
        "loudness": lufs,
        "signal": sig,
        "pacing": pacing,
        "assessment": verdict,
    }
    txt = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(txt, encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
