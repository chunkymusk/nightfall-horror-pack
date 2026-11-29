#!/usr/bin/env python3
"""Chroma-key horror sprites onto transparent power-of-two PNGs."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

RAW = Path("/workspace/toehorror-pack/sources/images/raw")
OUT_FACES = Path("/workspace/toehorror-pack/sources/images/faces")
OUT_BODIES = Path("/workspace/toehorror-pack/sources/images/bodies")
PACK_DIR = Path("/workspace/toehorror-pack")
TEX = PACK_DIR / "assets/toejumpscare/textures/item"
PREVIEWS = Path("/workspace/toehorror-pack/sources/images/previews")

for p in (OUT_FACES, OUT_BODIES, TEX, PREVIEWS):
    p.mkdir(parents=True, exist_ok=True)

FACES = ["granny_face", "huggy_face", "freddy_face", "slender_face", "crawler_face", "baldi_face"]
BODIES = ["granny", "huggy", "freddy", "slender", "crawler", "baldi"]
SIZE = 1024



def chroma_rgba(im: Image.Image) -> Image.Image:
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, b), g)
    sat = np.where(mx > 1.0, (mx - mn) / np.maximum(mx, 1.0), 0.0)

    # Bright lime backdrop, including enclosed pockets (armpits, hair holes).
    # Olive knits stay: they are darker and much less green-dominant.
    hard = (g > 95) & ((g - r) > 32) & ((g - b) > 32) & (sat > 0.38)
    amount = (
        np.clip((g - r) / 50.0, 0.0, 1.0)
        * np.clip((g - b) / 50.0, 0.0, 1.0)
        * np.clip((sat - 0.22) / 0.40, 0.0, 1.0)
        * np.clip((g - 55.0) / 90.0, 0.0, 1.0)
    )
    alpha = 1.0 - np.clip(amount, 0.0, 1.0)
    alpha = np.where(hard, 0.0, alpha)

    def blur(chan: np.ndarray, radius: float) -> np.ndarray:
        im_a = Image.fromarray(np.clip(chan * 255.0, 0, 255).astype(np.uint8), "L")
        im_a = im_a.filter(ImageFilter.GaussianBlur(radius=radius))
        return np.asarray(im_a).astype(np.float32) / 255.0

    # Soften the cut, then force hard-green back to fully transparent
    # so the blur cannot reintroduce a green halo.
    alpha = blur(alpha, 0.8)
    alpha = np.where(hard, 0.0, alpha)
    alpha = np.clip(alpha, 0.0, 1.0)

    # Aggressive despill on every remaining pixel.
    spill = np.clip(g - np.maximum(r, b), 0.0, 255.0)
    # Stronger on the fringe
    fringe = (alpha > 0.02) & (alpha < 0.98)
    g2 = g - spill * np.where(fringe, 1.0, 0.85)
    r2 = r + spill * 0.12
    b2 = b + spill * 0.08

    # Any leftover bright lime on a low-alpha pixel: drop it.
    leftover = (g2 > 90) & ((g2 - r2) > 28) & ((g2 - b2) > 28)
    alpha = np.where(leftover & (alpha < 0.85), 0.0, alpha)

    out = np.dstack(
        [
            np.clip(r2, 0, 255).astype(np.uint8),
            np.clip(g2, 0, 255).astype(np.uint8),
            np.clip(b2, 0, 255).astype(np.uint8),
            np.clip(alpha * 255.0, 0, 255).astype(np.uint8),
        ]
    )
    return Image.fromarray(out, "RGBA")


def fit_square(im: Image.Image, size: int, crop: bool) -> Image.Image:
    """Place the keyed sprite on a transparent size x size canvas."""
    arr = np.asarray(im)
    a = arr[:, :, 3]
    ys, xs = np.where(a > 12)
    if len(xs) == 0:
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        return canvas

    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    if crop:
        pad_x = max(4, int((x1 - x0) * 0.04))
        pad_y = max(4, int((y1 - y0) * 0.03))
        x0 = max(0, x0 - pad_x)
        y0 = max(0, y0 - pad_y)
        x1 = min(im.width, x1 + pad_x)
        y1 = min(im.height, y1 + pad_y)
        im = im.crop((x0, y0, x1, y1))
    # For faces, keep full frame composition (already 1024 and filled).
    # Scale so the subject fits inside the square.
    scale = min(size / im.width, size / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(im, ((size - nw) // 2, (size - nh) // 2), im)
    return canvas


def checker_preview(im: Image.Image, path: Path) -> None:
    """Save a preview on a dark checker so transparency is visible."""
    w, h = im.size
    cell = 32
    bg = Image.new("RGBA", (w, h), (20, 20, 20, 255))
    pix = bg.load()
    for y in range(h):
        for x in range(w):
            if ((x // cell) + (y // cell)) % 2 == 0:
                pix[x, y] = (20, 20, 20, 255)
            else:
                pix[x, y] = (50, 50, 50, 255)
    bg.alpha_composite(im)
    bg.convert("RGB").save(path, "JPEG", quality=90)


def process_one(src_name: str, out_stem: str, dest_dir: Path, crop: bool) -> Path:
    src = RAW / src_name
    print(f"keying {src} -> {out_stem}")
    im = Image.open(src)
    keyed = chroma_rgba(im)
    # Keep a full-res keyed original in sources
    raw_out = dest_dir / f"{out_stem}_keyed.png"
    keyed.save(raw_out, "PNG")
    final = fit_square(keyed, SIZE, crop=crop)
    dest = TEX / f"{out_stem}.png"
    final.save(dest, "PNG", optimize=True)
    checker_preview(final, PREVIEWS / f"{out_stem}_preview.jpg")
    # Report coverage
    a = np.asarray(final)[:, :, 3]
    coverage = float((a > 12).mean())
    print(f"  {final.size} coverage={coverage:.1%} min={a.min()} max={a.max()}")
    if coverage < 0.08:
        raise SystemExit(f"too little subject left in {out_stem}")
    if coverage > 0.98:
        print(f"  WARN: almost no transparency in {out_stem}")
    return dest


def main() -> None:
    for name in FACES:
        process_one(f"{name}_raw.jpg", name, OUT_FACES, crop=False)
    for name in BODIES:
        process_one(f"{name}_body_raw.jpg", name, OUT_BODIES, crop=True)

    # pack.png 256x256
    icon = Image.open(RAW / "pack_icon_raw.jpg").convert("RGB")
    icon = icon.resize((256, 256), Image.Resampling.LANCZOS)
    icon.save(PACK_DIR / "pack.png", "PNG", optimize=True)
    icon.save(PREVIEWS / "pack_icon_preview.jpg", "JPEG", quality=90)
    print("wrote pack.png 256x256")


if __name__ == "__main__":
    main()
