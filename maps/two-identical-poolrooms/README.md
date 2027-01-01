# Two Identical Poolrooms

Two poolrooms side by side, with the same water, the same ball and the same lamps. Only what is behind the outer door is different. One room stands still in a quiet hall, the other rises in a shaft. One leans on a slope, the other speeds up. One floats among lost rooms, the other falls down a well. The last two are dark and heavy, and one of them has stars behind the window. The corridor behind the last pair leads back to the first.

[Watch the film on MUSE MODE](https://www.youtube.com/watch?v=aiCNsdYESV8)

| ![The corridor in front of the twins](preview/corridor.jpg) | ![Room A of the first pair with its door open](preview/twins.jpg) | ![The same room, but it rises in a shaft](preview/lift.jpg) |
| --- | --- | --- |
| ![The leaning water of the second pair](preview/slope.jpg) | ![The third pair, where water floats](preview/floating.jpg) | ![The fourth pair with stars behind the window](preview/stars.jpg) |

These pictures are screenshots from the browser viewer.

## The place

Eight rooms of 8.4 x 9 x 3.6 m in four pairs. The rooms of a pair stand 9.2 m apart behind one corridor of 22 x 3 m. The pairs stand 22.7 m apart, and after the fourth one the first begins again, 90.8 m further on.

| Pair | Room A | Room B | The scale on the wall, 5 kg hanging on it |
| --- | --- | --- | --- |
| 1 Still water | stands in a quiet hall | rises in a shaft, faster and faster | 5 and 5.75 |
| 2 Leaning water, 30 degrees | part of a house on a slope | runs on rails, faster and faster | 5 and 5.77 |
| 3 Floating water | floats in the dark | falls down a well | 0 and 0 |
| 4 Dark water | races up the shaft | has only stars behind its window | 9.2 and 8 |

## Files

| File | Contents |
| --- | --- |
| `cell_A1.glb` to `cell_B4.glb` | The rooms. Node `room1_A1` is the building, `water_A1` the water, `leaf...` and `blade...` are the leaves of the outer door, everything else is one thing in the room |
| `cell_C1.glb` to `cell_C4.glb` | The corridors |
| `cell_..._collision.glb` | Simple shapes for walking |
| `outside.glb`, `places.json` | What is behind the doors: 41 pieces (32 poolrooms, rails, guides, a hall, parts of a house on a slope) and the places where they stand, seven worlds with up to 450 pieces each |
| `stars.glb` | 1,700 stars |
| `textures/` | Shared by all rooms |
| `scene.json` | For every room: where it stands, its box, its water as a plane (`water_normal`, `water`), lamps, haze, what is outside and what the scale says. `rules` has the speeds outside and the length after which each world repeats |

Every room is there twice as a file, so that you can change one of them. The building is the same to the last number.

## The rule

In a closed room nobody can tell whether it leans or speeds up. The water of the second pair leans by 30 degrees in both rooms, once because the house stands on a slope, once because the room speeds up with `9.81 * tan(30°) = 5.66 m/s²`. So nothing in the rooms moves. Only the world outside goes by:

```js
speed = Math.min(speed + rules.speed.B2[1] * dt, rules.speed.B2[2]); way += speed * dt;
outside.position.copy(rules.goes_by.grid.slice(0, 3)).multiplyScalar(-(way % rules.goes_by.grid[3]));   // it repeats after 72 m
```

The outer doors open by themselves when somebody has been in the room for a moment. E shuts them.

## Light

The light was calculated for the film and is stored in the corners of the meshes as `_LIGHT`, as a cube root: `light = value * value * value * 8`, linear, one number for each colour. Things that stand in many places carry one light each in `extras.light` of their node. Colours are in `COLOR_0`, linear. In `extras` of a material `deep` is the colour of deep water, `see` how much one sees of a clear thing itself, `f0` how much it reflects straight on. When an outer door opens, more light comes in. That part is stored apart as `_LIGHT_OUT` in the same way: `light = _LIGHT + open * _LIGHT_OUT`, with `open` from 0 to 1.

Reflections are up to the engine. The viewer takes three small cube pictures in every room when it loads, and adds the highlights of the eight strongest lamps.

## Engine notes

- **three.js**: [`viewer/rooms/`](../../viewer/rooms/) is the whole walker with light, water and sound. The rule of this map is in [`viewer/rooms/laws/twins.js`](../../viewer/rooms/laws/twins.js).
- **Godot 4**: the collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision files as mesh colliders. Both import `_LIGHT` only with a small import script. Without it, place lights from the `lamps` in `scene.json`.
- **Blender**: import the files. `scene.json` says where each one stands.

## What has been checked

- **Walking** with simulated keys in the viewer: into all eight rooms, round each pool side to the outer door and out again, and through the four corridors into the first one.
- **Files**: the Khronos glTF validator finds no errors in the 26 GLB files. It warns that the normal maps come without tangents, which every engine makes by itself.
- **Speed**: on a desktop graphics card (RTX A4000) a picture of 1280 x 720 took 7 to 40 ms. The third pair draws most, 900,000 triangles in 1,300 calls.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV and cffi, Node.js with `meshoptimizer` (set `MESHOPT` to its folder), and for the light a graphics card with ray tracing (Vulkan ray queries) and `glslangValidator` (set `GLSLANG` to its path). Made on Windows, with its fonts. Start in the `source/` folder of a full copy of this repository, because some textures come from other maps.

```sh
python tex.py            # tiles, signs, the dial
python prep.py           # the rooms and what is outside
python bake.py 32        # light, needs the graphics card
python export.py         # the GLB files, collision, scene.json
```

The steps were not run again from this folder after the export.

## Licence

[CC BY 4.0](../../LICENSE-CC-BY-4.0) for the map, [MIT](../../LICENSE-MIT) for the scripts and the viewer. See [CREDITS.md](CREDITS.md).
