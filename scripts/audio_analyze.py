#!/usr/bin/env python3
"""Audio transcription (faster-whisper), beat onset detection (scipy), and sidechain ducking mixer."""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks


def cmd_transcribe(args: argparse.Namespace) -> int:
    from faster_whisper import WhisperModel

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "whisper_16k.wav"
        subprocess.run([
            "ffmpeg", "-y", "-nostdin", "-i", str(args.audio),
            "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav_path)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(wav_path), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

    prompt = getattr(args, "initial_prompt", None)
    if not prompt and args.language == "hi":
        prompt = "यह एक हिंदी डॉक्यूमेंट्री और जानकारीपूर्ण वीडियो है। कृपया साफ देवनागरी लिपि में लिखें।"

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(
        samples,
        language=args.language,
        initial_prompt=prompt,
        word_timestamps=True,
        vad_filter=True,
    )
    segments = []
    srt_lines = []
    for idx, seg in enumerate(segments_iter, start=1):
        words = [
            {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for w in (seg.words or [])
        ]
        segments.append({
            "id": idx,
            "start": round(seg.start, 3),
            "end": round(seg.end, 3),
            "text": seg.text.strip(),
            "words": words,
        })
        srt_lines.append(f"{idx}\n{fmt_srt(seg.start)} --> {fmt_srt(seg.end)}\n{seg.text.strip()}\n")

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps({
        "language": info.language,
        "duration": round(info.duration, 3),
        "segments": segments,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    if args.out_srt:
        args.out_srt.parent.mkdir(parents=True, exist_ok=True)
        args.out_srt.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"Transcribed {len(segments)} segments ({info.language}) -> {args.out_json}")
    return 0


def fmt_srt(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    h = ms_total // 3_600_000
    m = (ms_total % 3_600_000) // 60_000
    s = (ms_total % 60_000) // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cmd_beats(args: argparse.Namespace) -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "mono.wav"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(args.audio),
            "-ac", "1", "-ar", "22050", "-f", "wav", str(wav_path)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(wav_path), "rb") as wf:
            sr = wf.getframerate()
            frames = wf.readframes(wf.getnframes())
        samples = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

    hop = 512
    n_frames = len(samples) // hop
    if n_frames < 4:
        print(json.dumps({"beats_sec": []}))
        return 0
    framed = samples[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(framed ** 2, axis=1) + 1e-9)
    flux = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    min_dist = max(1, int((args.min_gap * sr) / hop))
    peaks, _ = find_peaks(flux, height=float(np.percentile(flux, 85)), distance=min_dist)
    beats = [round(float(p * hop) / sr, 3) for p in peaks]
    result = {"sample_rate": sr, "count": len(beats), "beats_sec": beats}
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    else:
        print(json.dumps(result, indent=2))
    return 0


def cmd_mix(args: argparse.Namespace) -> int:
    filter_complex = (
        f"[0:a]highpass=f=85,acompressor=threshold=-20dB:ratio=3:attack=15:release=120,asplit=2[vo_mix][vo_sc];"
        f"[1:a]volume={args.music_db}dB,aloop=loop=-1:size=2e+09[mus_base];"
        f"[mus_base][vo_sc]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=500:makeup=1[mus_duck];"
        f"[vo_mix][mus_duck]amix=inputs=2:duration=first:normalize=0,"
        f"loudnorm=I={args.lufs}:TP=-1.5:LRA=11"
    )
    args.out_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(args.voice), "-i", str(args.music),
        "-filter_complex", filter_complex,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(args.out_wav)
    ], check=True)
    print(f"Mixed voice + sidechain-ducked music -> {args.out_wav}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Studio audio sync, beat detection, and sidechain mixing tool.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_tr = sub.add_parser("transcribe", help="Transcribe speech with timestamps")
    p_tr.add_argument("audio", type=Path)
    p_tr.add_argument("--out-json", type=Path, required=True)
    p_tr.add_argument("--out-srt", type=Path, default=None)
    p_tr.add_argument("--language", default=None, help="ISO code like hi or en (auto-detect if omitted)")
    p_tr.add_argument("--model", default="base")
    p_tr.add_argument("--initial-prompt", default=None, help="Optional script/vocabulary prompt (auto Devanagari if --language hi)")

    p_bt = sub.add_parser("beats", help="Detect music onset/beat timestamps in seconds")
    p_bt.add_argument("audio", type=Path)
    p_bt.add_argument("--min-gap", type=float, default=0.35, help="Minimum seconds between detected beats")
    p_bt.add_argument("--out-json", type=Path, default=None)

    p_mx = sub.add_parser("mix", help="Mix voiceover + sidechain-ducked music to target LUFS")
    p_mx.add_argument("--voice", type=Path, required=True)
    p_mx.add_argument("--music", type=Path, required=True)
    p_mx.add_argument("--out-wav", type=Path, required=True)
    p_mx.add_argument("--music-db", type=float, default=-12.0)
    p_mx.add_argument("--lufs", type=float, default=-14.0)

    args = parser.parse_args()
    if args.cmd == "transcribe":
        return cmd_transcribe(args)
    if args.cmd == "beats":
        return cmd_beats(args)
    return cmd_mix(args)


if __name__ == "__main__":
    raise SystemExit(main())
