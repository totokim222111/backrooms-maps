# Hotel Corridors

Four hotel halls around a square, with flowered paper, dark wood and a loud carpet. Two doors have the number 214. One of them can be opened. A short hall leads to a lift, and behind the lift doors there is no lift.

| ![The first hall](preview/hall.jpg) | ![Where the halls cross](preview/crossing.jpg) |
| --- | --- |
| ![The second hall](preview/side_hall.jpg) | ![The far hall](preview/far_hall.jpg) |
| ![The other 214](preview/room.jpg) | ![The lift](preview/lift.jpg) |
| ![Behind the lift](preview/behind.jpg) |  |

These pictures are screenshots from the browser viewer.

## A corridor where there is no room for one

The corridor behind the lift is 41 m long. It runs straight through the far hall and out of the building. Both cannot be there at once, and they are not: `hall_e` and `hall_c` take up the same space, and only one of them is shown and solid at a time. `zones` in `scene.json` has the boxes:

```json
"zones": [{ "enter": [...], "leave": [...], "inside": ["hall_e"], "outside": ["hall_c"], "start": false }]
```

When the player is in one of the `enter` boxes, show `inside` and hide `outside`. In one of the `leave` boxes do the opposite. Between them leave it as it is. The boxes are placed so that neither hall can be seen at the moment it changes, so a player who walks round the square finds four right angles and no gap. The collision file has the same names, so switch the bodies as well.

The green room behind the second 214 and the lift open with E in the viewer. Their doors are nodes with their own origin, listed under `movers`.

## Files

| File | Contents |
| --- | --- |
| `hotel_corridors.glb` | The map with materials. 134,876 triangles (16 MB) |
| `hotel_corridors_collision.glb` | 14 closed simple shapes, 1,140 triangles |
| `lightmap.png` | Baked light, 4096 x 4096, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength, and `movers`, `zones` |
| `props/` | Hotel door, radiator, tricycle, wall lamp, with their own origin |
| `textures/` | 9 materials: `door_wood`, `flower_wallpaper`, `green_tiles`, `hotel_carpet`, `parquet`, `plaster_ceiling`, `red_lacquer`, `trim_wood`, `trim_wood_long` |

## Objects

| Part | Objects |
| --- | --- |
| Halls | `hall_a_*` to `hall_d_*` around the square, `hall_x_*` to the lift, `hall_e_*` behind it. `_shell` is walls, floor, ceiling and wood, `_small` handles and frames, `_lamp` and `_lamps` what glows |
| Room | `green_room_shell`, `green_room_small` |
| Moving | `room_door`, `lift_door_left`, `lift_door_right` |
| Toy | `tricycle_small` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists 25 lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `hotel_corridors_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- In Unity, Unreal or Godot, put `hall_c` and `hall_e` into two sublevels or scenes and switch them with the boxes as triggers.
- The other doors are part of the halls and do not open. `props/hotel_door.glb` is one with its frame.
- The halls are 2.2 m wide and 2.7 m high.
- The lift has a dial over the door. It does not move.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: round the square, into the room, against the shut lift, through it to the end of the corridor and back, and round the square again.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- hotel-corridors spp=128 lm=1
python gamekit/package.py hotel-corridors
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
