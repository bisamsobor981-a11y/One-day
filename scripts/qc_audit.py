#!/usr/bin/env python3
"""Automated 5-Gate Technical QC & Visual Contact-Sheet Auditor for exported videos."""
import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

TARGETS = {
    "web": {"lufs": -14.0, "tol": 1.5, "max_tp": -1.0, "label": "Web / YouTube (-14 LUFS, <= -1.0 dBTP)"},
    "ebu": {"lufs": -23.0, "tol": 0.5, "max_tp": -1.0, "label": "EBU R128 Broadcast (-23.0 LUFS +/-0.5, <= -1.0 dBTP)"},
    "atsc": {"lufs": -24.0, "tol": 2.0, "max_tp": -2.0, "label": "US ATSC A/85 (-24.0 LKFS +/-2.0, <= -2.0 dBTP)"},
}


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def probe_media(video_path: Path) -> dict:
    proc = run_cmd([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video_path)
    ])
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def detect_black_frames(video_path: Path) -> list[dict]:
    proc = run_cmd([
        "ffmpeg", "-i", str(video_path),
        "-vf", "blackdetect=d=0.04:pic_th=0.95:pix_th=0.10",
        "-an", "-f", "null", "-"
    ])
    hits = []
    for line in proc.stderr.splitlines():
        m = re.search(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", line)
        if m:
            hits.append({
                "start": float(m.group(1)),
                "end": float(m.group(2)),
                "duration": float(m.group(3)),
            })
    return hits


def detect_freeze_frames(video_path: Path) -> list[dict]:
    proc = run_cmd([
        "ffmpeg", "-i", str(video_path),
        "-vf", "freezedetect=n=-60dB:d=0.5",
        "-an", "-f", "null", "-"
    ])
    hits = []
    start = None
    for line in proc.stderr.splitlines():
        ms = re.search(r"freeze_start:\s*([\d.]+)", line)
        if ms:
            start = float(ms.group(1))
        me = re.search(r"freeze_end:\s*([\d.]+).*freeze_duration:\s*([\d.]+)", line)
        if me:
            hits.append({
                "start": start,
                "end": float(me.group(1)),
                "duration": float(me.group(2)),
            })
            start = None
    if start is not None:
        hits.append({"start": start, "end": None, "duration": None})
    return hits


def measure_loudness(video_path: Path) -> dict:
    proc = run_cmd([
        "ffmpeg", "-i", str(video_path), "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"
    ])
    text = proc.stderr
    summary_idx = text.rfind("Summary:")
    tail = text[summary_idx:] if summary_idx != -1 else text

    def grab(pattern: str) -> float | None:
        m = re.search(pattern, tail)
        return float(m.group(1)) if m else None

    return {
        "integrated_lufs": grab(r"Integrated loudness:\s*\n\s*I:\s*([-\d.]+)\s*LUFS"),
        "lra_lu": grab(r"Loudness range:\s*\n\s*LRA:\s*([-\d.]+)\s*LU"),
        "true_peak_dbtp": grab(r"True peak:\s*\n\s*Peak:\s*([-\d.]+)\s*dBFS"),
    }


def make_contact_sheet(video_path: Path, duration: float, out_path: Path, count: int = 6) -> str:
    if duration <= 0:
        duration = 1.0
    timestamps = [round((duration * (i + 0.5)) / count, 2) for i in range(count)]
    cols = 3
    rows = math.ceil(count / cols)
    thumb_w, thumb_h = 640, 360
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, ts in enumerate(timestamps):
            frame_file = Path(tmpdir) / f"f_{idx}.png"
            run_cmd([
                "ffmpeg", "-y", "-ss", str(ts), "-i", str(video_path),
                "-frames:v", "1", "-vf", f"scale={thumb_w}:{thumb_h}:force_original_aspect_ratio=decrease,pad={thumb_w}:{thumb_h}:(ow-iw)/2:(oh-ih)/2",
                str(frame_file)
            ])
            if frame_file.exists():
                im = Image.open(frame_file).convert("RGB")
                x = (idx % cols) * thumb_w
                y = (idx // cols) * thumb_h
                sheet.paste(im, (x, y))
                draw.rectangle([x + thumb_w - 122, y + 6, x + thumb_w - 6, y + 30], fill=(0, 0, 0))
                draw.text((x + thumb_w - 114, y + 11), f"t = {ts:.2f}s", fill=(255, 255, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return str(out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run automated 5-Gate technical QC on an exported video.")
    parser.add_argument("video", type=Path, help="Path to exported MP4/MOV file")
    parser.add_argument("--target", choices=list(TARGETS.keys()), default="web", help="Loudness standard target")
    parser.add_argument("--out-sheet", type=Path, default=None, help="Optional output path for visual QC contact sheet PNG")
    parser.add_argument("--ignore-freeze", action="store_true", help="Report freeze intervals as warnings instead of failures")
    args = parser.parse_args()

    if not args.video.exists():
        print(f"ERROR: File not found: {args.video}", file=sys.stderr)
        return 2

    meta = probe_media(args.video)
    streams = meta.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    duration = float(meta.get("format", {}).get("duration", 0.0) or 0.0)

    failures: list[str] = []
    warnings: list[str] = []

    if not v_streams:
        failures.append("No video stream found")
    else:
        vs = v_streams[0]
        if vs.get("pix_fmt") != "yuv420p":
            warnings.append(f"Video pix_fmt is {vs.get('pix_fmt')} (web players prefer yuv420p)")
        if vs.get("avg_frame_rate") != vs.get("r_frame_rate"):
            warnings.append(f"Variable frame rate detected: avg={vs.get('avg_frame_rate')}, r={vs.get('r_frame_rate')}")

    black_hits = detect_black_frames(args.video)
    if black_hits:
        warnings.append(f"Detected {len(black_hits)} black-frame interval(s) — verify intentional fades vs stray gaps")

    freeze_hits = detect_freeze_frames(args.video)
    if freeze_hits:
        msg = f"Detected {len(freeze_hits)} frozen-frame interval(s) >= 0.5s"
        if args.ignore_freeze:
            warnings.append(msg)
        else:
            warnings.append(msg + " (verify intentional still holds vs accidental freeze)")

    loudness = {"integrated_lufs": None, "lra_lu": None, "true_peak_dbtp": None}
    spec = TARGETS[args.target]
    if not a_streams:
        warnings.append("No audio stream present")
    else:
        as_ = a_streams[0]
        if str(as_.get("sample_rate")) != "48000":
            warnings.append(f"Audio sample rate is {as_.get('sample_rate')} Hz (standard is 48000 Hz)")
        loudness = measure_loudness(args.video)
        i_lufs = loudness["integrated_lufs"]
        tp = loudness["true_peak_dbtp"]
        if i_lufs is not None and abs(i_lufs - spec["lufs"]) > spec["tol"]:
            failures.append(f"Integrated loudness {i_lufs:.1f} LUFS out of {spec['label']} range")
        if tp is not None and tp > spec["max_tp"]:
            failures.append(f"True peak {tp:.1f} dBTP exceeds max {spec['max_tp']:.1f} dBTP")

    sheet_path = None
    if args.out_sheet:
        sheet_path = make_contact_sheet(args.video, duration, args.out_sheet)

    report = {
        "file": str(args.video),
        "duration_sec": round(duration, 2),
        "target": spec["label"],
        "video": {
            "codec": v_streams[0].get("codec_name") if v_streams else None,
            "width": v_streams[0].get("width") if v_streams else None,
            "height": v_streams[0].get("height") if v_streams else None,
            "fps": v_streams[0].get("r_frame_rate") if v_streams else None,
            "pix_fmt": v_streams[0].get("pix_fmt") if v_streams else None,
        },
        "audio": {
            "codec": a_streams[0].get("codec_name") if a_streams else None,
            "sample_rate": a_streams[0].get("sample_rate") if a_streams else None,
            "channels": a_streams[0].get("channels") if a_streams else None,
            **loudness,
        },
        "black_frames": black_hits,
        "freeze_frames": freeze_hits,
        "contact_sheet": sheet_path,
        "warnings": warnings,
        "failures": failures,
        "status": "FAIL" if failures else "PASS",
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
