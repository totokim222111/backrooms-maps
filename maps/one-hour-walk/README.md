# The One Hour Walk

Twelve places in a ring, each 110 metres square, and one armchair in every one of them. You leave the first chair, walk for an hour, and come back to it. Yellow rooms, endless corridors, a hall that sinks, water on the floor, one lamp at a time in the dark, an office without people, stairs that go down on all sides, and rooms where the ceiling is the floor.

It is the building of a one-hour film without a cut. The path of its camera is in the map too.

| ![Yellow rooms](preview/rooms.jpg) | ![Water between the pillars, and a chair on an island](preview/island.jpg) |
| --- | --- |
| ![The hall without a ceiling](preview/atrium.jpg) | ![One lamp, one chair](preview/night.jpg) |
| ![The long corridor](preview/corridor.jpg) | ![Office hours](preview/cubicles.jpg) |
| ![The hall that sinks](preview/pit.jpg) | ![The lamps are in the floor](preview/ceiling_walk.jpg) |

These pictures are screenshots from the browser viewer.

## The places

![The twelve places from above, seen by the light on their floors](preview/plan.jpg)

| No. | Place | What is there |
| --- | --- | --- |
| 1 | The first chair | Yellow rooms, 712 lamps, door after door. The walk begins and ends here |
| 2 | Corridors | A grid of long corridors with rooms between them. You can look 99 m ahead |
| 3 | The hall that sinks | One hall, 7.2 m high. In the middle the floor goes down 2.4 m, step by step, to the chair |
| 4 | Failing lamps | Rooms where most lamps are dead. Some of the others come and go, in three groups |
| 5 | Wet floor | 11 cm of still water between walls and pillars |
| 6 | Low ceiling, then none at all | A maze 2 m high, and in it a hall that goes up 30 m, ring after ring of lamps |
| 7 | One lamp at a time | Dark, with 22 lamps. The one above the chair goes out when you come close, and another comes on far away |
| 8 | Office hours | A white office, row after row of cubicles with desks and screens, a polished floor, and nobody |
| 9 | Going down | Steps on all four sides, 8.8 m down |
| 10 | Upside down | Lamps and ceiling tiles are under your feet, the carpet is above you, and so is the chair |
| 11 | The flooded hall | Pillars 6 m high in 35 cm of water, and an island |
| 12 | The way back | It looks like the first place |

Between two places there is a passage with two turns, so neither can be seen from the other. That is where a game can load the next one.

## Files

| File | Contents |
| --- | --- |
| `one_hour_walk.glb` | The whole building, 631,434 triangles, textures inside (63.5 MB). One node per place, `zone_01` to `zone_12`, and in it 4 x 4 pieces per material, `z05_c03_carpet` and so on |
| `one_hour_walk_collision.glb` | Floors, walls and ceilings merged to 72,178 triangles, per place. Steps and door sills have slopes, so a capsule walks over them |
| `light/zone_NN.png` | Baked light of a place for the second UV set, 4096 x 4096. sRGB, times `scale` in `scene.json` |
| `light/zone_NN_dir.png` | Where that light comes from, for normal maps |
| `light/zone_NN_groups.png` | Places 2, 4, 5, 7 and 8 only: the light of the lamps that flicker, one group per colour channel |
| `props/armchair.glb` | The chair on its own, 11,116 triangles |
| `textures/` | Eleven tiling materials and two mouldings: colour, normal, and occlusion, roughness and metalness |
| `plan/floor.png`, `plan/ceiling.png` | The building as a height map with cells of 0.2 m, for path finding, maps and line of sight |
| `film/walk.bin`, `film/walk.json` | The camera of the film, one hour, eight times a second |
| `scene.json` | Places, spawn points, chairs, water levels, fog, 5,301 lamps, view points |

## Light

Every texel holds what a white surface would look like there: the light of the lamps with soft shadows, three more bounces, the dark of corners, and stains. Multiply it with the base colour. In three.js:

```js
const light = await new THREE.TextureLoader().loadAsync('light/zone_01.png');
light.flipY = false; light.channel = 1; light.colorSpace = THREE.SRGBColorSpace;
material.lightMap = light;
material.lightMapIntensity = Math.PI * place.scale;
```

- **Lamps that fail**: `lamp_groups` in `scene.json` says which channel of the groups picture belongs to which number, and what colour that light has. The lamps have the number at the end of their node name, for example `z07_c09_lamp_group71`. Add `tint * channel * groups_scale * brightness` to the baked light, and give the lamps of the group the same brightness.
- **Direction**: `(rgb * 255 - 128) / 127` is a direction in world space, longer where the light comes from one side only. `shaders.js` of the viewer shows how to use it with a normal map.
- **The armchairs** in the big file have no second UV set. They carry their light in the vertex attribute `_LIGHT`, so leave the nodes `*_armchair` out of the lines above.
- **Brightness**: the places are as different as they are in the film. `exposure` in `scene.json` is a good start for each of them, and `meter` holds the numbers for an automatic one.

## Using it in a game

- One place is 110 x 110 m and stands on its own. Load the nodes `zone_NN`, or cut the file apart in Blender. Only the current place and its two neighbours need their light.
- `ring` is the order of the places. Walk through all of them and you are back at the start.
- Water is a flat sheet, the nodes `*_water`. `water` in `scene.json` is its level. The floor is below it, so feet get wet.
- The shut doors are part of the walls.
- The film goes from 1 to 12 and back to the first chair, 3,627 m. Following `film/walk.bin` on foot with the collision file works all the way.

## Engine notes

- **Godot 4**: the collision nodes end in `-colonly`, which the importer turns into static bodies.
- **Unity, Unreal**: use the collision file as mesh colliders. The glTF importers ignore `_LIGHT`, so light the chairs with a probe.
- **three.js**: [`viewer/one-hour-walk/`](../../viewer/one-hour-walk/) is the walker of this map: light per place, water and polished floor with reflections, failing lamps, automatic exposure, and sound made while you walk.

## What has been checked

- The Khronos glTF validator finds no errors in the three `.glb` files. Its 61 warnings are about tangents, which engines make on their own.
- 8,160 pictures from random points with a bright green backdrop: no gap in the walls, floors, ceilings or furniture larger than a few pixels.
- 120 random walks with the viewer's collision, 4.3 km through all twelve places: no step ended inside a wall or below a floor. The whole way of the film also works on foot.
- The big file with one sheet of light was opened in plain three.js with the lines above and nothing else.
- It has been tested in three.js 0.180 only. The notes on Godot, Unity and Unreal come from their importers' rules, not from a test.

## Building it from source

The scripts are in `source/`, and they run in that folder with numpy, scipy, scikit-image, OpenCV and numba:

```
python world.py                       the building on a grid of 0.2 m, and the way through it
python tiles.py stains                the picture of stains and dirt
mkdir out
python mesh.py
python chair.py
python light.py 1 2 3 4 5 6 7 8 9 10 11 12
cp -r ../textures out/textures        export.py puts them into the .glb files
python export.py glb solid light props walk plan scene
```

The light is calculated on the processor and takes about two minutes per place. `surfaces.py` makes the textures and does not run as it is, because the generated source pictures are left out to keep the repository small. Use the finished `textures/`, or make new pictures from the prompts in `source/pictures.json` and run `tiles.py`.

## Credits

See [CREDITS.md](CREDITS.md).
