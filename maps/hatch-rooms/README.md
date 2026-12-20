# Hatch Rooms

Square rooms with walls of glowing panels, and in the middle of every wall, the floor and the ceiling a small metal hatch. Behind each hatch is a crawl space, and behind the crawl space the next room, in another colour.

| ![Where you start](preview/amber.jpg) | ![White](preview/white.jpg) |
| --- | --- |
| ![Through an open hatch](preview/through.jpg) | ![Red](preview/red.jpg) |
| ![Green](preview/green.jpg) | ![Blue](preview/blue.jpg) |

These pictures are screenshots from the browser viewer.

## Sixteen rooms from one

Four by four rooms, 4.3 m apart. All of them use the same geometry. The map has been lit once in white, and the five colours are the same light with a tint, including the light that bounces from wall to wall. That gives five light maps of a few hundred kilobytes each.

`loop` in `scene.json` closes the square in both directions: climb on in a straight line and after four rooms you are back where you started. The outermost rooms are there twice, so you can look through an open hatch at the edge.

The hatches slide aside. Every one is a node, and `movers` says which way it goes. A hatch is 0.96 m wide and sits 1.2 m above the floor, so `passages` holds the way through as a path for the player's eyes:

```json
{ "mover": "hatch_x_0_0", "path": [[1.0, 1.6, 0], [1.6, 1.7, 0], [2.15, 1.72, 0], [2.7, 1.7, 0], [3.3, 1.6, 0]], "seconds": 4 }
```

In the viewer look at a hatch and press E. It opens, you climb through, and it shuts behind you. The hatches in the floors and ceilings stay shut. There is one layer of rooms.

## Files

| File | Contents |
| --- | --- |
| `hatch_rooms.glb` | The map with materials. 57,640 triangles, 259,776 with all the copies on the screen (5.3 MB) |
| `hatch_rooms_collision.glb` | 33 closed simple shapes, 8,160 triangles |
| `light_white.png`, `light_red.png`, `light_amber.png`, `light_green.png`, `light_blue.png` | Baked light, 2048 x 2048 each, sRGB. `files.lightmaps` in `scene.json` has the multiplier and the nodes for each |
| The same names with `.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, and `loop`, `movers`, `passages` |
| `props/` | Hatch, with its own origin |
| `textures/` | 2 materials: `light_panel`, `worn_metal` |

## Objects

| Part | Objects |
| --- | --- |
| Rooms | `room_<colour>_<x>_<y>` and `fittings_<x>_<y>` (frames, rungs and the crawl spaces) |
| Hatches | `hatch_x_<x>_<y>` to the next room in x, `hatch_y_<x>_<y>` to the next one in y |
| Copies | the ring around the square, with the endings `_c1` to `_c20` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `hatch_rooms_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- To build a larger grid, place more rooms: `scene.json` has the pitch, and any of the five light maps fits any room.
- For rooms above and below, use the hatches that are already in the floor and the ceiling, and add the passages.
- The panels are emissive. A little bloom helps.
- Two numbers decide how a colour looks: the tint of the light map and the colour of `light_panel` in that room. Change both together.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: nine hatches in a row in two directions, over the edge of the square and back, and against a shut one.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- hatch-rooms spp=128 lm=1
python gamekit/package.py hatch-rooms
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
