# Each Room Is One Year

One living room for every New Year's Eve from 1990 to 2027. The first one belongs to a child of five and is 21 metres long. Every year after that is a smaller part of the life so far, so every room is shorter than the one before. At the age of 41 it is two and a half metres. Behind the last door somebody new has just been born, and the room is 105 metres long.

[Watch the film on MUSE MODE](https://www.youtube.com/watch?v=OYtM6DykM9o)

| ![1990, five years old](preview/first.jpg) | ![1994, nine years old](preview/suitcase.jpg) | ![1999, fourteen](preview/teen.jpg) |
| --- | --- | --- |
| ![2010, twenty-five](preview/work.jpg) | ![2026, two and a half metres](preview/short.jpg) | ![2027, somebody new](preview/new.jpg) |

These pictures are screenshots from the browser viewer.

## The place

38 rooms in one line, 338 m from the first door to the last. Every room is 4.6 m wide and 2.7 m high, the doorways are 1.1 x 2.1 m and all open. The windows are on the left, the sofa is on the right.

| New Year | Age | Length of the room |
| --- | --- | --- |
| 1990 | 5 | 21 m |
| 1995 | 10 | 10.5 m |
| 2000 | 15 | 7 m |
| 2005 | 20 | 5.2 m |
| 2010 | 25 | 4.2 m |
| 2016 | 31 | 3.4 m |
| 2021 | 36 | 2.9 m |
| 2026 | 41 | 2.6 m |
| 2027 | 1, somebody new | 105 m |

The length of a room is `105 / age` metres. That is an old observation about time: a year is a fifth of everything when you are five, and a fortieth when you are forty.

Other things change as well. The wallpaper goes from yellow to flowers, to stripes and to white paint. The balloons and the drawings stop at some point. There are seven cups on the first table and one on the last. The pencil marks on the door frames grow with the child until 2003. And it is always midnight, until the last room, where it is morning.

## Files

| File | Contents |
| --- | --- |
| `room_1990.glb` to `room_2027.glb` | One room each, in its final place, so that all 38 loaded together are the house |
| `room_<year>_collision.glb` | The simple shape for walking |
| `line.glb` | Every room once more in about 2,700 triangles and one material, as `line_<year>`. For the far end of the row, because one can look through all the doors at once |
| `textures/` | Wallpaper, carpets, the town outside by night and in the morning, the televisions, the drawings |
| `scene.json` | For every room: year, length, light of the air, lamps, which rooms can be seen from there, and twelve places to look from |

Load the room you are in with the next few, and show `line_<year>` for the others. All rooms together have about 950,000 triangles.

## Light

Everything that falls on a surface is stored in the corners: `_LIGHT` is the light of the lamps and of the sky, and `_LIGHT_OUT` is one white flash of fireworks outside. Add the second one, times the colour of the burst, whenever something explodes:

```glsl
vec3 light = pow(_LIGHT.rgb, vec3(3.0))*8.0 + flash*pow(_LIGHT_OUT.rgb, vec3(3.0))*8.0;
```

The low sun of 2027 is **not** in the stored light. It is in `scene.json` as `sky.sun`, for a real light with shadows, so that the bars on the carpet stay sharp.

The window panes (`night` and `dawn`) show a picture by direction, like a view that is far away, and not by their own coordinates. In `extras.view` are the height of the horizon in the picture, how many degrees it is high and wide, and its strength. In an engine without such a material, put the picture on a large plane outside the windows.

## The eyes

Somebody who walks here sees the first room from 1.00 m, grows with the pencil marks up to 1.66 m in 2006, and looks at the last room from 0.56 m. `rules.eyes` in `scene.json` lists the heights along the way. The body for the collision stays the same.

## Engine notes

- **three.js**: [`viewer/rooms/`](../../viewer/rooms/) is the whole walker with light, water and sound. The rule of this map is in [`viewer/rooms/laws/years.js`](../../viewer/rooms/laws/years.js).
- **Godot 4**: the collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision files as mesh colliders. Both import `_LIGHT` only with a small import script. Without it, place lights from the `lamps` in `scene.json`.
- **Blender**: import the files. `scene.json` says where each one stands.

## What has been checked

- **Walking** with simulated keys in the viewer: from the first door to the last through all 38 rooms, back again for 90 m, and against the walls, the windows, the sofa, the television and both closed doors.
- **Looks**: eight places next to the film.
- **Files**: the Khronos glTF validator finds no errors in the 77 GLB files.
- **Speed**: on a desktop graphics card (RTX A4000) a picture of 1920 x 1080 took 3 to 10 ms. The busiest place draws about 300,000 triangles in 320 draw calls.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

`source/` holds the script that turns the baked rooms into these files, and the script that bakes the light in Blender. The Blender scene of the film and the baked data (about 200 MB) are not included, so the scripts are here to read and to reuse, and not to run as they are.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
