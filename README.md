# ToeHorror pack

A Minecraft Java Edition **26.3** resource pack for the ToeJumpscare plugin on the
private ToeHUB server. It adds horror sound events and original 2D jumpscare
sprites (plus texture overlays) under the `toejumpscare` namespace.

The playable pack is `ToeHorror-pack.zip`, published as a GitHub Release asset
so `server.properties` can point at a public direct-download URL.

## Pack format

Verified against the [Minecraft Wiki pack.mcmeta page](https://minecraft.wiki/w/Pack.mcmeta)
and the 26.3 resource pack format **97.1**:

```json
{
  "pack": {
    "description": "ToeHUB horror pack",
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
resource-pack-sha1=<sha1 of ToeHorror-pack.zip>
require-resource-pack=false
resource-pack-prompt=ToeHUB horror pack (optional, used by jumpscares)
```

Players can decline. The plugin should keep its vanilla fallbacks for anyone
who does not load the pack.

## License

See `CREDITS.md`. Third-party sounds are CC0. Original art and synthesized
sounds in this pack are also CC0.
