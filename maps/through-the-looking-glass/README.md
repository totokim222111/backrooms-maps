# Through the Looking-Glass

A yellow room with a fire, and a mirror above the mantelpiece. Climb through, and on the other side the EXIT sign is written backwards. At the end of that room hangs the next mirror. Every mirror turns one more thing round: the letters, the clocks, the water, the shadows, down, the sound, the colours, and in the last room distance itself. The ninth mirror turns everything back, and you stand in the yellow room again.

[Watch the 8 minute walk on MUSE MODE](https://www.youtube.com/watch?v=3xFOYAhdqsI)

| ![The first room with the mirror above the fire](preview/mantel.jpg) | ![The library, where every word is written backwards](preview/library.jpg) | ![The street of clocks that run backwards](preview/clocks.jpg) |
| --- | --- | --- |
| ![The baths, where the water goes up](preview/baths.jpg) | ![The chess hall](preview/chess.jpg) | ![Level 0 seen from its ceiling, with the pool far above](preview/ceiling.jpg) |
| ![The concert hall upside down, with the chandeliers standing on the floor](preview/concert.jpg) | ![The glass house in the opposite colours](preview/garden.jpg) | ![The last room, where far things are larger](preview/distance.jpg) |

These pictures are screenshots from the browser viewer.

## The place

Nine rooms in a row. A visitor walks from one mirror to the next.

| Room | File | Size (w x l x h) | What its mirror has turned round |
| --- | --- | --- | --- |
| 1 Mantel room | `room_0.glb` | 5.4 x 5.4 x 3.2 m, and behind it 20.4 x 20.4 m of yellow rooms | nothing yet |
| 2 Library | `room_1.glb` | 14.7 x 38.7 x 12.1 m | letters |
| 3 Street of clocks | `room_2.glb` | 12.6 x 47.7 x 16.2 m | clocks run backwards |
| 4 Baths | `room_3.glb` | 16.2 x 37.8 x 10.3 m | water rises, drops fall up, the slides run up |
| 5 Chess hall | `room_4.glb` | 27 x 41.4 x 15.3 m | light and shadow: where the lamp shines it is dark |
| 6 Ceiling of Level 0 | `room_5.glb` | 19.8 x 39.6 x 18 m | down: you walk on the ceiling, the pool hangs over you |
| 7 Concert hall | `room_6.glb` | 25.2 x 45.9 x 19.4 m | sounds swell and stop |
| 8 Glass house | `room_7.glb` | 24 x 45 x 17.2 m | colours |
| 9 Last room | `room_8.glb` | 5.4 x 12 x 3.2 m | distance: the farther, the larger |

What one mirror has turned round stays turned round until the ninth. Clocks still run backwards in the last room, and you still walk on its ceiling.

## Files

| File | Contents |
| --- | --- |
| `room_0.glb` to `room_8.glb` | The rooms. The node `room` is the building with its light. Every other node is one thing that stands in it, and equal things share one mesh |
| `room_0_collision.glb` to `room_8_collision.glb` | Simple shapes for walking, 4,049 to 46,393 triangles, 172,000 in all |
| `moving.glb` | What moves: hands of the clocks, pendulums, watches on chains, swinging lamp, bell, swim ring, sheets of paper, drop, door, white pawn and white queen |
| `textures/` | 55 pictures, shared by all rooms |
| `scene.json` | For every room: lamps, haze, level of the water, which way is down, where the moving things are and how they move. For every mirror: where it hangs, its size, and the matrix that leads through it |
| `film.json` | The way of the camera in the film, two places for every second |

Triangles with all things in their places: 104,928, 1,238,066, 364,360, 172,535, 346,584, 322,836, 846,714, 1,515,797 and 168,843. The building alone has between 53,000 and 145,000. Most of the rest are books, chandeliers, seats and leaves, all of them repeated meshes, so the viewer draws a room with 60 to 90 calls.

## How the mirrors work

There is no reflection. Where the glass should be, every room has an opening, and the first metres of the next room are a copy of the last metres of this one, turned round like a mirror picture. So the opening looks like a mirror until somebody walks through it. The only thing missing in it is you. The first one cheats a little more: it shows a pair of doors behind you, and when you turn round there are none.

`scene.json` has two matrices for each mirror, column by column as in glTF:

- `glass` is the frame in the room. X goes along the glass, Y up, and Z points at whoever comes. `width` and `height` are the size of the opening.
- `move` takes a point of this room into the frame of the next one.

```js
// the next room, seen from this one
const m = new THREE.Matrix4().fromArray(mirror.move);
nextRoom.matrix.copy(m).invert();                 // draw it only inside the opening
// somebody goes through: the sign of z changes in the frame of the glass
visitor.position.applyMatrix4(m);
visitor.velocity.transformDirection(m);           // and the direction of view, and up
```

Draw the next room only inside the opening, because the rooms lie across each other. The viewer throws away every pixel whose line of sight does not go through the glass. A stencil or a portal of your engine does the same.

Every `move` is a turn and a shift, never a reflection. The letters are backwards because the rooms are modelled that way. That keeps collision, animation and physics free of negative scales.

- **Down**: `up` of a room is 1 or -1. The fifth mirror has a `move` with half a turn in it, so somebody who walks straight on stands on the ceiling of Level 0.
- **Light and shadow**: the light in the file of the chess hall is already the turned one.
- **Colours**: the last two rooms are stored in ordinary colours. The viewer turns them in its shader: `2 * brightness - colour`, so green becomes purple and stays as bright as it was.
- **Distance**: a camera whose picture gets narrower with distance. The width of the view at a distance `d` is `a + b * d` with `b` below zero. For a game that is a projection matrix with other numbers in its last two rows, see `lensOf` in the viewer.
- **The mirrors over the mantelpieces** (the first and the ninth) begin 1.36 m and 0.76 m above the floor. The viewer lifts the visitor through. All others begin at 0.42 or 0.57 m, and the collision files have a low ramp on both sides.

## Light

The light was calculated for the film and is stored in the corners of the meshes as `_LIGHT`, as a square root: `light = value * value * 4`. Things that are repeated carry one light each in `extras.light` of their node, and in `extras.light_shape` how much brighter they are on which side (x, y, z) and at the top. Colours are in `COLOR_0`. Reflections are up to the engine. The viewer takes three small cube pictures in every room when it loads, and adds the highlights of the eight strongest lamps.

## Engine notes

- **three.js**: [`viewer/through-the-looking-glass/`](../../viewer/through-the-looking-glass/) is the whole walker with mirrors, moving things, turned colours, turned distance and sound.
- **Godot 4**: the collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision files as mesh colliders. Both import `_LIGHT` only with a small import script. Without it, place lights from the `lamps` in `scene.json`.
- **Blender**: import the files. The rooms lie on top of each other, so import one at a time or move each by the inverse of `move`.
- Water is a plain surface at the height `water` in `scene.json`. It has no collision, but the pools have a floor.
- Railings, chains, lamps and leaves have no collision shape. Tables, chairs, chess pieces and shelves do.

## What has been checked

- **Walking** with simulated keys in the viewer: one whole round through all nine mirrors, and back through each of the eight that lead both ways. The ninth leads only forward.
- **At every mirror**: the picture 1 cm in front of it and the picture after the change of room, both ways and in two directions of view. On average they differ by 1.1 of 255 steps at the worst place and by 0.2 or less everywhere else.
- **At random**: four minutes of walking, running and jumping in random directions in each of the nine rooms. Nobody fell out.
- **Files**: the Khronos glTF validator finds no errors in the 19 GLB files. It warns that the normal maps come without tangents, which every engine makes by itself.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV, scikit-image, Numba and cffi, Node.js with `meshoptimizer` (set `MESHOPT` to its folder), and for the light a graphics card with ray tracing (Vulkan ray queries) and `glslangValidator` (set `GLSLANG` to its path). Made on Windows, with its fonts. Start in the `source/` folder of a full copy of this repository, because the textures come from other maps.

```sh
python tex.py                              # textures, signs and the page
python prep.py thing all                   # chess pieces, clocks, furniture, plants
python prep.py room 0 1 2 3 4 5 6 7 8      # the rooms
python prep.py join
python bake.py 8                           # light
mkdir -p game/work
python game/export.py textures
python game/export.py moving
python game/export.py 0 1 2 3 4 5 6 7 8    # the GLB files
python game/collide.py 0 1 2 3 4 5 6 7 8   # collision
python game/export.py scene                # scene.json and film.json
```

These steps were run again from this folder up to the finished meshes of all rooms. The light and the export were tried with the first room.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
