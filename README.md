# Nightfall Horror Pack

A Minecraft Java Edition **26.3** resource pack for atmospheric horror: original
high-resolution faces and figures, texture overlays, and a library of scare and
ambient sounds. It is designed to be served from a Paper (or similar) server as
an optional client pack.

<p align="center">
  <img src="sources/images/previews/pack_icon_preview.jpg" width="280" alt="Nightfall Horror Pack icon">
</p>

The playable pack is published as `NightfallHorror-pack.zip` on the
[Releases](https://github.com/chunkymusk/nightfall-horror-pack/releases) page,
so `server.properties` can point at a public direct-download URL.

## Features

- **Sounds** — 14 events covering ambient tension (heartbeat, breath, creak,
  drone, whisper, distant scream, footsteps, door creak, knock), factory cues
  (vent bang, warped music box, giggle), and scare stingers. Every event is
  mono 44.1 kHz Ogg Vorbis, and **none define a `subtitle`**, so on-screen
  captions will not give a scare away.
- **Faces and figures** — six original characters, each with a 1024×1024
  close-up face and a full-body figure, as flat item models for `ItemDisplay`
  jumpscares.
- **Overlays** — six original transparent 1024×1024 textures (blood, scratches,
  grime, vignette, static, cracks), also usable as item-display layers.

Asset identifiers stay under the `toejumpscare` namespace so an existing
companion plugin can keep using the same sound and item-model ids. Those
internal ids are not a display name; they are left unchanged on purpose.

## Pack format

Verified against the [Minecraft Wiki pack.mcmeta page](https://minecraft.wiki/w/Pack.mcmeta)
for the 26.3 resource pack format **97.1**:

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

Play with `/playsound toejumpscare:<key> master @s` (or from a plugin via
Adventure `Key.key("toejumpscare", "<key>")`):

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

See `CREDITS.md` for sources and licenses.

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

### Previews

Original figure sprites included in the pack:

<p align="center">
  <img src="sources/images/previews/slender_preview.jpg" width="220" alt="Faceless figure">
  <img src="sources/images/previews/granny_preview.jpg" width="220" alt="Elderly woman figure">
  <img src="sources/images/previews/freddy_preview.jpg" width="220" alt="Decayed animatronic bear">
  <img src="sources/images/previews/huggy_preview.jpg" width="220" alt="Tall blue-furred creature">
</p>

<p align="center">
  <img src="sources/images/previews/slender_face_preview.jpg" width="280" alt="Faceless close-up, used as a jumpscare sprite">
</p>

## Server install

Set these in `server.properties`. The URL and SHA-1 come from the
[latest GitHub Release](https://github.com/chunkymusk/nightfall-horror-pack/releases/latest)
and are also recorded in `HOSTING.md`:

```
resource-pack=<direct release asset URL>
resource-pack-sha1=<sha1 of NightfallHorror-pack.zip>
require-resource-pack=false
resource-pack-prompt=Nightfall Horror Pack (optional)
```

Players can decline. A companion plugin should keep vanilla fallbacks for
anyone who does not load the pack.

## License and credits

Third-party sounds are [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
Original art, synthesized sounds, models, overlays, and documentation in this
repository are also dedicated to the public domain under CC0 1.0.

See `LICENSE` and `CREDITS.md` for the full source list.
