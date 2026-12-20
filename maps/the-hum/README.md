# The Hum

An endless office with yellow wallpaper. The lamps hum, and what can be heard is real. When the hum stops, the place is only drawn: gouache walls, brown outlines, twelve pictures a second. Every step sends a ring over the floor, and inside the ring the carpet is a carpet again for a moment. Something stands between the pillars that makes no sound.

| ![The hall while the lamps hum](preview/hall.jpg) | ![One clap in the silence](preview/clap.jpg) |
| --- | --- |
| ![The hall when nothing can be heard](preview/silent.jpg) | ![The one without a sound](preview/ink.jpg) |
| ![The corridor, in three times at once](preview/corridor.jpg) | ![The window](preview/window.jpg) |
| ![The room has folded open](preview/hollow.jpg) | ![Every sound has a colour](preview/colours.jpg) |

These pictures are screenshots from the browser viewer.

## The place

| Part | What is there |
| --- | --- |
| The hall | 62 x 72 m, 2.7 m high, 255 lamps, pillars and partitions, wallpaper that peels off, one door that matters |
| The corridor | 43 m behind that door. Every sound in it moves the border between four times: drawn, photographed, flooded at night, and dark. You meet yourself in the others |
| The room | 6 x 6 m with a window. Three walls and the ceiling are hinged. They open like a paper model |
| The hollow | What is behind the window: one leaf of office, 28.8 x 14.4 m, used 176 times and folded like an accordion. On the far side stands the same room with you in it. The hollow closes until both windows are one |
| The way out | Through the door of the other room, into the hall. It is the first hall, so the walk never ends |

## Files

| File | Contents |
| --- | --- |
| `the_hum.glb` | Hall, corridor, room, door and the leaf of the hollow. 53,784 triangles, 15 nodes, textures inside (15 MB) |
| `the_hum_lines.glb` | The edges an artist would draw, as line segments with the same nodes |
| `the_hum_collision.glb` | Boxes for walls, pillars, floor and ceiling |
| `light/*.exr` | Baked light for the second UV set, linear half float. `light/*.gz` is the same with a contact term, packed for the viewer |
| `waves/waves.js`, `waves/waves.glsl` | The rule of the map for use in other games: a list of sounds, and how real a point is right now |
| `props/walker.glb` | A man in a raincoat with 13 bones and the clips `walk`, `stand` and `raise_hand` |
| `props/silent_one.glb`, `hand.glb`, `leg.glb` | The figure without a sound, and what you see of yourself in the film |
| `textures/` | Wallpaper, carpet and ceiling tile, each photographed and painted on the same layout, with normal maps |
| `film/` | The whole film as a function of time, and its sound |
| `scene.json` | Dimensions, spawn point, hinges, lamps, boxes |

## Two looks in one file

Every surface has two materials, switched with `KHR_materials_variants`: `heard` is an ordinary PBR material, `drawn` is an unlit painting. Both use the same UVs, so a motif on the wallpaper stays where it is when the look changes.

To blend them per pixel, ask the waves:

```js
import { Waves } from './waves/waves.js';
const waves = new Waves({ speed: 3.2 });
waves.add([x, y, z], { reach: 9.5, hold: 1.1 });  // a step
waves.step(dt);
waves.at([x, y, z]);                              // 0 drawn, 1 real. Use it for monsters, locks, sound volume
Object.assign(material.uniforms, waves.uniforms());
```

```glsl
vec4 ring; float real = heard(worldPosition, ring);
color = mix(drawn, photographed, real) + ring.rgb;
```

## Two places in one spot

The corridor and the room stand where the hall goes on behind its wall. Walk around the wall and there is hall. Walk through the door and there is a corridor. Nothing is moved or swapped for this, the files have both in their place:

- While the player is in the hall, use the collision nodes `hall_*`. Draw `corridor`, `room` and the hollow only where the line of sight goes through the door.
- When the player crosses z = -15.75 through the door from the front, switch to `corr_*` and `room_*` and hide what `hall` has behind z = -15.88. Crossing back switches back.
- If you do not want the trick, move `corridor` and `room` away from the hall and put a teleporter in the door.

`solids()` and `enter()` in [`viewer/the-hum/place.js`](../../viewer/the-hum/place.js) are the whole rule in a few lines.

## Moving parts

- **Door**: node `door`, origin on the hinge.
- **Room**: the nodes `room_north`, `room_east`, `room_west` and `room_ceil` have their origin on their hinge. `scene.json` has axis and angle.
- **Hollow**: node `leaf`, parked beside the map at x = 60. `hollow()` in [`viewer/the-hum/place.js`](../../viewer/the-hum/place.js) returns the 176 positions for any state between open and closed. Use instancing.
- **Endless walk**: when you have gone through the last doorway, subtract `loop.offset` from your position.

## Light

The EXR files hold irradiance divided by pi. Multiply them with the base colour. In three.js set them as `lightMap` with `channel = 1` and `lightMapIntensity = Math.PI`, and because `EXRLoader` reads pictures from the bottom up, also set `texture.repeat.y = -1` and `texture.offset.y = 1`. The other engines need no flip. The lamps of the hall go out in rows along z in the film; in the viewer the drawn world simply takes over from the far end.

## Engine notes

- **three.js, Babylon.js**: both read material variants. [`viewer/the-hum/`](../../viewer/the-hum/) does not use a library: it is the WebGL2 renderer of the film with a walker, sound made while you walk, and temporal antialiasing.
- **Godot 4**: collision nodes end in `-colonly`, which the importer turns into static bodies. Godot shows the `heard` look and ignores the variants.
- **Unity, Unreal**: use the collision file as mesh colliders.

## What has been checked

- All seven `.glb` files pass the Khronos glTF validator without errors.
- The published files were opened with plain three.js 0.180: both looks, the baked light, the collision boxes, the hinges and the clips of the walker.
- 420 random walks of 25 to 60 seconds with the collision boxes of `scene.json`, through the hall, the corridor, the folding room and 160 times out of its last door: nobody got through a wall.
- The browser viewer was run in Chrome on an NVIDIA RTX A4000, once round the whole loop with real key presses, without errors. At 1920 x 1080 a picture takes 6 to 17 milliseconds. From a local server it starts after about 4 seconds.
- The files have not been opened in Godot, Unity or Unreal yet.

## Building it from source

The scripts in `source/` run in this order: `motif.py`, `build.py`, `cut.py`, `tex.py`, `bake.py` in Blender 5.2, `pack.py`, `people.py`, then `game/export.py`. `sound.py` makes the sound of the film from numbers alone. They do not run as they are, because the generated source pictures are left out to keep the repository small. Their prompts are in `source/pictures.json`. All measures are plain numbers in `source/dim.py`.

## Credits

See [CREDITS.md](CREDITS.md).
