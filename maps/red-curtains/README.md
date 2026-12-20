# Red Curtains

Two corridors and two rooms with walls of heavy red cloth, a floor of black and cream zigzags and a black ceiling. An armchair, a lamp and a small table stand in each room. Walk out of the second room and you are in the first corridor.

| ![The first corridor](preview/corridor.jpg) | ![The room with the armchair](preview/room.jpg) |
| --- | --- |
| ![The second room, the armchair faces you](preview/second.jpg) | ![The lamp and the table](preview/lamp.jpg) |
| ![Cloth from close up](preview/curtain.jpg) |  |

These pictures are screenshots from the browser viewer.

## No way out

The map is one period of 28 m. Walk on and you come round again, 3.6 m further to the side each time. `loop` in `scene.json` holds the two edges and the shift:

```json
"loop": [{ "axis": [1, 0, 0], "min": -0.5, "max": 28.5, "shift": [28, 0, -3.6] }]
```

When the player passes `max` along `axis`, subtract `shift`. When they pass `min`, add it. `copy_1` and `copy_2` are the same meshes again at both ends, so nothing changes on the screen at that moment. They cost no file size. The two rooms differ: the armchair has its back to you in one and faces you in the other.

## Files

| File | Contents |
| --- | --- |
| `red_curtains.glb` | The map with materials. 147,586 triangles, 442,758 with all the copies on the screen (7.2 MB) |
| `red_curtains_collision.glb` | 15 closed simple shapes, 1,368 triangles |
| `lightmap.png` | Baked light, 2048 x 2048, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength, and `loop` |
| `props/` | Armchair, floor lamp, side table, with their own origin |
| `textures/` | 2 materials: `red_cloth`, `zigzag_floor` |

## Objects

| Part | Objects |
| --- | --- |
| Cloth | `curtains_small`, all curtains of one period. Both sides are modelled where you can see both |
| Floor and ceiling | `floor_shell`, `ceiling_shell` |
| Furniture | `furniture_shell`, `furniture_small`, `shades_lamps` |
| Copies | `copy_1`, `copy_2`, with the same names and the endings `_c1`, `_c2` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists eight lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `red_curtains_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- The floor is polished. The viewer draws a mirror image for the objects listed under `mirror_objects`. Without one, use screen space reflections or a probe at `probe`.
- The curtains are geometry, not a simulation. Their vertices carry `_LIGHT`, so you can push them with a vertex shader and keep the light.
- The curtain walls are plain boxes in the collision file. The gaps are 0.94 m wide.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: the whole round six times forward and once backward, with the armchair, the curtains and the gaps.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- red-curtains spp=128 lm=1
python gamekit/package.py red-curtains
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
