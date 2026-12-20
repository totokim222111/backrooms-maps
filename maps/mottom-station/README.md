# MOTTOM station

An empty metro station with two platforms. The far platform is an exact mirror image of the near one, down to the litter and the lettering on the signs. There is one passage on each side and no way out.

| ![Passage](preview/passage.jpg) | ![Platform](preview/wall.jpg) |
| --- | --- |
| ![Vending machine](preview/vending.jpg) | ![Across the tracks](preview/far.jpg) |
| ![Train arriving](preview/train.jpg) | ![Platform, looking along the tracks](preview/platform.jpg) |

These pictures are screenshots from the browser viewer.

## Files

| File | Contents |
| --- | --- |
| `station.glb` | The whole map with materials. 751,186 triangles, half of them for each platform (65 MB) |
| `station_collision.glb` | 50 simple closed or flat shapes for physics |
| `lightmap.png` | Baked light, 4096 x 2048, sRGB. Multiply by `lightmap_scale` from `scene.json` |
| `lightmap.exr` | The same light, linear half float, no multiplier needed |
| `scene.json` | Dimensions, spawn point, lamp rows, train path, view points |
| `props/` | Bench, vending machine, clock, lamp, sign, three posters, exit sign, hose cabinet, signal, train cab car, train car |
| `textures/` | 28 material sets (colour, ORM, normal) and the pictures for posters, signs and dials |

## How the scene is built

```
MOTTOM_station
  near      everything on the x > 0 side
  far       the same meshes again, parent scaled by x = -1
```

Both halves share their mesh data, so an edit to a `near` mesh shows up on the other side too. To break the mirror, make the object's mesh unique first.

| Part | Objects |
| --- | --- |
| Walls | `vault_tiles` (one quad per glazed tile, broken tiles really missing), `wall_mortar`, `end_tiles_*`, `endwall_*` (portals and tunnels), `skirting` |
| Platform | `platform` (edge stones, side, cables), `platform_floor`, `tactile_strip`, `platform_water` (transparent layer with puddles, damp and cracks) |
| Track | `track` (rails, sleepers, current rail), `ballast`, `ballast_tunnel_*` |
| Passage | `passage`, `passage_tiles`, `passage_floor`, `passage_fit` (lamps, handrails) |
| Lamps | `lamp_00` to `lamp_17` are the glowing tubes, one object per lamp, so each can be switched off alone. 11 and 14 are dead. `lamp_fixtures` holds the housings |
| Clock | `clock`, and `clock_hour_*`, `clock_minute_*`, `clock_second_*` with their pivots at the centre |
| Props | `bench_*`, `vending_machine`, `sign_*`, `poster_*`, `metal_trash_can`, `vintage_suitcase`, `trashbag`, `wetfloorsign`, `plastic_broom`, `security_camera`, `utility_box`, `hose_cabinet`, `exit_sign`, `signal`, `litter` |

## Light

The map works in three ways. Pick one.

1. **Use the baked light.** Large surfaces (`vault_tiles`, `wall_mortar`, `end_tiles_*`, `platform_floor`, `platform_water`, `tactile_strip`, `ballast`, `passage_tiles`, `passage_floor`) carry a second UV set (`TEXCOORD_1`) for `lightmap.png`. All other meshes carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier).
   Both store the brightness a pure white surface would have. Multiply by the base colour and you have the diffuse part. In three.js set `lightMapIntensity = Math.PI * lightmap_scale`.
2. **Light it yourself.** Ignore both and place your own lights. `scene.json` gives the lamp rows: lamps sit at x = ±4.85, y = 3.12, every 3.1 m along z from z = -1.55.
3. **Bake again in your engine** with the second UV set or your engine's own unwrap.

The baked light shows every lamp on except the dead ones.

## Engine notes

- **three.js**: see [`viewer/viewer.js`](../../viewer/viewer.js) for lightmap, puddle reflections, collision and the train.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in `station_collision.glb` as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer, in which case use option 2 or 3 above.
- The far half uses a negative scale. If your engine dislikes that, apply the transform on import.

## What has been checked

- Every GLB opens in glTF-Transform, with no broken vertex values.
- The map runs in the three.js 0.180 viewer in Chrome. A scripted walk covered the passages, walls, benches, the vending machine, the platform edge, the tracks and the tunnel. Nothing let the player fall out of the map.
- Godot, Unity and Unreal have not been tried yet. The notes above describe how the files are built. Frame rates have not been measured.

## Train

The front of `props/train_cab.glb` is at its origin and looks towards +z. The car body runs back along -z. To put a train together, place the cab and then one `props/train_car.glb` every 15 m behind it, all on x = 1.7 and y = 0, and move the group along +z. `scene.json` has these numbers under `train`.

## Building it from source

Needs Blender 5.2 and Python with NumPy, OpenCV and Pillow. The poster and sign artwork uses fonts from Windows. Run from the `source/` folder, with `BLENDER` pointing at the Blender program.

```
python tools/assets.py fetch                                   # CC0 scans from Poly Haven, 607 MB
python -m st.art && python -m st.art2 && python -m st.maps     # posters, signs, weathering maps
blender -b --factory-startup -P game/bake_materials.py         # tiling PBR sets
python game/prep_images.py
blender -b --factory-startup -P game/build_map.py -- light     # assemble and bake light
python game/lightmap.py
blender -b --factory-startup -P game/build_map.py -- reuse export
python game/package.py ..
```

Station length, platform edge, lamp spacing, poster and leak positions are plain numbers in `source/st/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
