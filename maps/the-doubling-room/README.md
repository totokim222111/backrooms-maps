# The Doubling Room

A school snack bar in 2016, one table, one water bottle. Throw the bottle. Every time it lands upright, there are twice as many rooms: 2, 4, 8, and after twelve good throws 4,096. Only the first eight still know that they are a snack bar. The thirteenth throw is the one that falls, and that room is the only one that remembers the afternoon.

[Watch the film on MUSE MODE](https://www.youtube.com/watch?v=Ge0rcF6WzlI)

| ![One room](preview/one.jpg) | ![64 rooms in a row](preview/hall.jpg) | ![512 rooms, and the first step over the edge](preview/edge.jpg) |
| --- | --- | --- |
| ![1,024 rooms from outside](preview/outside.jpg) | ![4,096 rooms, seen from the other side](preview/all.jpg) | ![The one that fell](preview/fell.jpg) |

These pictures are screenshots from the browser viewer.

## The place

Every room has the same size: 4.74 m wide, 4.40 m long, 2.80 m high, and 3.10 m from floor to floor. Up to 64 rooms stand in one row behind each other, 282 m long. After that the left walls are gone and the row becomes a building, 64 rooms long and up to 64 storeys (198 m) high.

| Rooms | What they look like |
| --- | --- |
| 1 to 8 | The snack bar: windows, blue tiles, a clock, two stools |
| 9 to 14 | The old floor, but yellow walls |
| 15 and up | A table, a bottle and two lamps |
| The end wall | A full shelf and a fridge up to 8 rooms, an empty shelf at 16, then nothing |

A second block stands opposite, 190 m away and turned around, so that there is something to see from the open side. It has as many rooms again, and they are not counted.

## Files

| File | Contents |
| --- | --- |
| `rooms.glb` | `room_shop`, `room_between` and `room_yellow`, one room each, with the post and the beam at its front. The same with `_open`: without the left wall, with the edge of the floor. `end_*` stands inside the last room, `start_*` closes the first one |
| `bottle.glb` | The bottle, its water level and leaning (`water_0` to `water_4`), the water of a bottle that lies, a simple bottle for far away, and the soft shadow under it |
| `far.glb` | A whole room for far away: 24 triangles and one picture of 512 x 512, with the lamps on their own |
| `suitcase.glb` | The suitcase beside the right wall of the twelfth room |
| `rooms_collision.glb` | Simple shapes for walking: `room`, `room_open`, the stools, the shelf and the fridge |
| `textures/` | Floors, ceilings and walls of the three kinds of rooms |
| `scene.json` | The measures, where the bottle stands, and nine places to look from |

The rooms are not laid out in a file, because their number changes. The origin of a room is the middle of its front edge on the floor, and the next room is 4.40 m further along -Z:

```js
const room = i => [i % 64, Math.floor(i / 64)];              // place in the row, storey
const at = (k, r) => [0, r * 3.10, -k * 4.40];               // where the room stands, metres
const open = n => n > 64;                                    // from 128 rooms on the left walls are gone
```

## The rule

A throw takes 0.62 s and turns the bottle once. When it has landed, twice as many rooms are there, and the new ones light up one after another. A perfect copy has no reason to stop, so it only ends when a bottle falls: all lamps go down and that one room turns back into the snack bar. Put the bottle upright again and everything starts from one room.

In the building no two rooms are lit the same. Each one has its own strength and warmth, worked out from its number. All rooms of a kind are drawn in one go (`InstancedMesh`), the near ones in full and the others as `far_room`, so 8,192 rooms need about 33 draw calls and 320,000 triangles.

## Light

The light of the two lamps was calculated for the film and is already in the pictures, so every surface shines by itself and needs no lamp. In the files these are glowing materials. To dim a room, multiply its glow. If you want to light the rooms yourself, use the same pictures as base colour.

## Engine notes

- **three.js**: [`viewer/rooms/`](../../viewer/rooms/) is the whole walker. The rule of this map is in [`viewer/rooms/laws/doubling.js`](../../viewer/rooms/laws/doubling.js).
- **Godot 4**: the collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision files as mesh colliders.
- **Blender**: import the files. `scene.json` says where each one stands.

## What has been checked

- **Walking** with simulated keys in the viewer: along the row in both directions, against the table, the shelf and the walls, over the edge of the sixth storey, and in the block opposite.
- **The rule**: twelve throws from 1 to 4,096 rooms, the thirteenth falls, and after that it starts again with one.
- **Files**: the Khronos glTF validator finds no errors in the 5 GLB files.
- **Speed**: on a desktop graphics card (RTX A4000) a picture of 1280 x 720 took 2 to 9 ms.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

`source/` holds the script that makes the GLB files and `scene.json`. It needs Python with NumPy and OpenCV, and uses the pictures that lie in `textures/`.

```sh
python export.py rooms far things scene
```

The step `look` prepares the pictures. It needs the original pictures of the film, which are not included.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
