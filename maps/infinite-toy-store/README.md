# The Infinite Toy Store

A big toy store on Christmas Eve, thirty years ago. The shelves have no last aisle. In the middle stands a snow village with a small round hole in the snow. Look into it: a toy store, and somebody in a yellow coat who bends over a snow village and looks into a hole. Seven seconds later there is an eye in the round window in the ceiling. It is yours.

| ![The entrance under the round window](preview/start.jpg) | ![A toy train between ducks and bears](preview/bears.jpg) |
| --- | --- |
| ![The snow village in the middle of the store](preview/display.jpg) | ![The store inside the hole in the snow](preview/hole.jpg) |
| ![The eye in the round window](preview/eye.jpg) | ![The same window after the lamps have gone out](preview/eyedark.jpg) |

These pictures are screenshots from the browser viewer. The film made in this place: https://www.youtube.com/watch?v=1zvO7153w8U

## The place

One piece of 24 x 24 m that repeats for ever: seven aisles, shelves with 3,462 toys, twenty kinds of signs, strings of coloured bulbs. The piece at the origin is different. It has a round window, 6 m across, in the ceiling, and under it the snow village on a red and white stand. A toy train with five wagons runs a line of 51 m from the aisles to the tunnel under the village.

**The hole** in the snow is 2 cm wide. The store inside it is this store, 300 times smaller, and the hole is its round window. So the window over your head is the hole in the snow of a store that is 300 times larger. Somebody there does what you did seven seconds ago.

**The lamps** go out row after row, and then only the bulbs, the tree and the village are left.

## Files

| File | Contents |
| --- | --- |
| `store_cell.glb` | The piece that repeats, 504,160 triangles: `shell` (floor, ceiling, columns, lamps), `fittings` (shelves, signs), `tinsel` |
| `display_cell.glb` | The one piece with the snow village, 495,626 triangles. Also has `stand`, `window` and `sky`, the disc to put your picture of the larger store on |
| `toys.glb`, `toys.json` | 232 different toys with 81,770 triangles in all, and the 6,924 places where they stand, with their light |
| `toys_far.glb` | The same shelves full of toys as one simple mesh for each piece, for the distance |
| `bulbs.json` | 4,052 bulbs: piece, position, radius, string A or B, colour |
| `train.glb` | `track`, `engine` and five wagons. The line is in `scene.json` |
| `eye.glb` | The giant's eye: `ball` and four pairs of lids, from shut (`lids_0`) to wide open (`lids_3`). In the size of an ordinary eye, so the store around it is 300 times too large |
| `visitor.glb` | The figure in the yellow coat, kneeling, looking up, and lying on the floor |
| `infinite_toy_store_collision.glb` | Simple shapes for walking, 1,676 triangles |
| `textures/` | 32 pictures |
| `scene.json` | Sizes, the hole and the window, the line of the train, starting points, the rows of lamps, shapes for walking as numbers, all materials |

## A store in a store

A point just above the hole and the point under the window of the next store belong together:

```js
const S = 300, hole = [0, 0.52, 2.6], win = [0, 4.8, 4.2];
const inside  = p => p.map((v, i) => (v - hole[i]) * S + win[i]);     // look into the hole: draw the store from here
const outside = p => p.map((v, i) => (v - win[i]) / S + hole[i]);     // look up through the window: draw it from here
```

Keep the direction of the camera, draw the store from the second point into a texture, and put that picture on the hole or on the window, pixel for pixel. To fall in, move the visitor to `inside(p)` when they are a few millimetres above the hole. Nothing has to be loaded, it is the same store.

Do not draw the inner picture in metres with an ordinary near plane when you look up. The eye is 26 mm above the hole, so the viewer uses a near plane of 0.02 mm there.

## Light

The light is baked into the corners of the mesh, in two parts that a game can switch separately. Both are stored as a square root: `light = value * value * 4`.

1. `_LIGHT` is the light of the ceiling lamps and of the window.
2. `_GLOW` is the light of the bulbs, the tree and the village.

For the end of the day, fade `_LIGHT` to nothing from one side to the other. The toys have one value of each for the whole toy, in `toys.json`.

Without a shader of your own, use the materials as they are and add lamps. They are ordinary glTF materials with textures.

## Engine notes

- **three.js**: [`viewer/infinite-toy-store/`](../../viewer/infinite-toy-store/) is the whole walker. It draws 25 pieces around the visitor. Shelves closer than 7 m get the real toys, the others the simple mesh, and the change happens for a whole shelf at a time.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision file as mesh colliders and place equal toys as instances. Both import the extra attributes only with a small import script.
- There is nothing to see behind the shelves of the 25 pieces but haze. `light.fog` has its density and colour.

## What has been checked

- **Walking**: 27,000 steps in random directions from all five starting points. Nobody got into a shelf, a column or the village.
- **Falling**: four times in a row through the hole. You land on the floor in front of the village each time.
- **In the viewer**: looking in and the eye seven seconds later, lamps off and on, the train on its whole line.
- **Joins**: the corners of the exported meshes lie exactly on the corners of the baked scene, for both pieces.
- **Files**: the Khronos glTF validator finds no errors in the eight GLB files.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV, Numba, ModernGL and fast-simplification, and a graphics card with OpenGL 4.3 for the light. Made on Windows. Start in the `source/` folder.

```sh
python tex.py                  # textures and signs
python store.py                # both pieces of the store in one file
python bake.py 512 4           # light, about 10 minutes on an RTX A4000
python game/export.py          # the GLB files
python game/pack.py            # scene.json and the collision file
```

`python shoot.py` makes the pictures of the film from the same files.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
