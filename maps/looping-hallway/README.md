# Looping Hallway

A narrow hallway in an old house. It turns a corner and ends at a door, and behind the door is the same hallway. The second time the pictures hang crooked and the bathroom door is ajar. The third time the lamps are red.

| ![The hallway as it was](preview/corridor.jpg) | ![The corner with the radio and the clock](preview/corner.jpg) |
| --- | --- |
| ![Past the corner](preview/second_leg.jpg) | ![The third time](preview/red.jpg) |
| ![The bathroom](preview/bathroom.jpg) |  |

These pictures are screenshots from the browser viewer.

## The same place, three times

One pass is 8.2 m by 3.6 m. The map holds three of them in a row with differences between them, and `loop` in `scene.json` brings you from the third back to the first. The clock on the table shows 23:59 in each.

The doors swing open when you press E in the viewer. Every door is a node with its origin in the hinge, and `movers` has the angle, the time it takes and where the player has to stand. The same door exists again in the copies at both ends, with the ending `_c1` or `_c2`. Turn all of them together.

```json
"door_0": { "kind": "turn", "open": 1.72, "seconds": 1.3, "pivot": [8.15, 0, -4.05], "at": [8.15, 1.1, -3.6] }
```

## Files

| File | Contents |
| --- | --- |
| `looping_hallway.glb` | The map with materials. 26,800 triangles, 80,400 with all the copies on the screen (3.6 MB) |
| `looping_hallway_collision.glb` | 36 closed simple shapes, 3,348 triangles |
| `lightmap.png` | Baked light, 2048 x 2048, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength, and `loop`, `movers` |
| `props/` | Console with radio, framed photograph, hanging lamp, panel door, wash basin, with their own origin |
| `textures/` | 5 materials: `dark_planks`, `old_paint`, `old_photograph`, `stained_ceiling`, `striped_wallpaper` |

## Objects

| Part | Objects |
| --- | --- |
| Shell | `walls_shell`, `floor_shell`, `ceiling_shell`, `trim_shell`, `bathroom_shell` |
| Doors | `door_0`, `door_1`, `door_2` between the passes, `bathroom_door_0` to `bathroom_door_2` |
| Things | `photographs_shell`, `picture_frames_small`, `console_small`, `clock_lamp`, `lamps_small`, `bulbs_lamps`, `bathroom_lights_lamps` |
| Copies | `copy_1`, `copy_2` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists 12 lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `looping_hallway_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- The differences between the passes are in the meshes and in the baked light. For a game where the hallway changes while you walk, keep one pass and swap the objects behind the player.
- The light of the closed doors is baked with the doors shut, the red lamps included.
- The photographs are flat and have their own UVs.
- The hallway is 1.36 m wide. Use a capsule with a radius of 0.3 m or less.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: seven passes in a row with every door first shut and then open, and into a bathroom.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- looping-hallway spp=128 lm=1
python gamekit/package.py looping-hallway
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
