#!/usr/bin/env python3
"""Draws every creature of the Nightfall Horror Pack as original pixel art.

Faces and figures are drawn on a 64x64 grid with a small palette and dark outlines, then scaled
up with nearest-neighbour so the pixels stay crisp. The same faces are placed on 16:9 canvases for
the full-screen finale (camera overlays). Run from the repository root:

    python3 scripts/build_art.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "assets/nightfall/textures"
PREVIEW = ROOT / "sources/previews"
G = 64          # drawing grid for faces and figures
ITEM_SCALE = 4  # 256x256 item textures

OUTLINE = (12, 8, 10, 255)
WHITE = (236, 232, 214, 255)
EYE_GLOW = (255, 250, 220, 255)
BLACK = (6, 4, 6, 255)
GUM = (120, 18, 24, 255)
MOUTH = (28, 6, 10, 255)
TOOTH = (226, 214, 170, 255)
TOOTH_SHADE = (170, 150, 104, 255)
BLOOD = (140, 10, 16, 255)
RED_EYE = (230, 30, 30, 255)


def canvas(size: int = G) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def outline(im: Image.Image, colour=OUTLINE) -> Image.Image:
    """A one-pixel dark outline around everything drawn."""
    src = im.load()
    out = im.copy()
    dst = out.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            if src[x, y][3] != 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] != 0:
                    dst[x, y] = colour
                    break
    return out


def shade(im: Image.Image, mask_colour, dark, light, seed: int) -> None:
    """Dithered shading of one flat colour: darker toward the bottom right, lighter top left."""
    rnd = random.Random(seed)
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            if px[x, y] != mask_colour:
                continue
            t = (x + y) / (w + h)
            r = rnd.random()
            if t > 0.62 and r < (t - 0.55) * 2.2:
                px[x, y] = dark
            elif t < 0.36 and r < (0.42 - t) * 1.6:
                px[x, y] = light


def teeth(d: ImageDraw.ImageDraw, x0: int, x1: int, top: int, bottom: int, n: int,
          jagged: bool = True, seed: int = 0) -> None:
    """A mouth full of pointed teeth, upper and lower rows meeting in the middle."""
    rnd = random.Random(seed)
    d.rectangle([x0, top, x1, bottom], fill=MOUTH)
    width = (x1 - x0 + 1) / n
    mid = (top + bottom) / 2
    for i in range(n):
        a = x0 + i * width
        b = a + width - 1
        c = (a + b) / 2
        up = mid - 1 + (rnd.randint(-2, 1) if jagged else 0)
        down = mid + 1 + (rnd.randint(-1, 2) if jagged else 0)
        d.polygon([(a, top), (b, top), (c, up)], fill=TOOTH)
        d.polygon([(a, bottom), (b, bottom), (c, down)], fill=TOOTH)
        d.point([(a, top), (b, bottom)], fill=TOOTH_SHADE)
    d.line([x0, top, x1, top], fill=GUM)
    d.line([x0, bottom, x1, bottom], fill=GUM)


def big_eye(d, cx, cy, rx, ry, pupil=1, colour=WHITE, iris=None, socket=(30, 20, 24, 255)):
    d.ellipse([cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2], fill=socket)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=colour)
    if iris:
        d.ellipse([cx - pupil - 1, cy - pupil - 1, cx + pupil + 1, cy + pupil + 1], fill=iris)
    d.rectangle([cx - pupil + 1, cy - pupil + 1, cx + pupil - 1, cy + pupil - 1], fill=BLACK)
    d.point([(cx - rx + 2, cy - ry + 2)], fill=(255, 255, 255, 255))


# ---------------------------------------------------------------- faces

def granny_face() -> Image.Image:
    skin, skin_d, skin_l = (178, 186, 158, 255), (128, 136, 112, 255), (204, 210, 186, 255)
    hair, hair_d = (196, 196, 204, 255), (130, 130, 140, 255)
    im, d = canvas()
    # Hair: a tight bun and wild strands.
    d.ellipse([22, 1, 42, 15], fill=hair)
    d.ellipse([8, 6, 56, 40], fill=hair)
    for x in range(8, 58, 5):
        d.line([x, 8, x - 4, 30], fill=hair_d)
    # A long, gaunt face.
    d.ellipse([12, 12, 52, 62], fill=skin)
    d.polygon([(16, 44), (48, 44), (40, 62), (24, 62)], fill=skin)
    shade(im, skin, skin_d, skin_l, 1)
    # Hollow cheeks and deep wrinkles.
    for y in (20, 23):
        d.line([20, y, 44, y], fill=skin_d)
    d.line([16, 40, 21, 52], fill=skin_d)
    d.line([48, 40, 43, 52], fill=skin_d)
    # Huge staring eyes with pinprick pupils, under cracked round spectacles.
    big_eye(d, 23, 31, 6, 6, pupil=1)
    big_eye(d, 41, 31, 6, 6, pupil=1)
    for cx in (23, 41):
        d.ellipse([cx - 9, 22, cx + 9, 40], outline=(60, 50, 40, 255))
    d.line([32, 30, 32, 31], fill=(60, 50, 40, 255))
    d.line([36, 24, 46, 36], fill=(220, 230, 235, 255))
    # A hooked nose and a grin stretched far too wide.
    d.polygon([(31, 33), (34, 33), (36, 43), (31, 43)], fill=skin_d)
    teeth(d, 18, 46, 46, 55, 9, seed=3)
    d.line([18, 50, 14, 46], fill=MOUTH)
    d.line([46, 50, 50, 46], fill=MOUTH)
    d.line([20, 56, 20, 62], fill=BLOOD)
    d.point([(21, 60)], fill=BLOOD)
    return outline(im)


def plush_face() -> Image.Image:
    fur, fur_d, fur_l = (196, 156, 64, 255), (140, 104, 36, 255), (222, 190, 104, 255)
    seam = (70, 40, 20, 255)
    im, d = canvas()
    # Floppy ears, one torn.
    d.ellipse([4, 2, 22, 26], fill=fur)
    d.polygon([(44, 4), (60, 2), (58, 24), (46, 20)], fill=fur)
    d.ellipse([7, 6, 18, 22], fill=(170, 80, 90, 255))
    # A round stuffed head.
    d.ellipse([6, 10, 58, 60], fill=fur)
    shade(im, fur, fur_d, fur_l, 2)
    # Stitched seams down the middle and across the cheek.
    for y in range(12, 30, 3):
        d.line([31, y, 33, y + 1], fill=seam)
    for x in range(40, 54, 3):
        d.line([x, 28, x + 1, 31], fill=seam)
    # One button eye hanging by a thread, one gaping hole with a glint in it.
    d.ellipse([12, 20, 26, 34], fill=(40, 30, 50, 255))
    d.point([(16, 25), (21, 25), (16, 29), (21, 29)], fill=(150, 140, 160, 255))
    d.line([40, 24, 42, 34], fill=seam)
    d.ellipse([36, 33, 48, 45], fill=(40, 30, 50, 255))
    d.point([(40, 37), (44, 37), (40, 41), (44, 41)], fill=(150, 140, 160, 255))
    d.ellipse([34, 20, 46, 30], fill=BLACK)
    d.point([(40, 25)], fill=EYE_GLOW)
    # A zipper torn open into a mouth of needles.
    teeth(d, 12, 52, 44, 56, 13, seed=5)
    for x in range(12, 53, 2):
        d.point([(x, 43), (x + 1, 57)], fill=(190, 190, 196, 255))
    d.rectangle([52, 41, 55, 46], fill=(190, 190, 196, 255))
    d.line([24, 57, 23, 62], fill=(250, 240, 230, 255))
    return outline(im)


def mascot_face() -> Image.Image:
    plastic, plastic_d, plastic_l = (88, 150, 150, 255), (54, 100, 104, 255), (130, 190, 186, 255)
    metal, metal_d = (150, 150, 160, 255), (90, 90, 100, 255)
    im, d = canvas()
    # A cheerful theatre mascot (a long-eared dog) whose shell has cracked away.
    d.polygon([(6, 4), (18, 2), (22, 26), (10, 28)], fill=plastic)
    d.polygon([(58, 4), (46, 2), (42, 26), (54, 28)], fill=plastic)
    d.ellipse([8, 10, 56, 58], fill=plastic)
    d.ellipse([18, 34, 46, 62], fill=(220, 210, 190, 255))
    shade(im, plastic, plastic_d, plastic_l, 3)
    # The broken half shows the metal skull underneath.
    d.polygon([(34, 12), (56, 18), (56, 48), (40, 44), (36, 30)], fill=metal_d)
    d.polygon([(36, 16), (52, 20), (52, 42), (40, 40)], fill=metal)
    for y in (24, 32, 38):
        d.line([38, y, 52, y], fill=metal_d)
    # One dead plastic eye, one red light in a bare socket.
    big_eye(d, 22, 28, 6, 7, pupil=2, colour=(240, 236, 220, 255), iris=(60, 60, 90, 255))
    d.ellipse([39, 22, 51, 34], fill=BLACK)
    d.ellipse([42, 25, 48, 31], fill=RED_EYE)
    d.point([(44, 27)], fill=(255, 200, 200, 255))
    # A snout and a jaw hanging open on its hinge, rows of flat steel teeth.
    d.ellipse([27, 36, 37, 42], fill=(30, 20, 20, 255))
    d.rectangle([16, 46, 48, 58], fill=MOUTH)
    for x in range(17, 48, 4):
        d.rectangle([x, 46, x + 2, 49], fill=metal)
        d.rectangle([x, 55, x + 2, 58], fill=metal)
    d.line([16, 46, 48, 46], fill=metal_d)
    d.line([30, 10, 33, 20], fill=plastic_d)
    d.line([33, 20, 30, 27], fill=plastic_d)
    return outline(im)


def faceless_face() -> Image.Image:
    skin, skin_d, skin_l = (226, 222, 214, 255), (176, 170, 160, 255), (244, 242, 236, 255)
    suit = (20, 20, 26, 255)
    im, d = canvas()
    # A tall blank head over a black collar.
    d.polygon([(4, 52), (60, 52), (64, 64), (0, 64)], fill=suit)
    d.polygon([(26, 52), (38, 52), (32, 62)], fill=(230, 230, 230, 255))
    d.polygon([(30, 54), (34, 54), (32, 62)], fill=(110, 10, 16, 255))
    d.ellipse([14, 2, 50, 56], fill=skin)
    shade(im, skin, skin_d, skin_l, 4)
    # Faint dents where eyes should be.
    d.ellipse([20, 18, 28, 24], fill=skin_d)
    d.ellipse([36, 18, 44, 24], fill=skin_d)
    # The face splits down the middle into a mouth of teeth.
    d.polygon([(32, 10), (40, 24), (42, 46), (32, 54), (22, 46), (24, 24)], fill=MOUTH)
    rnd = random.Random(9)
    for y in range(14, 52, 3):
        half = 2 + int(8 * math.sin((y - 10) / 44 * math.pi))
        d.polygon([(32 - half, y), (32 - half, y + 2), (32 - half + 3, y + 1)], fill=TOOTH)
        d.polygon([(32 + half, y + 1), (32 + half, y + 3), (32 + half - 3, y + 2)], fill=TOOTH)
    d.line([32, 4, 32, 10], fill=skin_d)
    for _ in range(6):
        x = rnd.randint(18, 46)
        d.line([x, 2 + rnd.randint(0, 6), x + rnd.randint(-3, 3), 12], fill=skin_d)
    return outline(im)


def crawler_face() -> Image.Image:
    skin, skin_d, skin_l = (150, 154, 160, 255), (96, 100, 110, 255), (186, 190, 194, 255)
    vein = (90, 60, 96, 255)
    im, d = canvas()
    # A bald, skull-tight head; the jaw hangs far too low.
    d.ellipse([10, 2, 54, 44], fill=skin)
    d.polygon([(16, 30), (48, 30), (44, 64), (20, 64)], fill=skin)
    shade(im, skin, skin_d, skin_l, 5)
    for a, b in (((14, 12), (22, 22)), ((50, 10), (44, 20)), ((30, 3), (32, 10))):
        d.line([*a, *b], fill=vein)
    # Two enormous black eyes with one pale point each.
    for cx in (22, 42):
        d.ellipse([cx - 8, 14, cx + 8, 32], fill=BLACK)
        d.point([(cx + 2, 19)], fill=EYE_GLOW)
    d.line([30, 34, 34, 34], fill=skin_d)
    # A mouth stretched down to the chin, ringed with long teeth.
    d.ellipse([22, 38, 42, 63], fill=MOUTH)
    for i in range(7):
        t = i / 6
        x = 23 + t * 18
        d.polygon([(x - 1, 39 + abs(t - 0.5) * 6), (x + 2, 39 + abs(t - 0.5) * 6),
                   (x + 0.5, 46)], fill=TOOTH)
        d.polygon([(x - 1, 62 - abs(t - 0.5) * 4), (x + 2, 62 - abs(t - 0.5) * 4),
                   (x + 0.5, 55)], fill=TOOTH)
    d.ellipse([28, 48, 36, 54], fill=(60, 8, 14, 255))
    return outline(im)


def teacher_face() -> Image.Image:
    skin, skin_d, skin_l = (226, 182, 150, 255), (180, 130, 104, 255), (242, 210, 184, 255)
    im, d = canvas()
    # A shiny bald head and a too-wide smile.
    d.ellipse([8, 4, 56, 60], fill=skin)
    shade(im, skin, skin_d, skin_l, 6)
    d.ellipse([18, 8, 30, 14], fill=skin_l)
    d.ellipse([2, 26, 12, 40], fill=skin)
    d.ellipse([52, 26, 62, 40], fill=skin)
    # Round glasses that catch the light, a vein of anger at the temple.
    for cx in (22, 42):
        d.ellipse([cx - 9, 19, cx + 9, 38], fill=(70, 30, 34, 255))
        d.ellipse([cx - 8, 20, cx + 8, 36], fill=(40, 36, 40, 255))
        d.ellipse([cx - 6, 22, cx + 6, 34], fill=WHITE)
        d.rectangle([cx - 1, 27, cx + 1, 29], fill=RED_EYE)
        d.point([(cx, 28)], fill=BLACK)
    d.line([30, 27, 34, 27], fill=(40, 36, 40, 255))
    d.line([48, 10, 52, 18], fill=(170, 40, 50, 255))
    d.line([52, 18, 49, 20], fill=(170, 40, 50, 255))
    d.line([20, 18, 28, 16], fill=(90, 60, 50, 255))
    d.line([36, 16, 44, 18], fill=(90, 60, 50, 255))
    teeth(d, 12, 52, 42, 54, 12, jagged=True, seed=7)
    d.line([12, 48, 8, 40], fill=MOUTH)
    d.line([52, 48, 56, 40], fill=MOUTH)
    d.line([18, 55, 18, 61], fill=BLOOD)
    d.line([44, 55, 45, 59], fill=BLOOD)
    return outline(im)


FACES = {
    "granny": granny_face,
    "plush": plush_face,
    "mascot": mascot_face,
    "faceless": faceless_face,
    "crawler": crawler_face,
    "teacher": teacher_face,
}

# ---------------------------------------------------------------- figures

BODY = {
    "granny": ((70, 74, 64, 255), 0.62),
    "plush": ((176, 136, 52, 255), 0.95),
    "mascot": ((70, 128, 128, 255), 0.95),
    "faceless": ((18, 18, 24, 255), 1.0),
    "crawler": ((120, 124, 132, 255), 0.6),
    "teacher": ((60, 90, 70, 255), 0.8),
}


def figure(name: str) -> Image.Image:
    """The whole creature, standing (the crawler on all fours), face shrunk onto a long body."""
    colour, width = BODY[name]
    im, d = canvas()
    face = FACES[name]().resize((20, 20), Image.NEAREST)
    cx = 32
    if name == "crawler":
        # Low on long limbs, head forward.
        d.polygon([(14, 34), (50, 34), (54, 44), (10, 44)], fill=colour)
        for x0, x1 in ((12, 4), (20, 16), (44, 48), (52, 60)):
            d.line([x0, 42, x1, 63], fill=colour, width=3)
        im.alpha_composite(face, (22, 18))
        return outline(im)
    half = int(9 * width)
    d.polygon([(cx - half, 20), (cx + half, 20), (cx + half + 3, 50), (cx - half - 3, 50)],
              fill=colour)
    arm = 3 if name != "plush" else 4
    reach = 62 if name in ("faceless", "plush") else 46
    d.line([cx - half - 1, 22, cx - half - 6, reach], fill=colour, width=arm)
    d.line([cx + half + 1, 22, cx + half + 6, reach], fill=colour, width=arm)
    d.rectangle([cx - half + 1, 50, cx - 2, 63], fill=colour)
    d.rectangle([cx + 2, 50, cx + half - 1, 63], fill=colour)
    if name == "granny":
        d.polygon([(cx - half - 4, 34), (cx + half + 4, 34), (cx + half + 6, 58),
                   (cx - half - 6, 58)], fill=(54, 50, 60, 255))
    im.alpha_composite(face, (cx - 10, 1))
    return outline(im)

# ---------------------------------------------------------------- overlays

def finale_frame(face: Image.Image, scale: int, red: bool, shift: tuple[int, int]) -> Image.Image:
    """A 16:9 camera overlay: the face at a whole-number scale on a dark vignette."""
    w, h = 512, 288
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        for x in range(w):
            dx = (x - w / 2) / (w / 2)
            dy = (y - h / 2) / (h / 2)
            r = math.sqrt(dx * dx + dy * dy)
            alpha = int(max(0.0, min(1.0, (r - 0.25) / 0.9)) * 235) + (40 if scale >= 5 else 0)
            px[x, y] = (40 if red else 0, 0, 0, min(255, alpha))
    big = face.resize((G * scale, G * scale), Image.NEAREST)
    im.alpha_composite(big, (w // 2 - big.width // 2 + shift[0],
                             h // 2 - big.height // 2 + shift[1] - (44 if scale >= 5 else 0)))
    if red:
        tint = Image.new("RGBA", (w, h), (200, 0, 0, 110))
        im.alpha_composite(tint)
    return im


def static_frame(seed: int) -> Image.Image:
    rnd = random.Random(seed)
    w, h = 256, 144
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        band = rnd.random() < 0.08
        for x in range(w):
            v = rnd.randint(0, 255) if not band else rnd.randint(180, 255)
            px[x, y] = (v, v, v, 215)
    return im


def save(im: Image.Image, path: Path, scale: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path, optimize=True)


def main() -> None:
    previews = []
    for name, draw in FACES.items():
        face = draw()
        save(face, TEX / "item" / f"{name}_face.png", ITEM_SCALE)
        save(figure(name), TEX / "item" / f"{name}.png", ITEM_SCALE)
        frames = TEX / "misc" / "jumpscare"
        save(finale_frame(face, 2, False, (0, 0)), frames / f"{name}_1.png")
        save(finale_frame(face, 4, False, (0, 0)), frames / f"{name}_2.png")
        save(finale_frame(face, 7, False, (0, 0)), frames / f"{name}_3.png")
        save(finale_frame(face, 7, True, (-8, 6)), frames / f"{name}_4.png")
        previews.append(face)
    save(static_frame(1), TEX / "misc" / "jumpscare" / "static_1.png")
    save(static_frame(2), TEX / "misc" / "jumpscare" / "static_2.png")
    save(Image.new("RGBA", (16, 16), (0, 0, 0, 255)), TEX / "misc" / "jumpscare" / "black.png")
    # Pack icon: the granny's face on black.
    icon = Image.new("RGBA", (G, G), (8, 6, 10, 255))
    icon.alpha_composite(FACES["granny"]())
    save(icon.convert("RGB"), ROOT / "pack.png", 2)
    # A contact sheet of every face and figure, for the README.
    sheet = Image.new("RGBA", (len(FACES) * 132, 264), (24, 22, 28, 255))
    for i, name in enumerate(FACES):
        sheet.alpha_composite(previews[i].resize((128, 128), Image.NEAREST), (i * 132 + 2, 2))
        sheet.alpha_composite(figure(name).resize((128, 128), Image.NEAREST), (i * 132 + 2, 134))
    save(sheet.convert("RGB"), PREVIEW / "creatures.png")
    print("art written")


if __name__ == "__main__":
    main()
