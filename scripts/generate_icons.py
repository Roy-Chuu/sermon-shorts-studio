#!/usr/bin/env python3
"""
Generate Sermon Shorts Studio v4 app icon assets:
- assets/app_icon.png (1024x1024 crisp rounded-square studio badge)
- assets/app_icon.ico (multi-resolution Windows icon)
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"


def render_icon(size: int = 1024) -> Image.Image:
    # Draw at 2x supersampling for ultra-clean anti-aliasing
    scale = 2
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer rounded square background (dark navy #1b2b48)
    pad = int(s * 0.04)
    radius = int(s * 0.22)
    draw.rounded_rectangle(
        [pad, pad, s - pad, s - pad],
        radius=radius,
        fill=(27, 43, 72, 255),
        outline=(74, 126, 199, 210),
        width=int(s * 0.014),
    )

    # Subtle inner vertical glow panel
    inner_pad = int(s * 0.09)
    draw.rounded_rectangle(
        [inner_pad, inner_pad, s - inner_pad, s - inner_pad],
        radius=int(s * 0.17),
        fill=(22, 35, 60, 255),
        outline=(255, 255, 255, 28),
        width=int(s * 0.005),
    )

    # Vertical 9:16 Shorts frame centered
    fw = int(s * 0.44)
    fh = int(s * 0.72)
    fx0 = (s - fw) // 2
    fy0 = (s - fh) // 2
    fx1 = fx0 + fw
    fy1 = fy0 + fh

    # Soft shadow beneath frame
    sh_off = int(s * 0.016)
    draw.rounded_rectangle(
        [fx0 + sh_off, fy0 + sh_off, fx1 + sh_off, fy1 + sh_off],
        radius=int(s * 0.055),
        fill=(8, 13, 24, 140),
    )

    # Frame body (steel-blue header band + dark slate video body + navy footer band)
    draw.rounded_rectangle(
        [fx0, fy0, fx1, fy1],
        radius=int(s * 0.055),
        fill=(34, 52, 86, 255),
        outline=(243, 200, 75, 235),
        width=int(s * 0.014),
    )

    # Top light stone header band inside the 9:16 frame
    hdr_h = int(fh * 0.21)
    hdr_mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(hdr_mask).rounded_rectangle(
        [fx0 + int(s * 0.012), fy0 + int(s * 0.012), fx1 - int(s * 0.012), fy1 - int(s * 0.012)],
        radius=int(s * 0.044),
        fill=255,
    )
    band_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band_layer)
    # Light warm stone top header
    bd.rectangle([fx0, fy0, fx1, fy0 + hdr_h], fill=(239, 236, 230, 255))
    # Subtle steel-blue accent bar inside top header
    bar_w = int(fw * 0.62)
    bar_h = int(s * 0.022)
    bx0 = fx0 + int(fw * 0.11)
    by0 = fy0 + int(hdr_h * 0.34)
    bd.rounded_rectangle([bx0, by0, bx0 + bar_w, by0 + bar_h], radius=bar_h // 2, fill=(74, 126, 199, 255))
    # Amber accent pill under bar
    pill_w = int(fw * 0.38)
    pill_h = int(s * 0.020)
    py0 = by0 + bar_h + int(s * 0.018)
    bd.rounded_rectangle([bx0, py0, bx0 + pill_w, py0 + pill_h], radius=pill_h // 2, fill=(243, 200, 75, 255))

    # Bottom muted deep navy bar
    ftr_h = int(fh * 0.17)
    bd.rectangle([fx0, fy1 - ftr_h, fx1, fy1], fill=(46, 74, 114, 255))
    # Subtle subtitle line above footer
    sub_w = int(fw * 0.68)
    sub_h = int(s * 0.026)
    sx0 = (s - sub_w) // 2
    sy0 = fy1 - ftr_h - sub_h - int(s * 0.032)
    bd.rounded_rectangle([sx0, sy0, sx0 + sub_w, sy0 + sub_h], radius=int(s * 0.008), fill=(15, 20, 30, 210))
    bd.rounded_rectangle(
        [sx0 + int(sub_w * 0.12), sy0 + int(sub_h * 0.32), sx0 + int(sub_w * 0.88), sy0 + int(sub_h * 0.68)],
        radius=int(s * 0.004),
        fill=(255, 255, 255, 235),
    )

    # Composite bands clipped inside the rounded 9:16 frame
    clipped = Image.composite(band_layer, Image.new("RGBA", (s, s), (0, 0, 0, 0)), hdr_mask)
    img = Image.alpha_composite(img, clipped)
    draw = ImageDraw.Draw(img)

    # Center crisp white play triangle inside steel-blue circle
    cx = s // 2
    cy = fy0 + hdr_h + (fh - hdr_h - ftr_h - sub_h - int(s * 0.025)) // 2
    cr = int(s * 0.115)
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(74, 126, 199, 255), outline=(255, 255, 255, 220), width=int(s * 0.008))

    tri_r = int(cr * 0.52)
    tx_shift = int(tri_r * 0.16)
    pts = [
        (cx - int(tri_r * 0.68) + tx_shift, cy - int(tri_r * 0.85)),
        (cx - int(tri_r * 0.68) + tx_shift, cy + int(tri_r * 0.85)),
        (cx + int(tri_r * 0.92) + tx_shift, cy),
    ]
    draw.polygon(pts, fill=(255, 255, 255, 255))

    return img.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    png_path = ASSETS_DIR / "app_icon.png"
    ico_path = ASSETS_DIR / "app_icon.ico"

    icon = render_icon(1024)
    icon.save(png_path, format="PNG")
    icon.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"Generated: {png_path} ({png_path.stat().st_size} bytes)")
    print(f"Generated: {ico_path} ({ico_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
