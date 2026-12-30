#!/usr/bin/env python3
"""Create transparent RGBA subject cutouts with optional paper-collage rim and soft cinema drop shadow."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove


def add_collage_fx(rgba: Image.Image, outline_px: int, outline_color: str, shadow_blur: int, shadow_offset: tuple[int, int], trim: bool) -> Image.Image:
    alpha = rgba.getchannel("A")
    if trim:
        bbox = alpha.getbbox()
        if bbox:
            rgba = rgba.crop(bbox)
            alpha = rgba.getchannel("A")

    pad = outline_px + shadow_blur * 2 + max(abs(shadow_offset[0]), abs(shadow_offset[1])) + 8
    w, h = rgba.size
    cw, ch = w + 2 * pad, h + 2 * pad
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # Build expanded alpha mask for paper-collage sticker outline
    sticker_alpha = Image.new("L", (cw, ch), 0)
    sticker_alpha.paste(alpha, (pad, pad))
    if outline_px > 0:
        dilated = sticker_alpha.filter(ImageFilter.MaxFilter(outline_px * 2 + 1))
        dilated = dilated.filter(ImageFilter.GaussianBlur(0.8))
    else:
        dilated = sticker_alpha

    # Soft cinema drop shadow under sticker
    if shadow_blur > 0:
        sh_alpha = dilated.point(lambda p: int(p * 0.52))
        sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_fill = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
        sh_layer.paste(sh_fill, shadow_offset, sh_alpha)
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(shadow_blur))
        canvas = Image.alpha_composite(canvas, sh_layer)

    # White/accent paper sticker outline
    if outline_px > 0:
        from PIL import ImageColor
        rgb = ImageColor.getrgb(outline_color)
        rim = Image.new("RGBA", (cw, ch), (*rgb, 255))
        rim_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        rim_layer.paste(rim, (0, 0), dilated)
        canvas = Image.alpha_composite(canvas, rim_layer)

    fg_alpha = alpha.filter(ImageFilter.MinFilter(3)) if outline_px > 0 else alpha
    fg_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fg_layer.paste(rgba, (pad, pad), fg_alpha)
    canvas = Image.alpha_composite(canvas, fg_layer)

    if trim:
        fb = canvas.getchannel("A").getbbox()
        if fb:
            canvas = canvas.crop(fb)
    return canvas


def main() -> int:
    parser = argparse.ArgumentParser(description="AI background cutout + Vox/documentary collage sticker & drop shadow.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default="u2netp", help="rembg model: u2netp (fast), isnet-general-use, birefnet-portrait")
    parser.add_argument("--outline", type=int, default=8, help="Collage sticker rim width in px (0 disables)")
    parser.add_argument("--outline-color", default="#F8FAFC", help="Hex color for sticker outline")
    parser.add_argument("--shadow-blur", type=int, default=16, help="Drop shadow blur radius in px (0 disables)")
    parser.add_argument("--shadow-dx", type=int, default=8)
    parser.add_argument("--shadow-dy", type=int, default=14)
    parser.add_argument("--no-trim", action="store_true", help="Keep original image framing instead of cropping tight")
    args = parser.parse_args()

    src = Image.open(args.input).convert("RGBA")
    session = new_session(args.model, providers=["CPUExecutionProvider"])
    cut = remove(src, session=session, post_process_mask=True)
    if isinstance(cut, bytes):
        import io
        cut = Image.open(io.BytesIO(cut)).convert("RGBA")
    else:
        cut = cut.convert("RGBA")

    # Clean stray micro alpha specks (< 12)
    arr = np.array(cut)
    arr[:, :, 3] = np.where(arr[:, :, 3] < 12, 0, arr[:, :, 3])
    cut = Image.fromarray(arr, mode="RGBA")

    final_im = add_collage_fx(
        cut,
        outline_px=args.outline,
        outline_color=args.outline_color,
        shadow_blur=args.shadow_blur,
        shadow_offset=(args.shadow_dx, args.shadow_dy),
        trim=not args.no_trim,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    final_im.save(args.out, format="PNG")
    print(f"Rendered RGBA cutout ({final_im.size[0]}x{final_im.size[1]}, model={args.model}) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
