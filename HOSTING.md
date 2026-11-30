# Hosting

Public GitHub release of the playable pack:

- **URL:** https://github.com/chunkymusk/nightfall-horror-pack/releases/download/v1.1.0/Nightfall-pack-1.1.0.zip
- **SHA-1:** `d54a485b4dbd59c6658ee90c135642d08d6d34e5`
- **Size:** 2,234,085 bytes
- **Tag:** v1.1.0 (for the Nightfall plugin 1.3.0)

`server.properties`:

```
resource-pack=https://github.com/chunkymusk/nightfall-horror-pack/releases/download/v1.1.0/Nightfall-pack-1.1.0.zip
resource-pack-sha1=d54a485b4dbd59c6658ee90c135642d08d6d34e5
require-resource-pack=false
resource-pack-prompt=Nightfall Horror Pack (optional)
```

The SHA-1 is of the release zip itself. Do not re-zip the folder or the hash will change.
`scripts/build_pack.py --zip` rebuilds the identical zip from the committed files.

Releases v1.0.0 and v1.0.1 stay published so old links keep working, but they use the earlier
namespace and do not work with Nightfall 1.3.0. Use v1.1.0.
