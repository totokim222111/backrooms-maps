# Lanes to the Sun

A floor of moving lanes. Each one is a metre wide and runs 5 km/h faster than the one before, so every step is an easy one. Lane 0 stands still in a yellow room without an end. Lane 334 runs as fast as the ground turns below the sun, and on it the evening never ends. Lane 409 runs at 2,045 km/h, and there it is morning.

[Watch the film on MUSE MODE](https://www.youtube.com/watch?v=kQZppH0P7fc)

| ![Lane 6, 30 km/h](preview/room.jpg) | ![Lane 74, 370 km/h](preview/pool.jpg) | ![Lane 181, 905 km/h](preview/homes.jpg) |
| --- | --- | --- |
| ![Lane 236, somebody left a suitcase](preview/suitcase.jpg) | ![Lane 334, here the sun stands still](preview/sun.jpg) | ![Lane 409, the first morning](preview/morning.jpg) |

These pictures are screenshots from the browser viewer.

## The place

| Lanes | Speed | What is there |
| --- | --- | --- |
| 0 to 41 | 0 to 205 km/h | The yellow room. The building itself stands still |
| 42 to 109 | 210 to 545 km/h | Pool lanes, arcades and a roof of sliding slabs |
| 110 to 333 | 550 to 1,665 km/h | Streets of houses and living rooms with one wall, on brick, rugs, grass, tiles, wood and stone |
| 334 | 1,670 km/h | A row of chairs and tables. The sun stands still here |
| 335 to 399 | 1,675 to 1,995 km/h | It gets dark |
| 400 to 409 | 2,000 to 2,045 km/h | Stone, the shore and the first morning |

You can walk all the way in about three and a half minutes. Nothing is in the way for long, because whatever stands on the next lane is leaving. The walls of the yellow room are different. They belong to the building, so from lane 24 they rush past at 120 km/h and more. Press on, and you slip through the next opening.

The yellow room repeats every 24 m. Arcades, houses and furniture come again after 4 to 48 m, each kind at its own distance, so that the lanes have no ends and no two moments look the same.

## Files

| File | Contents |
| --- | --- |
| `room.glb` | 24 m of the yellow room with its floor, its ceiling and the wall with the way out. Put copies next to each other |
| `rides.glb` | Everything that stands on a lane, each piece once and at the origin: `arcade`, `slab`, `ladder`, `lounge`, `chair`, `house_1` to `house_4`, `room_1` to `room_3`, `seat`, `seat_clock`, `case`, `table`, `five_cups` |
| `rides.glb`, names with `_far` | The same piece for the distance, with a few hundred triangles |
| `rides.glb`, names with `_floor` | A patch of floor round the piece. Its `_LIGHT` is not light but a factor: how much darker or lighter the piece makes the floor. Draw it over the lane and multiply |
| `stone.glb` | The dark pebble with a white line that lies in the room, on the seam between lanes 1 and 2 |
| `textures/` | The surfaces, the numbers and seven skies |
| `scene.json` | The rules: speed of a lane, kind of floor of every lane, what rides where (`traffic`), boxes for the collision, the skies and the height of the sun along the way, and twelve places to look from |

There is no collision mesh. The ground is flat, and `rules.pieces` and `rules.walls` list simple boxes instead, because everything moves.

## How it moves

A point that starts at `x` on lane `n` is at `x - n * speed * t` after `t` seconds, with `rules.speed` in metres a second. At 2,045 km/h numbers grow quickly and 32-bit floats lose the millimetres. So the viewer never moves the walker along the lanes. It keeps one number in double precision for the way travelled, and draws every lane where it is relative to the walker. Everything printed on a lane repeats within 4 m, so the floor only needs `offset % 4`.

Floors that run at another speed than yours are smeared along the lane by the distance they cover in 1/90 second. Without that, the eye sees them run backwards.

## Light

The light is stored in the corners of the meshes as `_LIGHT`, as a cube root: `light = value * value * value * 8`, linear, one number for each colour. In `room.glb` it is the light of the lamps and of the way out. In `rides.glb` it is only the light of the sky, for the height of the sun in `rules.pieces`. Under another sky, multiply it by `ground` of that sky over `ground` of the piece. The sun itself is **not** in the stored light. Use a real light with shadows.

The seven skies are upper half-spheres. The bottom line is the horizon, the top line is straight up, and the sun is a quarter of the way from the left. `most` in `scene.json` is the value of white, and the pictures are stored with a power of 1/2.4.

## Engine notes

- **three.js**: [`viewer/rooms/`](../../viewer/rooms/) is the whole walker with light, water and sound. The rule of this map is in [`viewer/rooms/laws/lanes.js`](../../viewer/rooms/laws/lanes.js).
- **Godot 4**: make static bodies from the boxes in `scene.json`.
- **Unity, Unreal**: use the boxes in `scene.json` as colliders. Both import `_LIGHT` only with a small import script.
- **Blender**: import the files. The pieces of `rides.glb` all stand at the origin.

## What has been checked

- **Walking** with simulated keys in the viewer: from lane 0 to the shore beyond lane 409 in 290 seconds, with a step to the side wherever a house or a sofa stood on the same lane. Standing on lane 10 for two seconds moves you by exactly the way of the lane.
- **Looks**: twelve places next to the film.
- **Files**: the Khronos glTF validator finds no errors in the three GLB files.
- **Speed**: on a desktop graphics card (RTX A4000) a picture of 1920 x 1080 took 5 to 11 ms. The busiest place draws about 2.5 million triangles in 280 draw calls, shadows and reflections included.
- Blender, Godot, Unity and Unreal were not tried.

## Not in the map

In one scene of the film the walker is smaller than a grain of sand, and the pebble is half a mile long. That is a trick of the camera. In the map the pebble is 15 cm long.

## Building it from source

`source/` holds the scripts that build the meshes, calculate the light and write these files. `light.py` is a small light baker that needs only NumPy and Numba, and can be used for other scenes. Some of the pictures and models the scripts start from are not included, so they are here to read and to reuse, and not to run as they are.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
