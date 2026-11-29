#!/usr/bin/env python3
"""Write pack.mcmeta, sounds.json (NO subtitles), item definitions, models, README, CREDITS."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/workspace/toehorror-pack")
NS = ROOT / "assets/toejumpscare"
ITEMS = NS / "items"
MODELS = NS / "models/item"
TEX_ITEM = NS / "textures/item"
TEX_OVER = NS / "textures/overlay"

FIGURES = [
    "granny_face", "granny",
    "huggy_face", "huggy",
    "freddy_face", "freddy",
    "slender_face", "slender",
    "crawler_face", "crawler",
    "baldi_face", "baldi",
]
OVERLAYS = [
    "overlay_blood",
    "overlay_scratches",
    "overlay_grime",
    "overlay_vignette",
    "overlay_static",
    "overlay_cracks",
]

SOUND_EVENTS = [
    ("ambient.heartbeat", "toejumpscare:ambient/heartbeat"),
    ("ambient.breath", "toejumpscare:ambient/breath"),
    ("ambient.creak", "toejumpscare:ambient/creak"),
    ("ambient.drone", "toejumpscare:ambient/drone"),
    ("ambient.whisper", "toejumpscare:ambient/whisper"),
    ("ambient.scream_distant", "toejumpscare:ambient/scream_distant"),
    ("ambient.footsteps", "toejumpscare:ambient/footsteps"),
    ("ambient.door_creak", "toejumpscare:ambient/door_creak"),
    ("ambient.knock", "toejumpscare:ambient/knock"),
    ("factory.vent_bang", "toejumpscare:factory/vent_bang"),
    ("factory.musicbox", "toejumpscare:factory/musicbox"),
    ("factory.giggle", "toejumpscare:factory/giggle"),
    ("scare.sting", "toejumpscare:scare/sting"),
    ("scare.scream", "toejumpscare:scare/scream"),
]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    print("wrote", path)


def main() -> None:
    # pack.mcmeta for Java Edition 26.3 resource pack format 97.1
    # min_format [97,1] / max_format 97 (any 97.x). No pack_format or
    # supported_formats: those are required only when supporting formats < 65.
    pack_mcmeta = {
        "pack": {
            "description": "Nightfall Horror Pack",
            "min_format": [97, 1],
            "max_format": 97,
        }
    }
    write(ROOT / "pack.mcmeta", json.dumps(pack_mcmeta, indent=2))

    # sounds.json — intentionally NO subtitle field on any event, so captions
    # cannot spoil a scare.
    sounds = {}
    for key, name in SOUND_EVENTS:
        entry = {"name": name}
        # short cues stay in memory; longer beds can still be non-streamed
        # (all are under ~15s).
        sounds[key] = {"sounds": [entry]}
    # Verify no subtitles slipped in
    dumped = json.dumps(sounds, indent=2)
    assert "subtitle" not in dumped
    write(NS / "sounds.json", dumped)

    # Item model definitions + generated flat models + clamp texture mcmeta
    for name in FIGURES + OVERLAYS:
        is_overlay = name.startswith("overlay_")
        tex_path = f"toejumpscare:overlay/{name}" if is_overlay else f"toejumpscare:item/{name}"
        model_id = f"toejumpscare:item/{name}"

        definition = {
            "model": {
                "type": "minecraft:model",
                "model": model_id,
            }
        }
        write(ITEMS / f"{name}.json", json.dumps(definition, indent=2))

        # Flat 2D sprite based on item/generated, with a larger `fixed`
        # transform so ItemDisplay (billboard + FIXED) reads clearly in front
        # of the player.
        scale = [2, 2, 2] if name.endswith("_face") else ([1.8, 1.8, 1.8] if not is_overlay else [2, 2, 2])
        model = {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": tex_path},
            "display": {
                "fixed": {
                    "rotation": [0, 180, 0],
                    "translation": [0, 0, 0],
                    "scale": scale,
                },
                "head": {
                    "rotation": [0, 180, 0],
                    "translation": [0, 0, 0],
                    "scale": [1.6, 1.6, 1.6],
                },
                "ground": {
                    "rotation": [0, 0, 0],
                    "translation": [0, 4, 0],
                    "scale": [1, 1, 1],
                },
                "gui": {
                    "rotation": [0, 180, 0],
                    "translation": [0, 0, 0],
                    "scale": [1, 1, 1],
                },
            },
        }
        write(MODELS / f"{name}.json", json.dumps(model, indent=2))

        mcmeta = {"texture": {"clamp": True}}
        tex_dir = TEX_OVER if is_overlay else TEX_ITEM
        write(tex_dir / f"{name}.png.mcmeta", json.dumps(mcmeta, indent=2))

    credits = r'''# Credits — Nightfall Horror Pack

Every sound and image in this pack is either Creative Commons Zero (CC0 / CC0 1.0)
or original work created for this pack. No ripped game assets and no private data
are included.

## Sounds

Played in game as `toejumpscare:<event>` (see `assets/toejumpscare/sounds.json`).
No sound event has a `subtitle` field, so captions will not spoil a scare.

| Event key | File | Source | License |
| --- | --- | --- | --- |
| ambient.heartbeat | sounds/ambient/heartbeat.ogg | OpenGameArt “Heartbeat sounds” by bart (`heartbeat_slow_reverb.wav`). https://opengameart.org/content/heartbeat-sounds | CC0 |
| ambient.breath | sounds/ambient/breath.ogg | Original synthesis (sox/ffmpeg / Python) for this pack | CC0 (original) |
| ambient.creak | sounds/ambient/creak.ogg | OpenGameArt “Tree Creaking” by AntumDeluge, cleaned from Department64 (`tree_creak.ogg`). https://opengameart.org/content/tree-creaking | CC0 |
| ambient.drone | sounds/ambient/drone.ogg | OpenGameArt “Ambient horror” by techiew (`ambient_horror.ogg`). https://opengameart.org/content/ambient-horror | CC0 |
| ambient.whisper | sounds/ambient/whisper.ogg | Original synthesis for this pack (airy unintelligible whisper texture; no spoken words) | CC0 (original) |
| ambient.scream_distant | sounds/ambient/scream_distant.ogg | Same recording as scare.scream (Vinrax), processed with low-pass and echo to sit in the distance | CC0 |
| ambient.footsteps | sounds/ambient/footsteps.ogg | Original synthesis for this pack (slow wooden-board footsteps) | CC0 (original) |
| ambient.door_creak | sounds/ambient/door_creak.ogg | OpenGameArt “Creaky Door Hinge Spooky” (`creaky_door_hinge.wav`). https://opengameart.org/content/creaky-door-hinge-spooky | CC0 |
| ambient.knock | sounds/ambient/knock.ogg | Original synthesis for this pack (urgent door knocks) | CC0 (original) |
| factory.vent_bang | sounds/factory/vent_bang.ogg | Original synthesis for this pack (metallic vent impact) | CC0 (original) |
| factory.musicbox | sounds/factory/musicbox.ogg | Original synthesis for this pack (warped music-box motif, not a copyrighted tune) | CC0 (original) |
| factory.giggle | sounds/factory/giggle.ogg | Original synthesis for this pack (creature giggle, not a recording of a person) | CC0 (original) |
| scare.sting | sounds/scare/sting.ogg | Original synthesis for this pack (dissonant jumpscare stinger) | CC0 (original) |
| scare.scream | sounds/scare/scream.ogg | OpenGameArt “Horror scream1” by Vinrax (`scream_horror1.mp3`). https://opengameart.org/content/horror-scream1 | CC0 |

All OpenGameArt files above were downloaded from the official `opengameart.org/sites/default/files/` URLs. They were converted to mono 44.1 kHz Ogg Vorbis and loudness-normalized for Minecraft; the musical or recorded content was not replaced.

## Visuals

All character art and the pack icon are original images created for this pack.
They are original designs (not rips or traces of copyrighted game assets).
Green-screen backgrounds were keyed out to transparent PNGs. Faces are 1024×1024.

| Item model id | Texture | Description |
| --- | --- | --- |
| toejumpscare:granny_face | textures/item/granny_face.png | Close-up face, original gaunt elderly woman |
| toejumpscare:granny | textures/item/granny.png | Full-body figure of the same character |
| toejumpscare:huggy_face | textures/item/huggy_face.png | Close-up face, original tall blue-furred creature |
| toejumpscare:huggy | textures/item/huggy.png | Full-body figure of the same character |
| toejumpscare:freddy_face | textures/item/freddy_face.png | Close-up face, original decayed animatronic bear |
| toejumpscare:freddy | textures/item/freddy.png | Full-body figure of the same character |
| toejumpscare:slender_face | textures/item/slender_face.png | Close-up, original faceless figure |
| toejumpscare:slender | textures/item/slender.png | Full-body figure of the same character |
| toejumpscare:crawler_face | textures/item/crawler_face.png | Close-up face, original pale long-limbed figure |
| toejumpscare:crawler | textures/item/crawler.png | Full-body figure of the same character |
| toejumpscare:baldi_face | textures/item/baldi_face.png | Close-up face, original unsettling bald teacher |
| toejumpscare:baldi | textures/item/baldi.png | Full-body figure of the same character |

Texture overlays (original procedural art, transparent 1024×1024 PNGs), also
available as flat item models for ItemDisplay layering:

| Item model id | Texture |
| --- | --- |
| toejumpscare:overlay_blood | textures/overlay/overlay_blood.png |
| toejumpscare:overlay_scratches | textures/overlay/overlay_scratches.png |
| toejumpscare:overlay_grime | textures/overlay/overlay_grime.png |
| toejumpscare:overlay_vignette | textures/overlay/overlay_vignette.png |
| toejumpscare:overlay_static | textures/overlay/overlay_static.png |
| toejumpscare:overlay_cracks | textures/overlay/overlay_cracks.png |

`pack.png` is an original dark close-up icon created for this pack.

## License of this pack

- Third-party sounds remain CC0, as declared by their authors on OpenGameArt.
- Original sounds, character art, overlays, models and documentation in this
  repository are dedicated to the public domain under CC0 1.0
  (https://creativecommons.org/publicdomain/zero/1.0/).
'''
    write(ROOT / "CREDITS.md", credits)

    readme = r'''# Nightfall Horror Pack

A Minecraft Java Edition **26.3** resource pack that adds horror sound events and original 2D jumpscare
sprites (plus texture overlays). Asset ids remain under the `toejumpscare` namespace for plugin compatibility.

The playable pack is `NightfallHorror-pack.zip`, published as a GitHub Release asset
so `server.properties` can point at a public direct-download URL.

## Pack format

Verified against the [Minecraft Wiki pack.mcmeta page](https://minecraft.wiki/w/Pack.mcmeta)
and the 26.3 resource pack format **97.1**:

```json
{
  "pack": {
    "description": "Nightfall Horror Pack",
    "min_format": [97, 1],
    "max_format": 97
  }
}
```

`max_format: 97` means any 97.x minor version. `pack_format` and
`supported_formats` are omitted because this pack does not support formats
below 65.

## Contents

### Sounds

Play with `/playsound toejumpscare:<key> master @s` (or from the plugin via
Adventure `Key.key("toejumpscare", "<key>")`). **No event has a `subtitle`**,
so on-screen captions will not give a scare away.

- `toejumpscare:ambient.heartbeat`
- `toejumpscare:ambient.breath`
- `toejumpscare:ambient.creak`
- `toejumpscare:ambient.drone`
- `toejumpscare:ambient.whisper`
- `toejumpscare:ambient.scream_distant`
- `toejumpscare:ambient.footsteps`
- `toejumpscare:ambient.door_creak`
- `toejumpscare:ambient.knock`
- `toejumpscare:factory.vent_bang`
- `toejumpscare:factory.musicbox`
- `toejumpscare:factory.giggle`
- `toejumpscare:scare.sting`
- `toejumpscare:scare.scream`

Files are mono 44.1 kHz Ogg Vorbis. See `CREDITS.md` for sources and licenses.

### Item models

Each id is an item model definition at `assets/toejumpscare/items/<id>.json`
pointing at a generated flat sprite in `models/item/`. Give paper (or any item)
the component:

```
/give @s minecraft:paper[minecraft:item_model="toejumpscare:granny_face"]
```

For a jumpscare, spawn an `ItemDisplay`, set the stack's `item_model` to one of
the `_face` ids, use `ItemDisplayTransform.FIXED`, and enable billboard so the
sprite faces the target.

Face and figure ids:

- `toejumpscare:granny_face` / `toejumpscare:granny`
- `toejumpscare:huggy_face` / `toejumpscare:huggy`
- `toejumpscare:freddy_face` / `toejumpscare:freddy`
- `toejumpscare:slender_face` / `toejumpscare:slender`
- `toejumpscare:crawler_face` / `toejumpscare:crawler`
- `toejumpscare:baldi_face` / `toejumpscare:baldi`

Overlay ids (transparent texture overlays, also usable as ItemDisplay layers):

- `toejumpscare:overlay_blood`
- `toejumpscare:overlay_scratches`
- `toejumpscare:overlay_grime`
- `toejumpscare:overlay_vignette`
- `toejumpscare:overlay_static`
- `toejumpscare:overlay_cracks`

## Server install

Set these in `server.properties` (SHA-1 and URL come from the GitHub Release):

```
resource-pack=<direct release asset URL>
resource-pack-sha1=<sha1 of NightfallHorror-pack.zip>
require-resource-pack=false
resource-pack-prompt=Nightfall Horror Pack (optional)
```

Players can decline. The plugin should keep its vanilla fallbacks for anyone
who does not load the pack.

## License

See `CREDITS.md`. Third-party sounds are CC0. Original art and synthesized
sounds in this pack are also CC0.
'''
    write(ROOT / "README.md", readme)

    gitignore = "\n".join([
        "*.zip",
        "NightfallHorror-pack.zip",
        ".DS_Store",
        "sources/images/previews/",
        "",
    ])
    write(ROOT / ".gitignore", gitignore)


if __name__ == "__main__":
    main()
