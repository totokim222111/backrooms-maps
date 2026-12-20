# The Sixth Floor

A yellow corridor ends in the open air, because the house around it has been cut in half. Outside there is a city, and it goes on up the wall, across the ceiling and down the other side. Every wall is somebody's floor. The lift has six buttons.

| ![The end of the corridor](preview/out_of_the_corridor.jpg) | ![The road climbs the wall](preview/edge.jpg) |
| --- | --- |
| ![Looking up from the street](preview/overhead.jpg) | ![The concourse, where three people stand upright in three directions](preview/hall.jpg) |
| ![Standing on the window with the sun in it](preview/sill.jpg) | ![On the ceiling, beside the sea](preview/ceiling_sea.jpg) |
| ![The middle, where nothing falls](preview/middle.jpg) | ![The estate](preview/estate.jpg) |

These pictures are screenshots from the browser viewer.

## The place

The inside of a cube, 256 m from wall to wall. All six faces are ground with streets, houses and trees, and each has its own down. The edges are round with a radius of 20 m, so a road runs from one face to the next without a step, and gravity turns with it.

| Floor | What is there | Falls towards |
| --- | --- | --- |
| 1 | The city: the house that was cut open, a canal, the foot of the lift tower | -Y |
| 2 | The concourse | +X |
| 3 | Small houses and terraces | -X |
| 4 | A window of 180 x 136 m with a low sun in it. You can walk on it | -Z |
| 5 | An estate around a pool, opposite the window | +Z |
| 6 | The sea on the ceiling, with a causeway and houses standing in the water | +Y |

**The ring road** goes through floors 1, 2, 6 and 3 and is 990 m long. Walk straight on and you come back to where you started.

**The concourse** is a cube of 30 m on floor 2 with three floors, three galleries and three bridges, set at right angles to each other. One room, used in three directions. The stairs run at 45 degrees and belong to two directions at once: what is a tread for one is a riser for the other.

**The middle** has no gravity. Things that were lost float there.

## Files

| File | Contents |
| --- | --- |
| `sixth_floor.glb` | The whole place with materials. Every building, tree, car and lamp is its own node, copies share their mesh. 2,514 nodes, 4.8 million triangles, 104,000 without the copies (38 MB) |
| `sixth_floor_collision.glb` | Simple shapes, 60,898 triangles. The ground is merged into large faces, the stairs are smooth ramps |
| `gravity/gravity.js` | Which way is down at any point, which floor a point belongs to, height above the ground, the ring road as a curve, the rule for the concourse. Plain JavaScript without dependencies |
| `light/city.bin`, `hall.bin`, `house.bin` | Baked light as three grids of points, linear half float |
| `light/irradiance.glsl` | How to read them |
| `scene.json` | Dimensions, a starting point for each floor, the sun, the grids, 313 street lamps, the lift, named views |
| `props/` | 47 single objects as glTF: 11 blocks of flats and offices, 6 other houses, trees, street lamps, cars, boat, tram, furniture, lift cab. Most buildings, trees and cars also come as a lighter `_lod1` |
| `textures/` | 20 tiling materials (colour, ORM, normal) shared by the props |

## Gravity

```js
import { gravityAt, ring, insideHall, hallDown } from './gravity/gravity.js';
const down = gravityAt([x, y, z]);      // unit vector, or [0, 0, 0] in the middle
```

Near a face it points at the face. Near an edge it turns smoothly, because down is simply the direction away from an inner cube of 216 m. The function is three lines long and easy to rewrite for another engine.

Inside the concourse the place does not decide. Whoever comes in keeps the gravity they came with, until your game changes it to one of the other two directions (`gravity.hall.downs` in `scene.json`). In the viewer that is the G key: the wall you look at becomes the floor.

For a character controller, keep an up vector and turn it towards `-down` at a limited speed (the viewer uses 2.5 radians per second). [`viewer/sixth-floor/body.js`](../../viewer/sixth-floor/body.js) is a complete example without dependencies: a capsule that walks, jumps, drifts and flies on any side of the cube.

## Light

1. **Use the baked light.** The grids hold the light that bounces around the place: 4 m between points in the city, 0.6 m in the concourse, 0.3 m in the house. One lookup per pixel lights everything, also things you add or move. Direct sun is not in them.
2. **Add the sun.** Direction and strength are in `scene.json`. It comes in through the window on floor 4 only, so one fixed shadow map covers the whole place.
3. **Light it yourself.** `sixth_floor.glb` contains the sun as a directional light, and `scene.json` lists position, direction and reach of every street lamp.

## Materials

- `tinted` materials exist in several colours (`render_c6b48a` and so on). The exact colour of each copy is in the node's `extras.tint`, for engines that colour instances.
- Windows have the custom attribute `_ROOM` with three random numbers per window. The viewer draws a room with a lamp and curtains behind each pane from them. Without that shader they are dark glass, and `glass_lit` panes glow.
- `extras.lod1` of a mesh is the index of its lighter version. No node uses those meshes.
- Normal maps are OpenGL (green up). The models carry no tangents, engines work them out on import.

## Engine notes

- **three.js**: [`viewer/sixth-floor/main.js`](../../viewer/sixth-floor/main.js) is the whole walker. It draws every kind of object as one instanced mesh, picks the lighter version from 38 m on, and uses the shaders of the film.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies. `water-colonly` lies one metre under the water surface. The viewer puts you back on dry ground when you touch it.
- **Unity, Unreal**: use the collision file as mesh colliders, and turn equal meshes into instances. 2,391 objects are too many for single draw calls.
- Draw distance is the whole place. You can see every floor from every floor.

## What has been checked

- **Walking**: with the collision file, a run once around the ring road on six different lines. The feet never left the ground by more than the kerbs and quay walls. Standing on all six floors, in through the door of the concourse, up a shared stair, and gravity turned to all three directions.
- **Ground**: 14,734 random points compared with the street plan. No holes, nothing lower than it should be.
- **Overlaps**: no two faces of different objects share a plane, so nothing flickers. One strip of 1.7 m² under a pavement is left.
- **Speed**: the viewer needs 9 to 12 ms of graphics time per frame in 1920 x 1080 on an RTX A4000, 7 to 9 ms with `&q=low`. It lowers the resolution by itself when that is too slow.
- **Files**: the Khronos glTF validator finds no errors in the two GLB files and the props. It does warn about the missing tangents.
- **Blender 5.2**: the map and three props were loaded.
- **Source**: the steps below were run from an empty copy of `source/`, except the bake, whose results were reused.
- Godot, Unity and Unreal were not tried.

## Building it from source

Needs Blender 5.2 and Python with NumPy, SciPy and OpenCV. Run from the `source/` folder, with `blender` pointing at the program.

```
python tex.py                              # materials
python layout.py                           # where everything stands
python pack.py                             # geometry for Blender
blender -b -P bake.py                      # the three grids, on the processor
python light.py                            # cleans the grids
python game/export.py                      # map, props, textures
python game/collision.py                   # collision shapes
python game/scene.py                       # scene.json, light in glTF axes
python game/check_collision.py             # compares collision and street plan
python game/check_planes.py                # looks for faces that would flicker
python game/package.py ..                  # copies everything into this folder
```

All measures are plain numbers in `source/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
