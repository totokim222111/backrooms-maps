# Six Ground Floors

A shopping mall on the inside of a cube. Every wall is a ground floor, and every shopper on the other five looks as if they were standing on the ceiling. The loudspeaker says that the mall will be closing in six minutes, please make your way to the ground floor. Then one floor after the other goes dark.

[Watch the 7 minute walk on MUSE MODE](https://www.youtube.com/watch?v=NHslmfvJm6g)

| ![The display window at the start](preview/window.jpg) | ![Up the moving stairs, with the next ground floor ahead](preview/wide.jpg) |
| --- | --- |
| ![The food court](preview/court.jpg) | ![Another ground floor seen from above](preview/from_above.jpg) |
| ![Past the ball of water in the lift](preview/elevator.jpg) | ![Shoppers waiting on the fashion floor](preview/crowd.jpg) |
| ![The swimming level, with the water falling from the middle](preview/pool.jpg) | ![On the little train](preview/train.jpg) |

These pictures are screenshots from the browser viewer.

## The place

The inside of a cube, 72 m from wall to wall. The middle 48 m of each side are flat, and where two sides meet, a flight of 40 stairs at 45 degrees belongs to both: what is a tread for one floor is a riser for the other. Four moving stairs run on each of the twelve flights.

| Floor | What is there | Falls towards | Goes dark |
| --- | --- | --- | --- |
| 1 | Shoes, perfume, the display window, a fountain, the information desk | -Y | last |
| 2 | Food court | +X | third |
| 3 | Carousel and toys | -X | second |
| 4 | The swimming level, under a hand's breadth of water | -Z | fourth |
| 5 | Fashion, full of shoppers who do not move while you look at them | +Z | fifth |
| 6 | Arcade | +Y | first |

**The middle** holds a ball of water, 12 m across, with a lamp and fifteen koi in it. It lights all six floors, so the shadows of the fish swim over every one of them. Close to it nothing falls.

**The lift** goes through the middle from floor 4 to floor 5 and turns over on the way. All its buttons say G.

**The little train** runs around floors 5, 2, 4 and 3 on a track of 267 m, up and down the walls.

**The basement** under floor 1 is a yellow room with a pair of moving stairs. That is where the walk begins.

## Files

| File | Contents |
| --- | --- |
| `floor_1.glb` to `floor_6.glb`, `shell.glb` | The building with materials and baked light, 1.8 million triangles (92 MB). Every floor is four quarters, so that they can be switched off one by one |
| `things.glb` | Everything that moves or repeats, as 690 nodes on 18 shared meshes: 339 mannequins, shutters, carousel, lift, train, balloons, teddy bears, popcorn carts. The meshes `step` (moving stairs) and `koi` have no nodes, their paths are in `moving.json` |
| `six_ground_floors_collision.glb` | Simple shapes for walking, 134,432 triangles. The stairs are smooth ramps |
| `moving.json` | The 48 moving stairs and the 2 in the basement (matrix, direction, path of a step), the train's track with its up directions, the orbits of the fish |
| `film.json` | The camera of the film, four times a second: position, up, direction, angle, and when each floor closes |
| `gravity/gravity.js` | Which way is down at any point, which floor a point belongs to, height above it. Plain JavaScript without dependencies |
| `light/probes.bin` | Light for things that move: a grid of 37 x 37 x 37 points, 2 m apart, for six directions, half float |
| `textures/` | 39 pictures: floors, shop walls, signs, normal maps |
| `scene.json` | Sizes, a starting point for each floor, named views, the closing order, the lift, all materials |

## Gravity

```js
import { gravityAt, floorAt, heightAt } from './gravity/gravity.js';
const down = gravityAt([x, y, z]);      // unit vector, or [0, 0, 0] in the middle
```

Down is the direction away from an inner cube of 48 m. On a floor that is straight down, and on the stairs it turns by 90 degrees between the lowest step and the highest. You go up the stairs and arrive standing on the wall.

For a character controller, keep an up vector and turn it towards `-down` at a limited speed (the viewer uses 2.5 radians per second). [`viewer/sixth-floor/body.js`](../../viewer/sixth-floor/body.js) is a complete example without dependencies: a capsule that walks, jumps, drifts and flies on any side of the cube.

## Light

The light is baked into the corners of the mesh, in two parts that a game can switch separately.

1. `_LIGHT` is the light of all ordinary lamps. The value is stored as a square root: `light = value * value * 6.25`.
2. `_STATE` holds how much of the water lamp reaches the point (x), the share of the light that is left when this floor has closed (y), the floor (z * 255 / 32) and its quarter (w * 255 / 64).

To close a floor, fade `_LIGHT` from 1 to `_STATE.y`, one quarter after the other, switch off the materials that have `switched` in `scene.json`, and bring down the 32 shutters. Add the water lamp yourself as one point light in the middle: colour, strength and size are in `light.water_lamp`.

Without a shader of your own, use the materials as they are and add lamps. They are ordinary glTF materials with textures.

## Engine notes

- **three.js**: [`viewer/six-ground-floors/`](../../viewer/six-ground-floors/) is the whole walker, with the light rules of the film cut down to one sample per pixel: a true mirror for the polished floor you stand on, a cube map for everything else that shines, the ripples and fish shadows, moving stairs that carry you, lift, train and closing time.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision file as mesh colliders, and turn equal meshes into instances. Both import the extra attributes only with a small import script.
- The mannequins turn towards you while you look somewhere else. In the viewer that is the function `watch`.
- Draw distance is the whole place. You can see every floor from every floor.

## What has been checked

- **Walking**: with the collision file, 48 runs over the edges of the cube, up the stairs of one floor and down onto the next, 24 runs across each floor from its square, and down into the basement. Nobody fell through or got stuck.
- **In the viewer**: the lift with its turn, five moving stairs from end to end, the train, the whole countdown until all floors are dark and open again, the way of the film from start to end.
- **Light**: no negative or missing values in the rendered pictures and reflections.
- **Files**: the Khronos glTF validator finds no errors in the nine GLB files. It does warn about the missing tangents, which engines work out on import.
- **Source**: the textures and all figures were made again from an empty copy of `source/`.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV, Numba, ModernGL and fast-simplification, and a graphics card with OpenGL 4.3 for the light. Made on Windows; the two shell scripts run in Git Bash. Start in the `source/` folder.

```
python tex.py                  # floors, signs, shop walls
python figures.py              # the mannequins, sculpted in code
python puff.py                 # koi, horses and bears, blown up from a cut-out picture
python city.py                 # the building of the film
python prep.py                 # the tree for the light rays
python bake.py 512 4           # light for every corner and for the grid
python shot.py 960x540x32 100  # one picture of the film, second 100
bash game/lite.sh              # a lighter copy of the building for games, with its own light
bash game/hit.sh               # the simple shapes for walking
python game/export.py          # glTF files
python game/collision.py
python game/pack.py            # scene.json and the light grid
```

The same plan makes the film, the lighter building and the shapes for walking, so they always fit together.

## Credits

See [CREDITS.md](CREDITS.md).
