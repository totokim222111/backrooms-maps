# The Cold Shelf

A yellow kitchen with an old refrigerator. Inside it is deeper than outside. If you are small enough to stand on the glass shelf, the milk cartons are houses with lit windows, and at the far end of the street, where the glass starts to sag, there is a black hole. Behind the hole there are more refrigerators, held in a lattice of ice. The ice is a snow crystal. The crystal is in a drop of water, and the drop hangs on the tap in the kitchen.

| ![The shelf](preview/shelf.jpg) | ![The black hole](preview/hole.jpg) |
| --- | --- |
| ![The kitchen](preview/kitchen.jpg) | ![The street of cartons](preview/street.jpg) |
| ![Outside, among the others](preview/others.jpg) | ![The lattice](preview/further.jpg) |
| ![The drop on the tap](preview/drop.jpg) | ![The door is shut](preview/night.jpg) |

These pictures are screenshots from the browser viewer.

## The place

Everything stands in one coordinate system, and nothing is swapped when you shrink. The kitchen is a real kitchen built 150 times too large.

| Place | What is there | Your size |
| --- | --- | --- |
| The kitchen | Refrigerator with a door that opens, stove, sink, window at night, a yellow corridor behind you | 150 |
| The shelf | 18 cartons with windows, balconies and lamps, jars, eggs, berries, a lettuce for a park, four tomatoes for moons, a pot with a galaxy on the shelf below. 86 m wide, 400 m long | 1 |
| The black hole | The shelf sinks towards it like the sheet in the textbook drawing: `z = 2 sqrt(rs (r - rs))`, flattened out at 150 m | 1 |
| The lattice | 360,788 refrigerators in the places of the oxygen atoms of ice. Every one has four neighbours | any |
| The drop | The crystal they make, in the drop on the kitchen tap. Fly out of it and you are back in the kitchen | any |

## Files

| File | Contents |
| --- | --- |
| `shelf.glb` | Everything inside the refrigerator. 1.24 million triangles, 48 nodes, materials and pictures inside (98 MB) |
| `kitchen.glb` | The kitchen and the refrigerator from outside. 336,000 triangles, 6 nodes (23 MB) |
| `shelf_collision.glb`, `kitchen_collision.glb` | Simple shapes, 48,469 and 18,283 triangles. Cartons are convex hulls, the glass is one smooth sheet |
| `scale/scale.js` | Gravity at any point, how fast a clock runs beside the hole, the height of the glass, a size for every distance. Plain JavaScript without dependencies |
| `hole/black_hole.glsl` | The black hole as one shader function: bent light, the disc with its bright side, crumbs and peas in orbit |
| `far/` | The refrigerators of the lattice in three levels of detail (58,149, 7,983 and 1,440 triangles), the ice between them, `sites.bin` with every position, and the relief of the crystal |
| `light/shelf.bin`, `kitchen.bin`, `hall.bin` | Light in the air as three grids of points, linear half float |
| `textures/` | 13 tiling materials (colour, ORM, normal, height), ten printed cartons and labels, the frost feathers, the galaxy |
| `film/` | The camera path of the film, 24 keys per second, and the names of its channels |
| `scene.json` | Dimensions, starting points, the door, lamps, grids, the list of surfaces |

Cartons, fruit, jars, cans and the door are nodes with an origin of their own, so you can pick them up, push them or open them.

## Two sizes

1 unit is 1 metre for somebody who has shrunk to fit on the shelf. To use the kitchen at its normal size, scale it by 1/150.

The best trick of the map costs nothing: move and shrink at the same time. If your distance to the shelf and your size fall at the same rate, every step stays one of your own steps, and no cut is needed.

```js
import { gravityAt, timeRate, sizeAt, shelfHeight } from './scale/scale.js';
const g = gravityAt([x, y, z], size);     // metres per second squared, points at the hole when you are near it
const k = timeRate([x, y, z]);            // 1 far away, 0 at the edge of the hole. Slow the player's clock, or speed up the door
```

The other end of the chain is one multiplication as well. `viewer/cold-shelf/main.js` keeps one position in the measure of the lattice and one in the measure of the kitchen. Where the drop ends it changes from one to the other, and nothing on the screen moves.

## Light

1. **Use the baked light.** Every vertex carries the light that bounces around, separately for each source, in `_LIGHT0` to `_LIGHT3`. The four bytes are red, green, blue and an exponent: `colour = rgb / 255 * 2^(e - 128)`. On the shelf the sources are the bulb, the kitchen outside, the black hole, and the lamps and windows of the town. In the kitchen they are the bulb, the lamps of the corridor and the night in the window. Multiply each by how bright that source is right now: the door shuts, the bulb goes out, the town stays lit.
2. **Use the grids** for things you add or move. `scene.json` says how they are laid out.
3. **Add the bulb** as a real light with shadows. Its direct light is not in the baked data. It is in `shelf.glb` as a point light, and `scene.json` has position and strength.
4. **Light it yourself.** The models are ordinary glTF with ordinary materials. Without any of this they work with the lights of your engine.

## Materials

- Colours per vertex are in `COLOR_0`. Frost, wear and dirt come from there.
- A few things need a shader to look right, and the material says so in `extras.look`: the glass shelf, jars, water, the bulb, frost feathers. In a plain glTF viewer they are simple glass.
- Surfaces without UVs are projected from three sides in the viewer. The files have box-projected UVs instead, so they look right in any engine.
- Normal maps are OpenGL (green up). The models carry no tangents, engines work them out on import.

## Engine notes

- **three.js**: [`viewer/cold-shelf/`](../../viewer/cold-shelf/) is the renderer of the film with a walker on top. While you move it draws one sample per pixel and frame and keeps the ones before. When you stand still the picture settles into what the film looks like.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision files as mesh colliders. The lattice wants instancing.
- Depth: from a crumb to the end of the corridor is 1 to 100,000. Use a reversed depth buffer, or split the view.

## What has been checked

- All eight `.glb` files pass the Khronos glTF validator without errors.
- A walker with a body 1.7 m tall, using only the collision files, went down the shelf to the hole. Along the free lines its feet stayed within 7 cm of the glass. 60 random walks in the kitchen: nobody got out or fell through.
- The browser viewer was run in Chrome on an NVIDIA RTX A4000, through all five places, without errors. It takes about 600 MB of graphics memory. While walking at 1440 x 810 one frame takes 12 ms at the drop, 19 ms on the shelf, 21 ms beside the hole, 36 ms in the kitchen and 48 ms close to the lattice. The viewer uses the renderer of the film, which a game does not need.
- The files have not been opened in Godot, Unity or Unreal yet.

## Building it from source

The scripts in `source/` show how everything was made, in this order: `tex.py`, `skin.py`, `assemble.py` (which runs `cold.py`, `town.py` and `kitchen.py`), `bake.py` in Blender 5.2, `pack.py`, `story.py`, `extras.py`, then `game/`. They do not run as they are: the generated source pictures, the raw food models and the figure of the traveller are left out to keep the repository small. The prompts of the pictures are in `source/pictures.json`. All measures are plain numbers in `source/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
