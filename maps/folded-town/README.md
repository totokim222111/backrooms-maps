# The Folded Town

An ordinary street at dusk, with porch lights and a wet road. The dashed lines are where it folds. The next street stands up beside you, comes over as the sky, and comes down on the other side, until the town is closed. Behind it are four more folds, and every one leaves half of the space above your head.

[Watch the 6 minute walk on MUSE MODE](https://www.youtube.com/watch?v=xW1tOLeU5eM)

| ![1st Street before the first fold](preview/street.jpg) | ![The next street stands up](preview/first.jpg) |
| --- | --- |
| ![The road ahead stands up at 4th Street](preview/crossing.jpg) | ![The closed town](preview/closed.jpg) |
| ![The same street, seen from its ceiling](preview/ceiling.jpg) | ![5th Street, where the roofs grow into each other](preview/block.jpg) |
| ![6th Street, six metres high](preview/lane.jpg) | ![Behind 7th Street](preview/level0.jpg) |

These pictures are screenshots from the browser viewer.

## How it works

The town is one flat sheet of paper. You always walk on that sheet. A fold changes only where a part of the sheet lies in space, and "down" is always the paper under your feet. Nobody falls while a street folds, and every wall and every sky is a street that you can walk on.

- **Four folds are yours.** In the viewer they happen by themselves as you walk along 1st Street. With `F` and `G` you fold and unfold them yourself.
- **Once round the town.** After three folds the four streets are a closed ring. Cross the dashed line in the middle of each road, over the wall, the sky and the other wall, and you come back to where you started.
- **The other three folds were made before you came.** The space above you is 48 m high on 1st Street, then 24, 12, 6 and 3 m.
- **The red car** drives down 1st Street, turns right at the crossing and goes on up the standing street and over the sky. It waits when you stand in its way.
- **Somebody with an umbrella** stands in four places. You only ever see their back.
- **Two colours of lamps.** The half of the town that comes over you has cold lamps, the half you start on has warm ones. So you always know which side of the paper you are looking at.

## Files

| File | Contents |
| --- | --- |
| `fold.js` | The folds: where every piece lies, what is under your feet, and where every edge leads. No dependencies |
| `piece_block1.glb` to `piece_block4.glb` | Four blocks of 48 x 80 m (the fourth 48 x 60 m), 236,000 to 335,000 triangles each |
| `piece_low.glb`, `piece_high.glb` | 5th Street, and the half that hangs over it. The roofs fit into each other |
| `piece_cube.glb` | The house on the crease at 5th Street, with a room that has two floors at a right angle |
| `piece_arcade.glb` | 6th Street, a lane of 46 m |
| `piece_morph.glb` | 7th Street, where brick turns into wallpaper and asphalt into carpet |
| `far.glb` | All nine pieces once more with a quarter of the triangles, for everything farther than 26 m |
| `things.glb` | The seven street signs, and what stands in the streets: a sedan, a station wagon, a small red car, a hydrant, a mailbox, a sofa, an armchair and somebody with an umbrella. `prop_*` is the thing itself with 1,700 to 10,000 triangles, `shade_*` its soft shadow on the ground, `far_*` a car with 900 triangles for more than 34 m |
| `walls.json` | What one cannot walk through, and raised floors, as rectangles on each flat piece |
| `scene.json` | Start, places, eight named views, lamps, boxes, where the parked cars and the furniture stand, the way of the red car, and all materials |
| `sound/` | Wind, the town overhead, tubes, a street that folds, a town that opens |
| `textures/` | Pictures and normal maps |

One piece is used many times. The closed town at 4th Street is 32 pieces from only four blocks.

## fold.js

```js
import * as F from './fold.js';

const a = F.angles(2.5);              // two folds and a half
const S = F.sheets(a);

// what to draw: [name, matrix, cold lamps?]
for (const [name, m, cold] of F.pieces(a, 0, S)) draw(name, F.toGltf(m), cold);

// where a walker is: a place on the flat sheet
const M = F.matrixOf('right', a, S);
const feet = F.apply(M, [6, 30, 0]);  // in space
const up = F.turn(M, [0, 0, 1]);

// edges that are open now, and how a point is carried over
for (const e of F.exits('right', a, S)) console.log(e.to, e.side ? 'y' : 'x', e.at, e.carry([48, 30]));
```

`fold.js` counts z upwards, x across the street and y along it. `toGltf()` turns a matrix over to the y-up space of the GLB files.

`F.onPlace()` tells which pieces are under a walker and where on them. With that, `walls.json` works for every state of the folds, because the walls never move on the paper.

Near a dashed line the viewer lets the body lean over: half of the turn before the line, half behind it. Without that the picture jumps by 90 degrees.

## Light

The light is baked into the corners of the mesh, in three parts.

| Attribute | Light of |
| --- | --- |
| `_LIGHT.rgb` | windows and rooms, in colour |
| `_LIGHT.a` | street lamps, straight. Multiply by the colour 1.66, 0.80, 0.24 |
| `_LIGHT2.rgb` | street lamps, after it has bounced |
| `_LIGHT2.a` | how open the place is, from 0 to 1. Multiply it by the light of the sky |

The first three are stored as `light = value * value * value * 8`, the last one as it is. For the cold half of the town multiply both lamp parts by 0.5, 1.32, 4.0. The sky is not baked, because it goes away while the town folds.

Without a shader of your own, use the materials as they are and add lamps. They are ordinary glTF materials with textures, and the lamps are in `scene.json`: place on the piece, kind (1 street lamp, 0 bulb) and colour.

The things in `things.glb` have no baked lamps, only `_LIGHT2.a`, because the same car stands in many places. Light them with the lamps in `scene.json`. Their colours, bumps and roughness are ordinary glTF textures. In `parked`, `matrix` is the place on the piece (z up) and `tint` a colour from `tints` for the paint.

## Engine notes

- **three.js**: [`viewer/folded-town/`](../../viewer/folded-town/) is the whole town, with folding, walking, wet road, lamps in the mist and sound.
- The GLB files store their normals in bytes (`KHR_mesh_quantization`). three.js, Babylon.js, Godot 4 and Unity's glTFast read that.
- **Other engines**: `fold.js` is short and has no dependencies. It is meant to be translated.

## What has been checked

- **fold.js against the film's own geometry**: 253 pieces in 13 states, no difference above 0.01 mm.
- **Every edge**: a point carried over lands on the same place in space, in every state that was tried.
- **In the viewer, by a script**: the whole way from 1st Street to the end of the wallpaper, once round the closed town over all four sheets, from the roof along the ceiling down to 6th Street, folding and unfolding while standing on a wall, and all seven keys.
- **Speed**: 79 to 262 pictures a second at 1280 x 720 on an RTX A4000, measured in Chromium at the seven keys.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV, Numba, ModernGL, SoundFile and fast-simplification, FFmpeg, and Blender for the cars and the furniture. The light is calculated on the processor and takes some hours. Start in the `source/` folder.

```
python tex.py                                          # textures
python town.py block1 block2 block3 block4 low high    # the blocks and 5th Street
python inside.py cube arcade morph sign1 sign2 sign3 sign4 sign5 sign6 sign7
python tools/cbake.py block1 320 4                     # light, the same for every piece
python tools/clean_car.py car_sedan                    # straight borders between its paint, glass and chrome
blender -b -P game/props_blend.py -- car_sedan         # a light version of a thing (needs its model, see CREDITS.md)
python game/export.py                                  # glTF files
python game/collide.py                                 # walls.json
python sound.py                                        # wind, tubes, folds
python game/pack.py                                    # scene.json and sounds
```

## Credits

See [CREDITS.md](CREDITS.md).
