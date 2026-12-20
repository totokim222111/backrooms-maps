# The Grand Atrium

A carpeted hotel lobby with two galleries around it and a skylight that shows a dark room. In the middle of the floor stands an architectural model of the same building at 1:24. It has a model in it.

| ![Over the parapet](preview/overlook.jpg) | ![The model with its lid open](preview/model_open.jpg) |
| --- | --- |
| ![Lobby](preview/lobby.jpg) | ![Sunken lounge](preview/lounge.jpg) |
| ![Corridor](preview/corridor.jpg) | ![The skylight](preview/skylight.jpg) |

These pictures are screenshots from the browser viewer.

## The building contains itself

A point `p` of the building sits at `origin + p / 24` inside the model, with `origin = (0, 0.6, 0)`. That makes the whole thing self-similar around one fixed point, `(0, 0.62609, 0)`.

- `atrium.glb` already holds one smaller copy, the node `model_interior`. It shares all meshes with the building, so it costs no file size. Delete the node if you do not need it.
- For the room above the skylight, add the map once more at 24 times the size around the fixed point. `scene.json` has both numbers under `nested`. The viewer does this, so you can look up and see the lobby you are standing in from inside its model case.
- The model case is closed by its own lid, and that lid is the skylight of the smaller copy. Turn the node `lid` around its own x axis by up to -0.45 rad and the skylight opens along the north edge. Do the same to `interior_lid` and both open together. In the viewer, press L.

## Files

| File | Contents |
| --- | --- |
| `atrium.glb` | The map with materials. 272,514 triangles, drawn twice because of the small copy (59 MB) |
| `atrium_collision.glb` | 60 simple shapes, 2,708 triangles: floors, parapets, stair, sunken lounge, furniture, walls |
| `lightmap.png` | Baked light, 4096 x 4096, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `lightmaps/` | The same light split into four lamp groups: `sky`, `galleries`, `lobby`, `globes`. 2048 x 2048, linear. Their sum is the lightmap |
| `scene.json` | Dimensions, spawn point, every lamp with position and group, lid, nesting, view points |
| `props/` | Planter, sofa ring, coffee table, front desk, globe lamps, model case, skylight, wall lamp |
| `textures/` | 18 material sets (colour, ORM, normal) |

## Objects

| Part | Objects |
| --- | --- |
| Lobby | `lobby_floor`, `lobby_walls`, `lobby_columns`, `lobby_mural`, `lobby_planters`, `lobby_plants`, `lobby_hoods` (telephones), `lobby_small` |
| Galleries | `gallery1_*` and `gallery2_*`: `floor`, `soffit`, `band` (parapet), `walls` (with doors), `columns`, `plants`, `fx` (brass rail), `small` (lamps, number plates) |
| Corridor | `corridor_shell`, `corridor_walls`, `corridor_small` |
| Stair | `stair_steps`, `stair_cheeks`, `stair_fx` |
| Lounge | `lounge_shell`, `lounge_sofa`, `lounge_table`, `lounge_small` |
| Front desk | `desk_body`, `desk_rack`, `desk_small` |
| Model | `model_plinth`, `model_model`, `model_small` (plaque and card), `model_interior` |
| Doors | `door_sills` (the door leaves are part of the wall objects and do not open) |
| Roof | `roof_ceiling`, and under the pivot `lid`: `lid_frame`, `lid_glass`, `lid_globes` |

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`) for `lightmap.png`. Plants, small parts and lamps carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * lightmap_scale`.
2. **Switch lamps.** Add up the four images in `lightmaps/`, each with its own strength, and scale the emission of the materials listed under `lamp_materials` in `scene.json` to match. `_LIGHT` holds only the sum.
3. **Light it yourself.** `scene.json` lists all lamps with position, kind, group and level. Level 0 means the lamp is dead.

Grime is drawn into the lightmaps, not into the textures, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for lightmap, floor reflections, collision, the larger copy and the lid.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `atrium_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- The stair is a ramp in the collision file, so a capsule walks it without stepping. A column stands in front of the upper landing. The gap beside it is 0.66 m wide.
- The upper gallery has no stair. Its floor and parapet have collision, so you can place a player there.
- `gallery1_*` is the lower gallery at 3.9 m, `gallery2_*` the upper one at 7.5 m.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, the lid, and a walk with the collision file: corridor, all the way round the lower gallery, down the stair, into the lounge and out again, desk, all sides of the lobby. Walls, parapet, model, sofa and desk stop you.
- **Blender 5.2**: every file in `props/` was loaded back and rendered.
- **Source**: the steps below were run from an empty copy of `source/` at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Windows, Blender 5.2 and Python with NumPy, SciPy, OpenCV and Pillow. The sign artwork uses fonts from Windows. Run from the `source/` folder, with `BLENDER` pointing at the Blender program.

```
python tex.py && python art.py                                          # tiling materials, signs, mural
blender -b --factory-startup -P build.py                                # the building
blender -b data/atrium.blend -P bake.py -- unwrap                       # second UV set
blender -b data/atrium_uv.blend -P bake.py -- dirt 4096 64              # occlusion and grime
blender -b data/atrium_uv.blend -P bake.py -- light 4096 96             # one lightmap per lamp group, about half an hour on 28 threads
python game/assets.py                                                   # noise removal, lightmaps, game textures
blender -b data/atrium_uv.blend -P game/export.py                       # map, collision, props
python game/package.py ..                                               # scene.json and the files of this folder
```

All measures are plain numbers in `source/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
