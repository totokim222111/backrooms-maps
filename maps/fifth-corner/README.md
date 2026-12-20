# The Fifth Corner

Four corridors around a square, four right turns, and you are back at plate 1. Except that the second corridor turns once around its own axis while you walk it, the hall folds up and comes back over your head, and past the glass time runs the other way. After that there is a fifth corner.

| ![The hall folding up](preview/hall_folding.jpg) | ![The corridor that turns](preview/twist.jpg) |
| --- | --- |
| ![Folded over your head](preview/hall_folded.jpg) | ![The revolving drum between the red and the blue half](preview/drum.jpg) |
| ![The fifth corridor](preview/fifth.jpg) | ![What is behind the opening](preview/lattice.jpg) |
| ![The same corridors halfway through the fourth dimension](preview/lattice_turning.jpg) | ![The red half of the room](preview/room_red.jpg) |

These pictures are screenshots from the browser viewer.

## How the place is built

The map file is ordinary: flat floors, straight walls, nothing bent. Everything strange is a formula that bends the picture while the physics stay flat. That keeps collision, navigation and AI simple.

| Part | What happens | How |
| --- | --- | --- |
| Corridor A (`corridor_a`) | Plates 1 and 4 hang here, so this is the first and the last side | nothing |
| Corridor B (`corridor_b`) | Turns by a full 360 degrees between z = 4.5 and 22.5 | `bendTwist` |
| Hall (`hall`) | Has no ceiling. The part south of z = 37.5 rolls up with a radius of 13 m and ends upside down, 26 m above the rest | `bendFold` |
| Room (`room`) | One half is lit red, one blue. Glass and a revolving drum between them | `drum` turns in quarter turns |
| Fifth corridor (`fifth`) | Lies 40 m above corridor A and replaces it for whoever has come north through the drum | swap of nodes and height |
| Behind the opening | Three families of endless corridors that cross without touching, on a 12 m grid | `cells.glb` and the rule in `warps.js` |
| All of that | Turns through the fourth dimension and comes back | `hyper` |

The formulas are in [`warps/warps.js`](warps/warps.js), once as GLSL for the vertices and once as JavaScript for the camera. Bend what is drawn, leave the physics flat, and put the camera where `frame()` says. The player then stands upright on the local floor everywhere, also on the ceiling.

## Files

| File | Contents |
| --- | --- |
| `fifth_corner.glb` | The map with materials, flat and at rest. 96,740 triangles (21 MB) |
| `fifth_corner_collision.glb` | 185 simple shapes, 2,412 triangles. The two leaves of the drum are separate (`drum_south`, `drum_north`) because they move |
| `cells.glb` | The 3 m pieces of the endless corridors with baked light: `open`, `half`, `shut`, `door`, `skin`, and three lighter ones for the distance (`far`, `farshut`, `tiny`) |
| `variants/corridor_b_twisted.glb` | The second corridor, already bent into plain meshes, for engines without custom vertex shaders. With collision |
| `variants/hall_folded.glb` | The same for the folded hall. With collision |
| `warps/warps.js` | All formulas, GLSL and JavaScript |
| `lightmap_corridors.png`, `lightmap_hall.png` | Baked light, 4096 x 4096, sRGB. Multiply by the `scale` in `scene.json` |
| `lightmap_corridors.exr`, `lightmap_hall.exr` | The same light, linear half float, no multiplier needed |
| `lightmaps/` | The light split by lamp colour: `yellow`, `red`, `blue` and the lamps of the fifth corridor. 2048 x 2048, linear. Their sum is the lightmap |
| `scene.json` | Dimensions, spawn point, every lamp with position and group, which node bends how, the drum, the clocks, the swap, view points |
| `props/` | Ceiling lamp, hanging lamp, drum, row of chairs, plates 1 to 5, clock, socket, breaking ceiling tile, and two 3 m corridor pieces to build with |
| `textures/` | The tiling material sets (colour, ORM, normal) |

## Objects

Every part hangs under an empty with the name of its region: `corridor_a`, `corridor_b`, `corridor_d_south`, `corridor_d_north`, `room`, `fifth`, `hall`. Move or hide a region through its empty.

- Meshes are called `<region>_<part>`: `floor`, `walls`, `ceiling`, `grid` (ceiling bars), `lamps`, `lens`, `base` (skirting), `plate`, `small` (clock, sockets), `lid` (black plates above the ceiling tiles, so that nothing shines through the joints). The hall also has `near`, `rail` and `cap`.
- `drum` has its origin on its own axis. Turn it around Y. Two openings of 76 degrees face east and west while it is shut.
- Clock hands are single nodes (`clock_a1_hour`, `clock_a1_minute`, `clock_a1_second`, and the same for `a4` and `e4`). At rotation zero they point to 12. Turn them around their own Y axis, clockwise is negative. In `props/clock.glb` the hands are separate too and turn around Z.
- Props that hang on a wall (plates, clock, socket) have their back at the origin and look along +Z, and so does the row of chairs. Floor and ceiling props have the origin on the floor or at ceiling height.
- `props/broken_tile.glb` holds eleven pieces and one animation of 2.5 seconds: the tile falls, breaks and slides apart. Played backwards it jumps up and closes the ceiling, which is what it does in this map.

## Light

1. **Use the baked light.** Large surfaces carry a second UV set (`TEXCOORD_1`). Objects whose name starts with `hall_` use `lightmap_hall`, all others `lightmap_corridors`. Small parts carry the same light per vertex in the custom attribute `_LIGHT` (linear RGB, no multiplier). Both store the brightness a pure white surface would have. In three.js set `lightMapIntensity = Math.PI * scale`.
2. **Switch lamps.** Add up the images in `lightmaps/`, each with its own strength. `_LIGHT` holds only the sum.
3. **Light it yourself.** `scene.json` lists all lamps with position, direction and group. Level 0 means the lamp is dead.

The light is baked for the flat, resting state. It travels with the bent surfaces and does not change when they meet.

Grime is drawn into the lightmaps, not into the textures, so the tiling materials stay clean.

## Engine notes

- **three.js**: see [`viewer/spaces.js`](../../viewer/spaces.js). It is the whole logic of the place in one file: warps, drum, swap, clocks, lattice and the fall. Set `frustumCulled = false` on everything that bends.
- **Other engines**: the GLSL in `warps.js` uses only plain arithmetic, so it can be copied into a Godot, Unity or Unreal vertex shader. The numbers are in glTF axes (Y up, metres). If you would rather not write a shader, use the files in `variants/`.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the meshes in the collision file as mesh colliders. Custom attributes such as `_LIGHT` may be dropped by the importer.
- For the endless corridors `cells.glb` is enough: copy the pieces with the rule `cell()`, `exists()` and `kind()` from `warps.js`.

## What has been checked

- **Browser viewer**: every view point in `scene.json`, and a walk through the whole loop with the collision file: corridor, turning corridor, hall, room, drum, fifth corridor, back south through the drum, north again, and over the edge. Walls and glass stop you.
- **Blender 5.2**: every file in `props/` and `variants/` was loaded back and rendered.
- **Source**: the steps below were run from an empty copy of `source/` at a low bake resolution.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Windows, Blender 5.2 and Python with NumPy, SciPy, OpenCV and Pillow. The plates use fonts from Windows. Run from the `source/` folder, with `BLENDER` pointing at the Blender program.

```
python tex.py                                                           # tiling materials, plates
blender -b -P build.py                                                  # the building
blender -b data/fifth.blend -P bake.py -- unwrap                        # second UV sets
blender -b data/fifth_uv.blend -P bake.py -- dirt corr 4096 48          # occlusion and grime, the same for hall
blender -b data/fifth_uv.blend -P bake.py -- dirt hall 4096 32
blender -b data/fifth_uv.blend -P bake.py -- light corr yellow 4096 80  # the lamps, about 45 minutes on 28 threads for all of them
blender -b data/fifth_uv.blend -P bake.py -- light corr mix 2048 128
blender -b data/fifth_uv.blend -P bake.py -- light hall yellow 4096 56
blender -b data/fifth_uv.blend -P bake.py -- light vert yellow 0 256
blender -b data/fifth_uv.blend -P bake.py -- light vert mix 0 256
blender -b -P cell.py && blender -b -P cell.py -- bake 512              # the pieces of the endless corridors
python game/tile.py                                                     # the breaking tile
python game/assets.py                                                   # noise removal, lightmaps, game textures
blender -b data/fifth_uv.blend -P game/export.py                        # map, variants, collision, props
blender -b data/cell.blend -P game/cells.py                             # cells.glb
python game/package.py ..                                               # scene.json and the files of this folder
```

All measures are plain numbers in `source/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
