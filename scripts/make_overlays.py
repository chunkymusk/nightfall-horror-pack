#!/usr/bin/env python3
"""Original transparent texture overlays (blood, scratches, grime, vignette, static, cracks)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path("/workspace/toehorror-pack/assets/toejumpscare/textures/overlay")
PREV = Path("/workspace/toehorror-pack/sources/images/previews")
SRC = Path("/workspace/toehorror-pack/sources/images/overlays")
OUT.mkdir(parents=True, exist_ok=True)
PREV.mkdir(parents=True, exist_ok=True)
SRC.mkdir(parents=True, exist_ok=True)
SIZE = 1024
RNG = np.random.default_rng(20261129)


def save(name: str, im: Image.Image) -> None:
    im = im.convert("RGBA")
    dest = OUT / f"{name}.png"
    im.save(dest, "PNG", optimize=True)
    im.save(SRC / f"{name}.png", "PNG")
    # preview on mid grey
    bg = Image.new("RGBA", im.size, (90, 90, 90, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(PREV / f"{name}_preview.jpg", "JPEG", quality=90)
    print(f"wrote {dest} {im.size}")


def overlay_blood() -> Image.Image:
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Large drips and irregular blotches
    for _ in range(28):
        x, y = int(RNG.integers(40, SIZE - 40)), int(RNG.integers(20, SIZE - 80))
        rx, ry = int(RNG.integers(18, 90)), int(RNG.integers(22, 120))
        color = (int(RNG.integers(70, 130)), 0, 0, int(RNG.integers(140, 230)))
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=color)
        # drip
        if RNG.random() > 0.3:
            tw = int(RNG.integers(3, 10))
            ln = int(RNG.integers(40, 280))
            d.rectangle([x - tw, y, x + tw, min(SIZE - 1, y + ln)], fill=color)
            d.ellipse([x - tw * 2, y + ln - 8, x + tw * 2, y + ln + 16], fill=color)
    # Spatter droplets
    for _ in range(420):
        x, y = int(RNG.integers(0, SIZE)), int(RNG.integers(0, SIZE))
        r = int(RNG.integers(1, 7))
        color = (int(RNG.integers(80, 160)), int(RNG.integers(0, 12)), 0, int(RNG.integers(90, 220)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    im = im.filter(ImageFilter.GaussianBlur(radius=0.8))
    return im


def overlay_scratches() -> Image.Image:
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x1, y1 = int(RNG.integers(0, SIZE)), int(RNG.integers(0, SIZE))
        angle = float(RNG.uniform(-0.5, 0.5)) + (0 if RNG.random() > 0.3 else float(RNG.uniform(1.0, 2.2)))
        length = float(RNG.integers(40, 420))
        x2 = int(np.clip(x1 + length * np.cos(angle), 0, SIZE - 1))
        y2 = int(np.clip(y1 + length * np.sin(angle), 0, SIZE - 1))
        a = int(RNG.integers(80, 200))
        width = int(RNG.choice([1, 1, 1, 2]))
        color = (int(RNG.integers(200, 255)), int(RNG.integers(200, 255)), int(RNG.integers(200, 255)), a)
        d.line([(x1, y1), (x2, y2)], fill=color, width=width)
        # hairline fork
        if RNG.random() > 0.6:
            x3 = int(np.clip(x2 + RNG.integers(-80, 80), 0, SIZE - 1))
            y3 = int(np.clip(y2 + RNG.integers(-40, 40), 0, SIZE - 1))
            d.line([(x2, y2), (x3, y3)], fill=color, width=1)
    return im


def overlay_grime() -> Image.Image:
    noise = RNG.random((SIZE, SIZE)).astype(np.float32)
    # cheap value-noise by downsampling
    def fbm(octaves=5):
        acc = np.zeros((SIZE, SIZE), dtype=np.float32)
        amp = 1.0
        total = 0.0
        for o in range(octaves):
            s = max(4, SIZE // (2 ** (o + 2)))
            small = RNG.random((s, s)).astype(np.float32)
            layer = np.array(
                Image.fromarray((small * 255).astype(np.uint8), "L").resize((SIZE, SIZE), Image.Resampling.BICUBIC),
                dtype=np.float32,
            ) / 255.0
            acc += layer * amp
            total += amp
            amp *= 0.55
        return acc / total

    n = fbm()
    # Dark brown/green filth, stronger in corners and streaks
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    cx = (xx / (SIZE - 1) - 0.5) * 2
    cy = (yy / (SIZE - 1) - 0.5) * 2
    corner = np.clip((cx * cx + cy * cy) - 0.3, 0, 1)
    amount = np.clip((n - 0.42) * 2.2, 0, 1) * (0.35 + 0.65 * corner)
    r = (40 + n * 50).astype(np.uint8)
    g = (28 + n * 36).astype(np.uint8)
    b = (18 + n * 22).astype(np.uint8)
    a = np.clip(amount * 200, 0, 200).astype(np.uint8)
    arr = np.dstack([r, g, b, a])
    return Image.fromarray(arr, "RGBA")


def overlay_vignette() -> Image.Image:
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    cx = (xx / (SIZE - 1) - 0.5) * 2
    cy = (yy / (SIZE - 1) - 0.5) * 2
    d = np.sqrt(cx * cx + cy * cy)
    # Smooth dark falloff, almost black at the edges
    amount = np.clip((d - 0.35) / 0.85, 0, 1) ** 1.6
    a = np.clip(amount * 230, 0, 230).astype(np.uint8)
    z = np.zeros((SIZE, SIZE), dtype=np.uint8)
    arr = np.dstack([z, z, z, a])
    return Image.fromarray(arr, "RGBA")


def overlay_static() -> Image.Image:
    grain = RNG.integers(0, 255, (SIZE, SIZE), dtype=np.uint8)
    # Fine scanlines
    scan = np.zeros((SIZE, SIZE), dtype=np.uint8)
    scan[::3, :] = 40
    val = np.clip(grain.astype(np.int16) * 0.85 + scan, 0, 255).astype(np.uint8)
    a = np.full((SIZE, SIZE), 70, dtype=np.uint8)
    arr = np.dstack([val, val, val, a])
    return Image.fromarray(arr, "RGBA")


def overlay_cracks() -> Image.Image:
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # A few fracture origins
    for _ in range(6):
        x, y = int(RNG.integers(80, SIZE - 80)), int(RNG.integers(80, SIZE - 80))
        branches = int(RNG.integers(5, 11))
        for b in range(branches):
            angle = (2 * np.pi * b) / branches + float(RNG.uniform(-0.3, 0.3))
            cx, cy = float(x), float(y)
            steps = int(RNG.integers(12, 30))
            for s in range(steps):
                angle += float(RNG.uniform(-0.4, 0.4))
                step = float(RNG.uniform(8, 28))
                nx, ny = cx + step * np.cos(angle), cy + step * np.sin(angle)
                col = (230, 230, 235, int(RNG.integers(140, 220)))
                d.line([(cx, cy), (nx, ny)], fill=col, width=1 if s > 4 else 2)
                cx, cy = nx, ny
                if not (0 <= cx < SIZE and 0 <= cy < SIZE):
                    break
    im = im.filter(ImageFilter.GaussianBlur(radius=0.4))
    return im


def main() -> None:
    save("overlay_blood", overlay_blood())
    save("overlay_scratches", overlay_scratches())
    save("overlay_grime", overlay_grime())
    save("overlay_vignette", overlay_vignette())
    save("overlay_static", overlay_static())
    save("overlay_cracks", overlay_cracks())


if __name__ == "__main__":
    main()
