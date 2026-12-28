# The Hollow Earth

A quiet street at blue hour. The road ahead climbs, goes over the sky and comes back behind you, with all its houses and lit windows. The sky is a ball of office ceiling tiles. Inside the ball is a pool hall with a sea all the way round, and its sun is a ball of glass bricks. Inside that is Level 0, rolled up into a drum, and in the middle of Level 0 floats a school globe. It has a hole at the north pole. Look in: a quiet street at blue hour.

[Watch the 8 minute ride on MUSE MODE](https://www.youtube.com/watch?v=Ts1CmhlR_VE)

| ![The street climbs over the sky](preview/street.jpg) | ![The town from its north opening, with the ball of ceiling tiles in the middle](preview/opening.jpg) |
| --- | --- |
| ![The yellow room on its way up](preview/room.jpg) | ![The sea goes round the pool hall](preview/sea.jpg) |
| ![The town passes below the glass floor](preview/glass.jpg) | ![The globe in Level 0 with the town inside](preview/globe.jpg) |

These pictures are screenshots from the browser viewer.

## The place

Three hollow shells, one inside the other. Each of them turns, and you stand on the inside, pressed outward. The axis of each shell is at a right angle to the axis of the one around it, so the poles of a ball hang over the ground of the next shell.

| Shell | Ground | One turn takes | What is there |
| --- | --- | --- | --- |
| `town` | radius 200 m, 412 m from opening to opening | stands still here, everything else turns against it | 12 pieces of a suburb, 30 degrees each, and nine terraces on both sides up to the openings. 2,440 trees and 709 bushes |
| `pool` | radius 55 m, water at 52.3 m, deck at 51.7 m | 26.4 s | 8 pieces of 45 degrees, galleries up to the poles, a diving tower of 27 m with a winding stair, a glass floor over the town |
| `level0` | radius 14.2 m, 20 m wide | 13.2 s | yellow wallpaper, carpet, desks, lamps, an open ceiling |
| `globe` | radius 0.25 m, 900 times smaller | 40 s | the town again |

**Ways between them.** A yellow room stands in the street. It goes up on four cables to the ball of ceiling tiles, where one tile is missing. From the pool hall one floats from the diving tower through the end of the glass-brick ball. The globe leads back to the town.

**Somebody else** is always exactly on the other side, wherever you stand.

## Files

| File | Contents |
| --- | --- |
| `town_cell_0.glb`, `_1`, `_2` | Three kinds of street pieces with houses, 93,358 to 106,028 triangles each. Piece 0 stands once, 1 and 2 take turns |
| `terraces_0.glb`, `_1` | Two kinds of terraces, north and south side in one mesh, 364,830 and 366,558 triangles |
| `town_far.glb` | The same five pieces for the distance, 333,928 triangles together |
| `pool_cell_0.glb`, `_1`, `_2` | The pool hall, 62,214 to 69,236 triangles. Piece 0 has the diving tower and the glass floor |
| `level0_drum.glb` | Level 0 in one piece, 129,930 triangles |
| `ball_ceiling.glb`, `ball_glass_bricks.glb` | What one sees of the pool hall and of Level 0 from outside, with their openings |
| `yellow_room.glb` | The room that goes up |
| `props.glb` | Globe, visitor (standing and eight positions of a step), red car, desk, chair, screen, phone, papers, mug, clock, sprinkler, ball, cable, torch |
| `plants.glb`, `plants.json` | Four trees and three bushes, each in three versions (15,000, 3,500 and 530 triangles for a tree), and the 3,149 places where they stand, with their light |
| `hollow_earth_collision.glb` | Simple shapes for walking, 117,140 triangles for all kinds of pieces |
| `textures/` | 35 pictures |
| `scene.json` | The shells with their pieces, turns and speeds, the globe, the room, the car, 76 things and where they stand, starting points, all materials |

The files hold every piece once. Put together from `scene.json`, the town alone is 5.6 million triangles, or 1.9 million with the simple pieces. Water is not in the files: it is an open drum of radius 52.3 m between -16.5 and 16.5 m.

## Putting it together

Every shell has its own frame. It turns about its own **Y axis**, and the ground is the inside of a drum round that axis. A place is an angle, a height along the axis and a distance from it: `x = r cos(a)`, `y = along`, `z = -r sin(a)`. Up is the direction to the axis.

```js
// pieces of one shell: turn each of them about Y
for (const c of scene.shells.town.cells) add(c.file, c.mesh, rotationY(c.turn * Math.PI / 180));
// shells in shells, t in seconds
const inside = (shell, t) => quaternion(shell.quaternion).multiply(rotationY(shell.speed * t));
pool.quaternion   = inside(scene.shells.pool, t);        // in the frame of the town
level0.quaternion = inside(scene.shells.level0, t);      // in the frame of the pool hall
globe.quaternion  = inside(scene.globe, t);              // in the frame of Level 0
```

All three shells have the same centre, so there are no offsets. Draw everything in the frame of the town and let the balls turn in it. When the visitor goes through an opening, take position, speed and direction over into the frame of the new shell.

## Gravity

There is none. The ground turns and carries you along, and that feels like a weight of `9.8 * r / R`, away from the axis. `R` is the radius of the ground: 200, 55 or 14.2 m. On the street you weigh what you are used to. On the diving tower it is less than half, at the axis nothing.

```js
const r = Math.hypot(p.x, p.z), down = [p.x / r, 0, p.z / r], g = 9.8 * r / R;
```

The viewer leaves out the sideways force on things that move in a turning shell. In Level 0 it would be strong. It also lets you push yourself through the air where you weigh little, otherwise nobody would ever get from the tower to the glass-brick ball. When the ground stops (key G), nobody weighs anything.

## The globe

The globe is the outside of the town. A point `p` in the frame of the globe and the point `p * 900` in the frame of the town are the same place, so an eye in front of the globe at `p` sees the town from `p * 900`. Draw that into a texture and put it on the hole, pixel for pixel. From inside the town it works the other way round: the openings show Level 0 from `p / 900`. Nothing has to be loaded, it is the same town.

## Light

The light is baked into the corners of the meshes, in two parts that a game can switch separately. Both are stored as a square root: `light = value * value * scale`, and the scales are in `scene.json` under `light.scale`.

1. `_LIGHT` is the light of the ball in the middle, with its reflections. In Level 0 it is the light of the ceiling lamps.
2. `_GLOW` is the light of street lamps, porches, windows and pool lamps.

The middle lamp is a ball, so the light stays right while the shells turn. Plants have four values each in `plants.json` (ball and lamps, from above and from below), the things in `scene.json` have one. The yellow room moves: its own lamps are calculated, the daylight on it is only estimated.

Colours are in `COLOR_0`. Some materials are brighter than white there, `tint` in `scene.json` has the factor. The pictures behind the windows are plain pictures in the files. Only the viewer gives them depth.

## Engine notes

- **three.js**: [`viewer/hollow-earth/`](../../viewer/hollow-earth/) is the whole walker, with haze, sea, globe and gravity. It draws equal pieces as instances, uses the detailed pieces only near the visitor, and splits the terraces into a north and a south half when it loads them.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies. Put one `StaticBody3D` or `AnimatableBody3D` for each piece round the axis. Set the gravity of the default area to zero and push bodies away from the axis yourself.
- **Unity, Unreal**: use the collision file as mesh colliders and place equal pieces and plants as instances. Both import the extra light attributes only with a small import script.
- **Blender**: import the files, then turn copies of the pieces about Z (Blender turns Y up into Z up).
- Handrails, ladders, lamp posts and thin poles have no collision shape. Trees do not have one either: use the trunk as a cylinder of 0.24 m times the size in `plants.json`.
- Without a shader of your own use the materials as they are and put a point light in the middle of each shell.

## What has been checked

- **Walking**, with simulated keys in the viewer: once round the town (1,257 m), once round the pool hall and once round Level 0. From both openings down the terraces to the street. Across the water and out on the other side, over the glass floor, up all 111 steps of the diving tower.
- **Passages**: up with the yellow room and through the missing tile into the pool hall, from the tower into Level 0, into the globe and down to the town, out of the opening and back into Level 0.
- **At random**: 19 minutes of walking, running and jumping in random directions from six places. Nobody fell through the ground.
- **Files**: the Khronos glTF validator finds no errors in the 16 GLB files. It warns that the normal maps come without tangents, which every engine makes by itself.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV, Numba, cffi, ModernGL and fast-simplification. The light needs a graphics card with ray tracing (Vulkan ray queries) and `glslangValidator`: set `GLSLANG` to its path. Made on Windows. Start in the `source/` folder of a full copy of this repository, because some textures and the cars come from other maps.

```sh
python tex.py                  # textures and signs
python prep.py                 # all meshes
python vkbake.py 24            # light
python game/export.py          # the GLB files
python game/collide.py         # the collision file
python game/pack.py            # scene.json
```

The figure is made by `figures.py` of [Six Ground Floors](../six-ground-floors/). `things.py` expects it as `assets/m_cam.npz`, which is too large to be included. `tex.py` and `game/collide.py` were run again from this folder. The other steps were not.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
