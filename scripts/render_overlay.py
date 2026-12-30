#!/usr/bin/env python3
"""Render broadcast-safe transparent RGBA PNG overlays using headless Google Chrome."""
import argparse
import html
import subprocess
import tempfile
from pathlib import Path
from PIL import Image


def build_html(kind: str, width: int, height: int, title: str, subtitle: str, accent: str) -> str:
    t = html.escape(title)
    s = html.escape(subtitle)
    safe_x = int(width * 0.05)
    safe_y = int(height * 0.05)

    if kind == "lower-third":
        body = f"""
        <div style="position:absolute;left:{safe_x}px;bottom:{max(safe_y, 96)}px;
          background:rgba(15,23,42,0.92);border-top:5px solid {accent};
          padding:20px 34px;min-width:520px;max-width:{width - 2*safe_x}px;
          box-shadow:0 12px 32px rgba(0,0,0,0.45);">
          <div style="color:#ffffff;font-size:40px;font-weight:700;line-height:1.25;">{t}</div>
          {f'<div style="color:#cbd5e1;font-size:22px;font-weight:500;margin-top:6px;letter-spacing:0.04em;">{s}</div>' if s else ''}
        </div>"""
    elif kind == "highlight-label":
        body = f"""
        <div style="position:absolute;left:{safe_x}px;top:{max(safe_y, 72)}px;
          display:inline-block;background:{accent};color:#0f172a;
          padding:12px 26px;font-size:38px;font-weight:800;letter-spacing:0.03em;
          box-shadow:0 8px 24px rgba(0,0,0,0.35);">
          {t}
        </div>"""
    elif kind == "chapter-card":
        body = f"""
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;
          align-items:center;background:rgba(15,23,42,0.86);padding:0 {safe_x}px;text-align:center;">
          <div style="width:96px;height:5px;background:{accent};margin-bottom:24px;"></div>
          <div style="color:#ffffff;font-size:64px;font-weight:800;line-height:1.2;">{t}</div>
          {f'<div style="color:#cbd5e1;font-size:30px;font-weight:500;margin-top:16px;">{s}</div>' if s else ''}
        </div>"""
    elif kind == "callout-stat":
        body = f"""
        <div style="position:absolute;right:{safe_x}px;top:{max(safe_y, 84)}px;
          background:rgba(15,23,42,0.92);border-right:6px solid {accent};
          padding:24px 36px;max-width:{int(width * 0.48)}px;text-align:right;
          box-shadow:0 12px 32px rgba(0,0,0,0.45);">
          <div style="color:{accent};font-size:64px;font-weight:800;line-height:1.1;">{t}</div>
          {f'<div style="color:#e2e8f0;font-size:24px;font-weight:600;margin-top:8px;line-height:1.3;">{s}</div>' if s else ''}
        </div>"""
    elif kind == "dateline-pill":
        body = f"""
        <div style="position:absolute;left:{safe_x}px;top:{max(safe_y, 64)}px;
          display:inline-flex;align-items:center;gap:12px;
          background:rgba(15,23,42,0.90);border:2px solid rgba(255,255,255,0.16);
          border-left:5px solid {accent};padding:10px 22px;
          box-shadow:0 8px 20px rgba(0,0,0,0.38);">
          <span style="color:#ffffff;font-size:24px;font-weight:700;letter-spacing:0.06em;">{t}</span>
          {f'<span style="color:{accent};font-size:22px;font-weight:600;">{s}</span>' if s else ''}
        </div>"""
    else:  # quote-card
        body = f"""
        <div style="position:absolute;left:{safe_x}px;right:{safe_x}px;bottom:140px;
          background:rgba(15,23,42,0.90);border-left:6px solid {accent};
          padding:28px 36px;box-shadow:0 12px 32px rgba(0,0,0,0.45);">
          <div style="color:#ffffff;font-size:38px;font-weight:700;line-height:1.35;">“{t}”</div>
          {f'<div style="color:#94a3b8;font-size:22px;font-weight:500;margin-top:12px;">— {s}</div>' if s else ''}
        </div>"""

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {width}px; height: {height}px; overflow: hidden;
    background: transparent;
    font-family: 'Inter', 'Montserrat', 'Noto Sans Devanagari', sans-serif;
    position: relative;
  }}
</style>
</head>
<body>{body}</body>
</html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render transparent RGBA PNG overlay via headless Chrome.")
    parser.add_argument("--kind", choices=["lower-third", "highlight-label", "chapter-card", "callout-stat", "dateline-pill", "quote-card"], required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--accent", default="#F59E0B")
    parser.add_argument("--aspect", choices=["16:9", "9:16"], default="16:9")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    width, height = (1920, 1080) if args.aspect == "16:9" else (1080, 1920)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        html_file = Path(tmpdir) / "overlay.html"
        html_file.write_text(build_html(args.kind, width, height, args.title, args.subtitle, args.accent), encoding="utf-8")
        subprocess.run([
            "google-chrome", "--headless", "--no-sandbox", "--disable-gpu",
            "--default-background-color=00000000",
            f"--window-size={width},{height}",
            f"--screenshot={args.out}",
            f"file://{html_file}"
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    im = Image.open(args.out)
    if im.mode != "RGBA":
        raise RuntimeError(f"Expected RGBA PNG, got {im.mode}")
    print(f"Rendered {args.kind} overlay ({im.size[0]}x{im.size[1]}, mode={im.mode}) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
