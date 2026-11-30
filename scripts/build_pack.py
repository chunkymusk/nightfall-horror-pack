#!/usr/bin/env python3
"""Writes the pack's JSON (item definitions, models, texture settings, sounds.json) and builds the
release zip with a fixed file order and timestamps, so the same files always give the same SHA-1.

    python3 scripts/build_pack.py            # JSON only
    python3 scripts/build_pack.py --zip      # JSON, then dist/Nightfall-pack-<version>.zip
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NS = ROOT / "assets/nightfall"
VERSION = "1.1.0"
CREATURES = ["granny", "plush", "mascot", "faceless", "crawler", "teacher"]
OVERLAYS = ["blood", "scratches", "grime", "vignette", "static", "cracks"]
SOUNDS = [
    "ambient.heartbeat", "ambient.breath", "ambient.creak", "ambient.drone", "ambient.whisper",
    "ambient.scream_distant", "ambient.footsteps", "ambient.door_creak", "ambient.knock",
    "ambient.door_slam", "factory.vent_bang", "factory.musicbox", "factory.giggle",
    "scare.sting", "scare.scream", "scare.chase",
]
# Sounds heard from far away in a large room carry further.
ATTENUATION = {"ambient.drone": 32, "factory.musicbox": 32, "ambient.scream_distant": 48,
               "factory.vent_bang": 24, "scare.chase": 32}


def dump(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def display(scale: float) -> dict:
    turn = {"rotation": [0, 180, 0], "translation": [0, 0, 0]}
    return {
        "fixed": {**turn, "scale": [scale, scale, scale]},
        "head": {**turn, "scale": [1.6, 1.6, 1.6]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 4, 0], "scale": [1, 1, 1]},
        "gui": {**turn, "scale": [1, 1, 1]},
    }


def sprite(name: str, folder: str) -> None:
    dump(NS / "items" / f"{name}.json",
         {"model": {"type": "minecraft:model", "model": f"nightfall:item/{name}"}})
    dump(NS / "models/item" / f"{name}.json", {
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"nightfall:{folder}/{name}"},
        "display": display(2),
    })
    dump(NS / "textures" / folder / f"{name}.png.mcmeta", {"texture": {"clamp": True}})


def main() -> None:
    for creature in CREATURES:
        sprite(creature, "item")
        sprite(f"{creature}_face", "item")
    for overlay in OVERLAYS:
        sprite(f"overlay_{overlay}", "overlay")
    sounds = {}
    for event in SOUNDS:
        entry = {"name": "nightfall:" + event.replace(".", "/", 1)}
        if event in ATTENUATION:
            entry["attenuation_distance"] = ATTENUATION[event]
        sounds[event] = {"sounds": [entry]}
        assert (NS / "sounds" / (event.replace(".", "/", 1) + ".ogg")).exists(), event
    dump(NS / "sounds.json", sounds)
    for frame in (NS / "textures/misc/jumpscare").glob("*.png"):
        dump(frame.with_suffix(".png.mcmeta"), {"texture": {"clamp": True}})
    if "--zip" in sys.argv:
        build_zip()


def build_zip() -> None:
    out = ROOT / "dist" / f"Nightfall-pack-{VERSION}.zip"
    out.parent.mkdir(exist_ok=True)
    files = [ROOT / "pack.mcmeta", ROOT / "pack.png", ROOT / "LICENSE", ROOT / "CREDITS.md"]
    files += sorted(p for p in (ROOT / "assets").rglob("*") if p.is_file()
                    and p.name != ".DS_Store")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), (2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, path.read_bytes())
    sha1 = hashlib.sha1(out.read_bytes()).hexdigest()
    print(f"{out.relative_to(ROOT)}  {out.stat().st_size} bytes  sha1 {sha1}")


if __name__ == "__main__":
    main()
