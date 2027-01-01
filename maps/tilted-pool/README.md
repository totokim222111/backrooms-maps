# The Tilted Pool

An indoor pool where every door leads to a room that leans five degrees more than the last one. The water never does. At 30 degrees the loungers have slid into it, at 60 you walk along a handrail, at 90 the floor is a wall and the pool is a well. The numbers beside the doors are correct.

[Watch the film on MUSE MODE](https://www.youtube.com/watch?v=FNmua4FuYPM)

| ![The first room, which is level](preview/0.jpg) | ![The hall of columns at 15 degrees](preview/15.jpg) | ![The balls at 35 degrees, all on one side](preview/35.jpg) |
| --- | --- | --- |
| ![The narrow room at 45 degrees, half a pool below and half a pool above](preview/45.jpg) | ![The long pool at 60 degrees, seen along the handrail](preview/60.jpg) | ![The last room, 120 degrees](preview/120.jpg) |

These pictures are screenshots from the browser viewer.

## The place

25 rooms in one line, 300 m long. Each is turned five degrees further around the line that goes through the doors, which is the Z axis. Room `n` is turned by `5 * n` degrees, from 0 to 120. The walker of the film stops at 95.

| Rooms | What they are |
| --- | --- |
| 0°, 5°, 10° | The pool with a chair, a yellow sign and a ball. The first things have moved |
| 15°, 20° | A hall of columns and a yellow vault |
| 25° | The children's pool |
| 30°, 35° | The loungers in the water, then the balls |
| 40°, 45°, 50° | Wet floor, half way, and the showers that somebody left on |
| 55°, 60° | The slide, and the long pool with its handrail |
| 65° | A round pipe. Its doors lie 75 cm above the bottom, with two steps on each side |
| 70°, 75° | The diving tower, and a chair on the wall |
| 80°, 85° | The closed pool, and footprints |
| 90° | The floor is a wall, and the pool is a well |
| 95° to 120° | What one sees from there through the open doors |

## Files

| File | Contents |
| --- | --- |
| `room_00.glb` to `room_24.glb` | The rooms, all in their places. The node `room_07` is the building with its light, `water_07` its water. Every other node is one thing that lies where it came to rest |
| `room_00_collision.glb` to `room_24_collision.glb` | Simple shapes for walking, with loungers and chairs |
| `textures/` | Tiles, signs and numbers, shared by all rooms |
| `scene.json` | For every room: its box, height of the water, lamps, haze, brightness. Also nine places to look from |
| `film_path.json` | The way of the camera in the film, four places for every second: position, direction, up, and the width of the view |

## The rule

The water is level in the world, so its height is one number: `water` in `scene.json`, along the Y axis. The floor of room `n` has this direction up:

```js
const a = 5 * n * Math.PI / 180;
const up = [Math.sin(a), Math.cos(a), 0];       // the floor leans, the water does not
```

In the film one walks with the gravity of the world and holds on to things. That is no fun for a player beyond 45 degrees, so the viewer lets down follow the floor, halfway turned in every door. Press G and down is where the water says. The five degrees from door to door are small enough to walk over.

## Light

The light was calculated for the film and is stored in the corners of the meshes as `_LIGHT`, as a cube root: `light = value * value * value * 8`, linear, one number for each colour. Things that stand in many places carry one light each in `extras.light` of their node. Colours are in `COLOR_0`, linear. In `extras` of a material `deep` is the colour of deep water, `see` how much one sees of a clear thing itself, `f0` how much it reflects straight on.

Reflections are up to the engine. The viewer takes three small cube pictures in every room when it loads, and adds the highlights of the eight strongest lamps.

## Engine notes

- **three.js**: [`viewer/rooms/`](../../viewer/rooms/) is the whole walker with light, water and sound. The rule of this map is in [`viewer/rooms/laws/tilt.js`](../../viewer/rooms/laws/tilt.js).
- **Godot 4**: the collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision files as mesh colliders. Both import `_LIGHT` only with a small import script. Without it, place lights from the `lamps` in `scene.json`.
- **Blender**: import the files. `scene.json` says where each one stands.

## What has been checked

- **Walking** with simulated keys in the viewer: from the first to the last room through all 24 doors.
- **Files**: the Khronos glTF validator finds no errors in the 50 GLB files. It warns that the normal maps come without tangents, which every engine makes by itself.
- **Speed**: on a desktop graphics card (RTX A4000) a picture of 1280 x 720 took 4 to 30 ms, with 33 to 118 draw calls.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV and cffi, Node.js with `meshoptimizer` (set `MESHOPT` to its folder), and for the light a graphics card with ray tracing (Vulkan ray queries) and `glslangValidator` (set `GLSLANG` to its path). Made on Windows, with its fonts. Start in the `source/` folder of a full copy of this repository, because some textures come from other maps.

```sh
python tex.py            # tiles, signs, numbers
python prep.py           # the rooms
python bake.py 24        # light, needs the graphics card
python export.py         # the GLB files, collision, scene.json
```

The steps were not run again from this folder after the export. The things lie where the physics of the film left them. That result is not stored here, so `export.py` needs `sim.py` to run first.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
