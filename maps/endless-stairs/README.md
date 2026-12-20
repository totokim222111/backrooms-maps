# Endless Stairs

A stone stair with torches, a red rug and pictures on both walls. There is a door at the top and a door at the bottom, and you reach neither.

| ![Up](preview/up.jpg) | ![Down](preview/down.jpg) |
| --- | --- |
| ![One of the pictures](preview/picture.jpg) | ![A torch](preview/torch.jpg) |

These pictures are screenshots from the browser viewer.

## Doors that keep their distance

The map is two flights of 14 steps, 8.96 m long and 4.48 m high. `loop` in `scene.json` takes you from the end to the start, so you climb for as long as you like and stay at the same height.

The doors are the two nodes `top_door` and `bottom_door`, and `follow` says where they may stand: at `base + n * period` for any whole number `n`. Keep each about `ahead` periods in front of (or behind) the player and move it there only while it is not on the screen. Look back once and the door is as far away as before. If you walk on with your eyes on it you get nearer, until `keep` metres are left. From there it slides along with you, and only the walls go past.

```json
"follow": [{ "node": "top_door", "base": [1.28, 0.64, 0], "period": [4.48, 2.24, 0], "ahead": 3, "keep": 9 }]
```

`viewer/parts.js` does both in a few lines.

## Files

| File | Contents |
| --- | --- |
| `endless_stairs.glb` | The map with materials. 9,720 triangles, 30,848 with all the copies on the screen (2.7 MB) |
| `endless_stairs_collision.glb` | 27 closed simple shapes, 624 triangles |
| `lightmap.png` | Baked light, 2048 x 2048, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength, and `loop`, `follow` |
| `props/` | Framed picture, torch, with their own origin |
| `textures/` | 5 materials: `coursed_stone`, `dark_wood`, `picture`, `red_rug`, `worn_step` |

## Objects

| Part | Objects |
| --- | --- |
| Stair | `steps_shell`, `rug_shell`, `trim_shell` |
| Walls and vault | `walls_shell`, `roof_shell`, `ribs_shell` |
| On the walls | `pictures_shell`, `frames_small`, `torches_small`, `flames_lamps` |
| Doors | `top_door` and `bottom_door`, one pivot each |
| Copies | `copy_1` to `copy_4`, two above and two below |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists four lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `endless_stairs_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- The steps are a ramp in the collision file, so a capsule walks them without stepping.
- The baked light holds the torches at rest. For a flicker, vary the exposure of the light a little, or add small lights at the places in `lamps`.
- The doors do not open and have no collision, because nobody gets there. Their own light is baked without the stair around them.
- The pictures are flat and have their own UVs, so you can put other pictures in.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: 72 seconds up and 48 seconds down without reaching a door, both walls, and standing still on the slope.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- endless-stairs spp=128 lm=1
python gamekit/package.py endless-stairs
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
