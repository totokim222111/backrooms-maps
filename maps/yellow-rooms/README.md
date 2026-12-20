# The Yellow Rooms

Yellow wallpaper, damp carpet, ceiling tiles and the hum of the lamps, for 22 by 16 cells of 3.6 m each. Some lamps are dead. In one room stands a chair.

| ![Where you start](preview/start.jpg) | ![Room after room](preview/lamps.jpg) |
| --- | --- |
| ![A corner](preview/corner.jpg) | ![A long view](preview/far.jpg) |
| ![The chair](preview/chair.jpg) |  |

These pictures are screenshots from the browser viewer.

## The chair

The chair faces you. It does not turn while you can see it. Look away, walk round it, look back, and it faces you again. `movers` in `scene.json` lists it with the kind `watch`: turn it towards the player about the vertical axis whenever it is outside the picture, and `front` is the angle of its seat in the model.

The rooms themselves come from one random seed. Change the seed in `source/scene.py` and you get another floor of the same size. The path through the middle always stays open.

## Files

| File | Contents |
| --- | --- |
| `yellow_rooms.glb` | The map with materials. 41,966 triangles (11 MB) |
| `yellow_rooms_collision.glb` | 4 closed simple shapes, 4,788 triangles |
| `light_walls.png`, `light_level.png` | Baked light, 4096 x 4096 each, sRGB. `files.lightmaps` in `scene.json` has the multiplier and the nodes for each |
| The same names with `.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength, and `movers` |
| `props/` | Chair, with its own origin |
| `textures/` | 4 materials: `ceiling_tiles`, `damp_carpet`, `lamp_panel`, `yellow_wallpaper` |

## Objects

| Part | Objects |
| --- | --- |
| Building | `walls_shell`, `skirting_shell`, `floor_shell`, `ceiling_shell` |
| Lamps | `lamps_lamps`, `dead_lamps_small`, `lamp_frames_small` |
| Small things | `sockets_small`, `chair` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists 288 lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `yellow_rooms_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- There are two light maps, one for walls and skirting, one for floor and ceiling. `files.lightmaps` in `scene.json` says which node takes which.
- The map is 79 x 58 m and one piece. In a first person game most of it is hidden behind walls, so split the meshes by cell if you need culling.
- For a hum, use 100 Hz or 120 Hz and a little noise. The viewer makes it with the sound turned on.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: forty random walks of 15 seconds through the whole floor without leaving it, and round the chair.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- yellow-rooms spp=128 lm=1
python gamekit/package.py yellow-rooms
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
