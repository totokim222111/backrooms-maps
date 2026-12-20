# Block Mine

A tunnel dug through blocks of one metre. Torches hang on wooden frames, there is a side room with a chest and a workbench, and after a bend a long shaft runs into the dark. The last torches do not reach its end.

| ![The tunnel](preview/tunnel.jpg) | ![The side room](preview/side_room.jpg) |
| --- | --- |
| ![The bend](preview/turn.jpg) | ![The shaft](preview/shaft.jpg) |
| ![Where the light stops](preview/end.jpg) |  |

These pictures are screenshots from the browser viewer.

## Made of blocks

Everything sits on a grid of 1 m, and every kind of block has one texture of 16 x 16 pixels, drawn for this map. The textures are stored at 256 x 256 with hard edges, with a normal map that gives each pixel a little relief. Use nearest filtering for close-ups if you like it harder.

Only the faces you can see are in the model, 5,000 triangles in all, so it runs on anything. The light is baked into one light map, with the torches as the only source.

## Files

| File | Contents |
| --- | --- |
| `block_mine.glb` | The map with materials. 5,182 triangles (1.5 MB) |
| `block_mine_collision.glb` | 2 closed simple shapes, 2,316 triangles |
| `lightmap.png` | Baked light, 2048 x 2048, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength |
| `props/` | Torch, with its own origin |
| `textures/` | 14 materials: `block_bark`, `block_chest`, `block_coal`, `block_cobble`, `block_deep`, `block_dirt`, `block_gem`, `block_gravel`, `block_iron`, `block_planks`, `block_side`, `block_stone`, `block_stone2`, `block_top` |

## Objects

| Part | Objects |
| --- | --- |
| Blocks | `blocks_shell`, one material for each kind of block |
| Wood and iron | `ties_small`, `rails_small` |
| Torches | `torches_small`, `embers_lamps` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists 11 lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `block_mine_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- To let players dig, use `source/scene.py`: it fills a grid first and makes the faces from it.
- The tunnel is 3 x 3 m. Beams hang at 2 m height where the frames stand.
- The rails have no collision. The chest and the workbench do.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: from the west end to the end of the shaft and back, with the bend and both end walls.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- block-mine spp=128 lm=1
python gamekit/package.py block-mine
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
