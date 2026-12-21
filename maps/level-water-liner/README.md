# Level Water

An old cruise ship with a swimming pool in her great hall. She rolls, and the pool does not roll with her. The water stays level while the balconies, the palms and the chandeliers go round it. Roll her far enough and the cabin doors are the floor, then the glass roof is the bottom of a lake. Under that glass there is a second ship. She stands straight, but the water in her still leans. Office lamps light her, and the sea outside is carpet.

| ![The pool hall, before she rolls](preview/hall.jpg) | ![The passengers stand on the water](preview/passengers.jpg) |
| --- | --- |
| ![The port passage on her side](preview/passage.jpg) | ![On her side](preview/side.jpg) |
| ![Upside down, on the glass](preview/glass.jpg) | ![The second ship and her leaning water](preview/dry.jpg) |
| ![The lounge](preview/lounge.jpg) | ![The terrace and the sea of carpet](preview/terrace.jpg) |

These pictures are screenshots from the browser viewer.

## The place

| Place | What is there | Measures |
| --- | --- | --- |
| The hall | A pool with five round windows in its floor, five balconies on each side, 16 columns, five chandeliers, a stair with 22 steps, a dial that shows the roll, a glass roof on iron ribs | 44 x 104 m, 34 m high. The pool is 18 x 58 m, 1.4 to 4.6 m deep |
| The starboard passage | Cabin doors, handrails, lamps. One door to the hall stands open, one cabin can be entered | 86 m long, 2.2 m wide, 2.5 m high |
| The cross passage | Joins both sides at the bow end | 50 m long |
| The port passage | Eleven doors with round windows towards the hall. When she lies on her starboard side they are in the floor, and number 5 gives way | 62 m long |
| The second ship | The same hall in wallpaper and yellow carpet, half of it dry: the water stands at 33 degrees. Behind the great doors a lounge, behind it a round terrace over the sea of carpet | the hall, then 32 m more |

The way through: the hall, the stair, the first balcony, the starboard passage, the cross passage, the port passage, the hatch, the water, the glass, the second ship, the lounge, the terrace.

## Files

| File | Contents |
| --- | --- |
| `ship.glb` | The first ship. About 1,190,000 triangles, 126 nodes, materials and pictures inside (70 MB) |
| `dry_ship.glb` | The second ship with lounge and terrace. About 895,000 triangles (50 MB) |
| `hull.glb` | The liner from outside, with lit portholes (8 MB) |
| `passengers.glb` | The two figures that stand on the water, about 103,000 triangles (5 MB) |
| `ship_collision.glb`, `dry_ship_collision.glb` | Simple shapes drawn from the measures of the ship, just under 10,000 triangles each. Stairs are ramps |
| `water/level.js` | Up, the plane of the water, buoyancy, how the chandeliers hang, how the light changes with the roll, a slow roll that starts and stops softly. Plain JavaScript without dependencies |
| `light/` | Light in the air as six grids of points, linear half float |
| `textures/` | 11 tiling materials (colour, ORM, normal, height) |
| `film/track.bin` | The camera path of the film with the roll of the ship, 24 keys per second |
| `scene.json` | Dimensions, nine starting points, checkpoints, things that move, the way out, bounds, grids, the list of surfaces |

Deck beds, table, piano, life rings, chandeliers, the needle of the dial, hatches and doors are nodes with an origin of their own.

## Water that stays level

There is one rule. The surface of the water always goes through the origin of the map, square to gravity. You can turn the ship and leave the water alone, or keep the ship still and turn gravity and the water. For the player it is the same. The second way is easier for physics, because nothing with a collider moves.

```js
import { up, plane, above, pull, chandelierMix } from './water/level.js';
const u = up(roll);                  // roll in radians, starboard side down is +
const [nx, ny, nz, d] = plane(roll); // put the water plane here
if (above(eye, roll) < 0) { /* the eye is under water */ }
const g = pull(body, roll);          // in g. A body floats with its middle 0.9 m deep
```

At 0 the water fills the pool. At 35 it climbs the balconies on one side and leaves half of the pool dry. At 90 the hall is a lake with a wall of doors above it. At 180 everything between the deck and the glass roof is under water, and the only air is in the pool, upside down.

## Light

1. **Use the baked light.** Every vertex carries the light that bounces around, separately for each group of lamps, in `_LIGHT0` and up. The four bytes are red, green, blue and an exponent: `colour = rgb / 255 * 2^(e - 128)`. The chandeliers are baked three times: hanging straight, 35 degrees to one side and 35 to the other. `chandelierMix(roll)` gives the shares.
2. **Use the grids** for things you add or move. `scene.json` says how they are laid out.
3. **Light it yourself.** The models are ordinary glTF with ordinary materials. Lamps are emissive.

## Engine notes

- **three.js**: [`viewer/level-water-liner/`](../../viewer/level-water-liner/) is the renderer of the film with a walker on top.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies. Leave out the nodes of the loose things once they have slid away.
- **Unity, Unreal**: use the collision files as mesh colliders.
- The materials are projected from three sides in the viewer. The files have box-projected UVs, so they look right in any engine. Normal maps are OpenGL (green up). The models carry no tangents, engines work them out on import.
- On her side the door frames stand 0.24 m above the doors, so give your walker a step height of 0.3 m.
- If your game rolls the camera with the player, keep the roll slow. The film needs 26 seconds from upright to her side.

## What has been checked

- All six `.glb` files pass the Khronos glTF validator without errors.
- `source/game/walk.mjs` lets a body 1.72 m tall and 0.6 m wide walk the collision files by itself. It goes from every starting point, walks the hall, the balconies, both passages, the cabin and the whole way to the terrace there and back, stands in the port passage while the ship rolls to 90, falls through the hatch into the water, swims over the ribs of the glass roof, falls over the rail of the terrace and begins again at a checkpoint.
- The passages are 2.2 m wide. The cabin doors are 0.94 m wide and 2.09 m high, so a capsule with a radius of 0.35 m fits, but two players do not pass each other in a door.
- The files have not been opened in Godot, Unity or Unreal yet.

## Building it from source

The scripts in `source/` show how everything was made, in this order: `tex.py`, `town.py` (which runs `atrium.py`, `corr.py`, `stern.py` and `props.py`), `bake.py` in Blender 5.2, `pack.py`, `story.py`, `sound.py`, then `game/`. They do not run as they are: the generated source pictures and the raw figures are left out to keep the repository small. The prompts of the pictures are in `source/pictures.json`. All measures are plain numbers in `source/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
