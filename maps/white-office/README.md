# White Office

A lift, a white corridor without a sign, and a large room with a green carpet and four desks in the middle. Another corridor leads on. It gets narrower as it goes, and the door at its end opens into the same room again.

| ![The first corridor](preview/corridor.jpg) | ![A corner](preview/corner.jpg) |
| --- | --- |
| ![The office](preview/office.jpg) | ![A terminal](preview/desk.jpg) |
| ![The corridor that closes in](preview/narrow.jpg) | ![The office again](preview/second_office.jpg) |

These pictures are screenshots from the browser viewer.

## Closing in

The first corridor is 1.60 m wide all the way. The second starts like that and then measures 1.56, 1.40, 1.16, 0.94 and 0.90 m at its corners, so you notice it late. The widths are `W2` in `source/scene.py`.

The screens run. `flipbook` lists twelve pictures of drifting figures for the material `screen_numbers`, at 4.8 pictures a second. One screen in the second office shows the first office from a camera in its corner.

The door to the second office opens with E in the viewer. It is the node `door_b` with its origin in the hinge.

## Files

| File | Contents |
| --- | --- |
| `white_office.glb` | The map with materials. 16,842 triangles (6.5 MB) |
| `white_office_collision.glb` | 10 closed simple shapes, 864 triangles |
| `lightmap.png` | Baked light, 4096 x 4096, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, view points, every lamp with position and strength, and `movers`, `flipbook` |
| `props/` | Office chair, terminal, with their own origin |
| `textures/` | 16 materials: `green_carpet`, `grey_vinyl`, `screen_camera`, `screen_numbers_00`, `screen_numbers_01`, `screen_numbers_02`, `screen_numbers_03`, `screen_numbers_04`, `screen_numbers_05`, `screen_numbers_06`, `screen_numbers_07`, `screen_numbers_08`, `screen_numbers_09`, `screen_numbers_10`, `screen_numbers_11`, `scuffed_wall` |

## Objects

| Part | Objects |
| --- | --- |
| Corridors | `corridor_walls_shell`, `corridor_floor_shell`, `corridor_ceiling_shell`, `corridor_skirting_shell`, `lift_shell` |
| Offices | `office_walls_shell`, `office_floor_shell`, `office_ceiling_shell`, `office_skirting_shell` |
| Doors | `door_a` (open), `door_b` (shut), `doors_shell` and `doors_small` (painted shut) |
| Furniture | `desks_shell`, `desks_small`, `terminals_small`, `screens_small`, `chairs_small` |
| Lamps | `lamps_lamps` |

Names that end in `_shell` take the light map. `_small` and `_lamps` carry their light per vertex.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for the light map. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Set the exposure.** `exposure` in `scene.json` is the one the pictures above use, with ACES tone mapping.
3. **Light it yourself.** Remove the light maps and the model works with the lights of your engine. `scene.json` lists 55 lamps with position, kind, colour and power in watts.

Dirt and wear that do not repeat are drawn into the light maps, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for light and collision, and [`viewer/parts.js`](../../viewer/parts.js) for everything that moves or repeats.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `white_office_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- The map is very bright. With automatic exposure, set limits.
- The ceiling of the offices is a grid of light panels. A plain glTF viewer shows them as emissive squares.
- The lift doors do not open.
- At its narrowest the corridor is 0.90 m wide. Use a capsule with a radius of 0.3 m or less.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk with the collision file: from the lift through both corridors, round both offices, and against the shut door.
- **glTF**: all `.glb` files pass the Khronos validator without errors.
- **Source**: the steps below were run from a fresh copy of this repository at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy and OpenCV. Run from the top folder of the repository, with `BLENDER` pointing at the Blender program. Add `dev=GPU` to bake on the graphics card.

```
blender -b --factory-startup -P gamekit/convert.py -- white-office spp=128 lm=1
python gamekit/package.py white-office
```

`source/scene.py` builds the place, `source/map.py` says what becomes of each part, and [`gamekit/`](../../gamekit/) does the rest. For a quick look use `spp=16 lm=0.25`.

## Credits

See [CREDITS.md](CREDITS.md).
