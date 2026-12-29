#!/usr/bin/env python3
"""Convert SRT or timed JSON into broadcast-safe ASS subtitles with full Devanagari shaping."""
import argparse
import re
import textwrap
from pathlib import Path

ASS_TEMPLATE = """[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Standard,{font},{fontsize},&H00FFFFFF,&H000000FF,&H000F172A,&HA0000000,{bold},0,0,0,100,100,0,0,1,{outline},{shadow},{alignment},{margin_lr},{margin_lr},{margin_v},1
Style: Kinetic,{font},{kinetic_size},&H00FFFFFF,&H000B9EF5,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,4,2,{alignment},{margin_lr},{margin_lr},{kinetic_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{events}
"""


def srt_time_to_ass(ts: str) -> str:
    h, m, rest = ts.strip().replace(",", ".").split(":")
    s, ms = rest.split(".")
    cs = int(round(int(ms[:3].ljust(3, "0")) / 10.0))
    if cs >= 100:
        cs = 99
    return f"{int(h)}:{int(m):02d}:{int(s):02d}.{cs:02d}"


def parse_srt(content: str) -> list[tuple[str, str, str]]:
    blocks = re.split(r"\r?\n\r?\n+", content.strip())
    items = []
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        time_idx = 1 if "-->" in lines[1] else 0
        if "-->" not in lines[time_idx]:
            continue
        start_raw, end_raw = [p.strip() for p in lines[time_idx].split("-->")[:2]]
        end_raw = end_raw.split()[0]
        text = " ".join(lines[time_idx + 1:])
        items.append((srt_time_to_ass(start_raw), srt_time_to_ass(end_raw), text))
    return items


def wrap_caption(text: str, max_chars: int = 44) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    wrapped = textwrap.wrap(clean, width=max_chars, break_long_words=False)
    if len(wrapped) > 2:
        mid = len(wrapped) // 2
        wrapped = [" ".join(wrapped[:mid]), " ".join(wrapped[mid:])]
    return r"\N".join(wrapped)


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert SRT subtitles into Devanagari-safe ASS format.")
    parser.add_argument("input_srt", type=Path)
    parser.add_argument("output_ass", type=Path)
    parser.add_argument("--aspect", choices=["16:9", "9:16"], default="16:9")
    parser.add_argument("--mode", choices=["standard", "kinetic"], default="standard")
    parser.add_argument("--pos", choices=["bottom", "top"], default="bottom")
    parser.add_argument("--font", default="Noto Sans Devanagari")
    parser.add_argument("--max-chars", type=int, default=44)
    args = parser.parse_args()

    alignment = 8 if args.pos == "top" else 2
    if args.aspect == "16:9":
        width, height = 1920, 1080
        fontsize, kinetic_size = 48, 72
        margin_lr, margin_v, kinetic_v = 110, 56, 150
    else:
        width, height = 1080, 1920
        fontsize, kinetic_size = 54, 80
        margin_lr, margin_v, kinetic_v = 90, 420, 520

    entries = parse_srt(args.input_srt.read_text(encoding="utf-8"))
    style_name = "Kinetic" if args.mode == "kinetic" else "Standard"
    max_chars = 22 if args.mode == "kinetic" else args.max_chars

    event_lines = []
    for start, end, text in entries:
        formatted = wrap_caption(text, max_chars=max_chars)
        event_lines.append(f"Dialogue: 0,{start},{end},{style_name},,0,0,0,,{formatted}")

    ass_text = ASS_TEMPLATE.format(
        width=width,
        height=height,
        font=args.font,
        fontsize=fontsize,
        kinetic_size=kinetic_size,
        bold=1,
        outline=3,
        shadow=1,
        alignment=alignment,
        margin_lr=margin_lr,
        margin_v=margin_v,
        kinetic_v=kinetic_v,
        events="\n".join(event_lines),
    )
    args.output_ass.parent.mkdir(parents=True, exist_ok=True)
    args.output_ass.write_text(ass_text, encoding="utf-8")
    print(f"Wrote {len(entries)} subtitle events to {args.output_ass}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
