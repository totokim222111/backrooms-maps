# Three-Scale Hall

[Watch the 8 minute fall on MUSE MODE](https://www.youtube.com/watch?v=E8OTyxABHvk)

Rooms to fall through. There is a square hole in the carpet of a yellow corridor. You step in, sink slowly past boards and mist, and come out under the ceiling of another room: a shaft of bookshelves that grow while you fall, a hall of doors twenty-five times too large, the same corridor eight times over, each one decades older than the one above it, a room in which everything hangs in the air where it was let go, a black shaft hung with gilt frames that you can look into, a shaft of old blue shelves where broken things mend themselves, a corridor that stands on its end, or a flooded hall with a shoal of keys. Somewhere at the bottom there is another square hole. After every third room you are back in the yellow corridor, and it goes on. The other rooms come up once each before one of them comes again.

Every room begins and ends with the same piece of wooden shaft, so the rooms fit together in any order. The order is random, and fixed by a number in the address. It is the building of a one-take film, and more rooms can be added one folder at a time.

| ![The hole in the yellow corridor](preview/corridor.jpg) | ![Shelves that grow with depth](preview/shelves.jpg) |
| --- | --- |
| ![The table at the bottom of the shaft](preview/table.jpg) | ![A hall twenty-five times too large](preview/great_hall.jpg) |
| ![The seventh of eight storeys](preview/storeys.jpg) | ![A laid table hangs in the air of a large green room](preview/still_room.jpg) |
| ![Places behind gilt frames](preview/picture_shaft.jpg) | ![The frame that shows the shaft itself](preview/shaft_in_shaft.jpg) |
| ![A shaft of old blue shelves with a tall window](preview/blue_shelves.jpg) | ![A candle on the window sill at dusk](preview/candle.jpg) |
| ![A corridor that stands on its end, seen from above](preview/sideways_hall.jpg) | ![A hall more than half full of water](preview/flooded_hall.jpg) |
| ![A large key on the floor under the water](preview/under_water.jpg) | |

These pictures are screenshots from the browser viewer.

## The rooms

| Key | Room | What is there | Size | Triangles | Model |
| --- | --- | --- | --- | --- | --- |
| 1 | `corridor` | An office corridor with a hole in the carpet. The start, and the place to rest between two falls | 7 x 24 x 4 m | 45,786 | 2.6 MB |
| 2 | `shelves` | Bookshelves, cupboards, lamps and jars around a shaft 174 m deep. At the top a book is as large as a book, at the bottom it is twelve times that. The way out is the square hole at the very bottom | 52 x 52 x 176 m | 718,455 | 47.6 MB |
| 3 | `great-hall` | A hall of doors, twenty-five times too large, with a glass table. The way out is a hole in one floor tile. Behind the lock of one door there is a corridor of the usual size | 129 x 743 x 78 m | 293,999 | 15.7 MB |
| 4 | `eight-storeys` | The corridor eight times, one above the other: new, stained, peeling, wet, mossy, full of roots, full of sand, and bare studs | 8 x 27 x 28 m | 494,930 | 30.0 MB |
| 5 | `still-room` | A room at five times its size. A laid table, tea on its way out of a cup, two chairs, an umbrella, an open suitcase with its papers, books and a pocket watch hang in the air at their usual size, between drops of water. The way out is a missing floor tile | 21 x 63 x 15 m | 160,521 | 8.3 MB |
| 6 | `picture-shaft` | A black and gold shaft, 5.5 m wide and 37 m deep, hung with more than ninety gilt frames. Behind the frames are ten places, some of them more than once, and one frame shows the shaft itself. The way out leads through the largest frame, at the bottom, into a yellow corridor with a hole | 5.5 x 5.5 x 40 m, 56 m across with the places | 627,573 | 47.7 MB |
| 7 | `blue-shelves` | A shaft of blue painted shelves with one tall window in the evening light. On four ledges something has happened: a cup is broken, ink is spilled, books have fallen, a candle has burnt down. Come near, and it is undone. The way out is the hole in the boards at the bottom | 4 x 4 x 20 m | 476,263 | 32.8 MB |
| 8 | `sideways-hall` | A corridor that stands on its end. Its floor is one wall of the shaft, its ceiling the other, and doors, lamps, a laid tea table, a red curtain, an umbrella and a tall clock stick out of the walls. The way out is at its far end, straight down | 3 x 4 x 44 m | 281,573 | 16.5 MB |
| 9 | `flooded-hall` | A hall at five times its size, a little more than half full of clear water. An umbrella and a chair float on it, 54 brass keys swim round in it, and a key 6.5 m long lies beside the hole in the floor. The water ends in that hole like a pane of glass | 20 x 60 x 15 m, with a side room | 150,335 | 7.4 MB |

## In the browser

`viewer/index.html?map=three-scale-hall`

| Key | |
| --- | --- |
| W A S D, mouse | walk, and steer while you fall |
| Space | jump. Hold it in the air to float up, also back into the room above. Under water it takes you to the surface |
| Shift | run, or steer harder |
| 1 to 9 | go to that room of the list |
| P | fall the way the camera of the film falls, or stop |
| F | fly |
| R, M | back to the start, sound on or off |

In the address: `&seed=` a number or a word for the order of the rooms, `&room=3` to begin in the third room, `&scale=0.75` for a fixed picture size. Without a seed the viewer picks one and writes it into the address, so you can send somebody the same fall.

You can land and walk wherever there is a floor, and on many things: the table, the chairs, the umbrella and the suitcase of the still room, the ledges of the blue shelves, the umbrella and the clock that stick out of the wall of the sideways hall, the large key and the floating umbrella of the flooded hall. Under water you go where you look, slower than in the air, and sink a little when you do nothing. You cannot climb into the frames of the picture shaft. You never get hurt.

The first screen loads 10.6 MB. The other rooms follow in the background, 250 MB in all. Four rooms stay in memory.

## Files

| File | Contents |
| --- | --- |
| `scene.json` | List of rooms, spawn, order, view points |
| `connector/throat.glb`, `connector.json` | The piece of shaft between two rooms, and the numbers of the joint |
| `rooms/<name>/<name>.glb` | The room, light in the points. The empty nodes `entry` and `exit` are the two joints |
| `rooms/<name>/<name>_collision.glb` | A simple body: boxes and thinned-out walls, 7,083 to 106,094 triangles. One node, ending in `-colonly` |
| `rooms/<name>/room.json` | Joints, fall speed, lamps, fog, colour of the mist, size, and where there is any: water, movements, things that can be undone |
| `rooms/<name>/air.bin` | Light in the air, for things that move |
| `rooms/<name>/camera.bin` | The camera of the film, 24 times a second (not for the corridor) |
| `textures/` | `dusk.jpg`, the view behind the window of the blue shelves (3072 x 1728), 14 tiling materials (1024 x 1024), a black and gold wallpaper (2048 x 2048), the backs of the books, and seven storeys. `_color`, `_normal`, `_orm` (occlusion, roughness, metal) |
| `props/` | 21 single things without baked light: tea cup, teapot, jar, three books, an open book, two wall lamps, candle, ink bottle, chair, door with its hinge at x = 0, table with a cloth, red curtain on its rod, tall clock with a pendulum that swings (a node and an animation of that name), umbrella, umbrella upside down as a boat, open suitcase, small key (7 cm) and large key (6.5 m). 752 to 22,688 triangles, up to 0.9 MB each. `props.json` has their sizes |

The models share the pictures in `textures/`, so keep the folders as they are.

## The joint

Metres, Y up. This is all you need to build a room that fits.

- The shaft is **2.2 x 2.2 m** inside, square to the X and Z axes, and **7.8 m** long. Its own origin is the middle of the top opening, and it goes straight down.
- A room has its **way in at 0, 0, 0**: that is the middle of the lower opening of the shaft above it. Leave a hole of 2.2 x 2.2 m there, and nothing below it for a few metres.
- A room has its **way out** at `exit` in `room.json`: the middle of the top opening of the next shaft. `exit.turn` turns the next room about Y, in degrees. It is 0 in all rooms but `sideways-hall`, where it is -180.
- To add a room under another: `throat = exit`, `next room = exit + (0, -7.8, 0)`.
- **The exchange** takes place **2.7 m** below the top of the shaft. At that point the visitor falls straight down at **2 m/s**, and the only things to be seen are boards and mist. The mist closes the shaft from 6.0 to 7.75 m, and it opens when the visitor has gone through the joint. A second mist, 0.2 to 2.2 m below the top, closes it upwards. So only one room has to be there at any time, and two rooms may take up the same space.
- The light on the boards is the same everywhere (warm, `mist.color` in `connector.json`), so there is no step at the joint.

## The light

It was calculated by path tracing and is kept in the points of the models. There are no lightmaps.

- **`COLOR_0`** is the finished light: tint x light x brightness of the room, bent softly so that lamps do not burn out. The materials are `KHR_materials_unlit`, so the picture is right in every program that shows point colours. Nothing has to be set up.
- For your own shading there are three more attributes. **`_TINT`** (4 bytes, 0 to 1): colour of the thing, and how worn it is. **`_LIGHT`** (4 bytes): what a white surface would send back, linear, `rgb / 255 * 2^(a - 128)`. **`_SURFACE`** (4 bytes): size of the thing as `2^(x / 16 - 4)`, a random number, and marks for the viewer.
- With `_LIGHT` you can make the materials lit again: base colour x `_TINT` x `_LIGHT`, plus reflections from the lamps in `room.json`. The viewer does that.
- **`air.bin`** has the light in the air, half floats, for a player or a thing that falls beside you. The layout is in `room.json` under `air`.

## What was reduced

| | Film | Here |
| --- | --- | --- |
| Shaft | 228,328 | 47,694 |
| `corridor` | 314,344 | 45,786 |
| `shelves` | 5,340,518 | 718,455 |
| `great-hall` | 3,050,965 | 293,999 |
| `eight-storeys` | 2,924,410 | 494,930 |
| `still-room` | 4,221,724 | 160,521 |
| `picture-shaft` | 5,338,337 | 627,573 |
| `blue-shelves` | 2,404,042 | 476,263 |
| `sideways-hall` | 1,434,050 | 281,573 |
| `flooded-hall` | 1,361,230 | 150,335 |

The triangles were thinned out with meshoptimizer. Shapes were allowed to be 2 to 8 mm off at their usual size, and in proportion more on things that are too large. Large even surfaces kept most often 5 to 25 % of their triangles, because the light lives in the points. Narrow bevels are gone, and those edges are hard now. The stains, holes and moss of the old storeys and the gilding of the books were drawn into pictures. Paper that drifts through the shafts, dripping tea and air bubbles of the film are not in the map.

The film lets the still room grow while the camera falls through it. Here it has its last size from the start, the ceiling is closed round the way in, and the things hang closer together, so that you meet all of them in 15 m. About two thirds of the rain is left, and each drop has 8 to 80 triangles.

The places behind the frames are real rooms, not pictures, so they show in every program. A place that is seen in more than one frame is one mesh with several nodes, and so is the shaft inside the shaft. In `picture-shaft.glb` the nodes carry `extras.seen_through`: the box round the frames through which that place can be seen. Leave a node out while its box is not in view, and most of the triangles need not be drawn. In the film the shaft in the frame goes on without end; here it is there once.

## Things that move, and the water

**`blue-shelves`.** Each of the four events is in the file in both states, as separate named nodes:

| Event | As you find it | Undone | Seconds |
| --- | --- | --- | --- |
| cup | `cup_broken` | `cup_whole` | 10.3 |
| ink | `ink_spilled` | `ink_back` | 13.1 |
| books | `books_fallen` | `books_back` | 7.6 |
| candle | `candle_short` | `candle_tall` | 6.3 |

Both states are visible at first, so **hide one node of each pair**. The simplest use is a switch: hide the left one and show the right one. For the movement, keep the right one hidden and play the animation `cup`, `ink`, `books` or `candle` of the file once. It moves the pieces of the left node and ends exactly where the right one is. `room.json` has the four places under `events`. The viewer starts an event when the player is less than 2.7 m away, and makes it ready again when he is more than 7 m away. A fifth animation, `clock`, runs the hands backwards and can loop. The view behind the window is a picture on a card that stands 8 m behind it.

**`sideways-hall`.** Down is down: you fall along the corridor, its floor is a wall beside you, and you land on whatever sticks out of the walls, or on the end wall with the hole. Only the camera of the film rolls until the floor lies under it; press P to see it that way. The animation `pendulum` swings the pendulum of the clock, along the corridor, as if its own floor were still below.

**`flooded-hall`.** The water is one flat node, `water`, a plain transparent plane that can be seen from above and from below. Its height is `water.level` in `room.json` (-6.3), and the water reaches down to `water.bottom` (-15). It does not run out through the hole in the floor: below `water.bottom` there is air. Give it your own water material, a blue-green fog and slow swimming below the level, and falling above it. The viewer has waves, mirrors and light patterns; those are its own and not in the file. The keys are 54 nodes on one mesh. The animations `shoal` (48 s) and `drift` (16 s) can loop.

## Using it in a game

- Load the corridor, the shaft and the next room. Everything else can wait: from joint to joint it takes about 5 seconds through the corridor, 15 to 19 through the eight storeys, 10 to 14 through the still room, 17 to 18 through the picture shaft and the blue shelves, 21 through the sideways hall, 23 through the flooded hall, 31 through the great hall and 52 down the shelves, if nobody stops on the way.
- Pick the next room while the player is in the current one, and put it below `exit`. When the player passes the joint, move everything up by the same distance. The numbers stay small, and the fall never ends.
- Good falling speeds are in `room.json` (`fall_speed`, 1.5 to 4.2 m/s). In the last metres above a way out the viewer pulls the player gently over the hole and slows down to 2 m/s.
- A single room works on its own, too. Close the hole at `0, 0, 0` with a ceiling, or leave it as a skylight.

### Engine notes

- **three.js**: `GLTFLoader` shows the rooms as they are. For two rooms in a row:

```js
const room = (await loader.loadAsync('rooms/great-hall/great-hall.glb')).scene;
const throat = (await loader.loadAsync('connector/throat.glb')).scene;
const next = (await loader.loadAsync('rooms/shelves/shelves.glb')).scene;
const exit = room.getObjectByName('exit').position;
throat.position.copy(exit);
next.position.copy(exit).y -= 7.8;      // after sideways-hall also: throat.rotation.y = next.rotation.y = Math.PI
scene.add(room, throat, next);
```

- **Godot 4**: the collision node ends in `-colonly`, which the importer turns into a static body. Allow vertex colours as albedo if the rooms look grey.
- **Unity** (glTFast): use the collision file as a mesh collider that is not convex. Unlit materials and point colours are part of the format support.
- **Unreal**: the glTF importer reads point colours, but its unlit material may leave them out. Then multiply Vertex Color with the base colour texture and connect it to Emissive.
- The extra attributes that begin with `_` are left out by most importers. `COLOR_0` is enough.

### Adding a room to the viewer

1. Make `rooms/<name>/` with `<name>.glb`, `<name>_collision.glb`, `air.bin` and `room.json`, with the joints as above. The nine rooms here are examples.
2. Add one entry to `rooms` in `scene.json`: `name`, `title`, `folder`, `fall` (speed), `cell` (size of the collision grid in metres, about the size of a step up to a door).

The viewer, the order and the number keys (up to 9) take it from there.

## What has been checked

- The Khronos glTF validator finds no errors in the 41 `.glb` files. Its warnings are about tangents, which engines make on their own.
- A robot fell through 42 rooms with three seeds, every one of the nine at least three times, and never got stuck or lost.
- A second one walked, jumped and floated about without a plan for 69 minutes in all nine rooms. It never got out through a wall, a floor or a picture frame.
- A third one steered out of the shaft onto the table, the chair, the umbrella and the suitcase of the still room, and stood on each of them. In the last three rooms it stood on two ledges, on the umbrella and the clock that stick out of the wall, on the large key and on the floating umbrella.
- The four events were started by coming near, ran once, stayed as they were and were ready again after going away. In the water a player sinks, comes up with Space, and leaves through the hole in the floor.
- At the ways out of all nine rooms, and at all 42 pairs of rooms with one of the last three in them, the pictures just before and just after the exchange show no difference but the 2 cm of falling between them.
- The rooms, the shaft and the props were opened in plain three.js 0.180 with `GLTFLoader` and nothing else.
- Cost in the viewer at 1920 x 1080 along the path of the film camera: half of the time below 143,000 (`corridor`) to 481,000 (`sideways-hall`) triangles and 41 to 120 draw calls. The most is 1.5 million triangles and 632 calls, when you look straight down the shaft of shelves, and 1.8 million and 506 calls, when many frames of the picture shaft are in view. The processor needs 1 to 2 ms per frame.
- The frame time was measured on an RTX A4000 only while other programs used the same card. The best frames took 7 to 18 ms. The viewer makes its picture smaller when the frames take too long.
- Not tested: import into Godot, Unity and Unreal. The notes on them come from the rules of their importers. Other browsers than Chrome were not tried either.
- Nobody has yet measured the frame rate of the last three rooms on a free card, and the flooded hall draws the room twice for the mirror in the water.

Known flaws: china and jars show corners at the rim when you are very close, there is a thin dark line at one edge of the hole in the corridor, and the reflections on the wet storey are a little grainy. In the still room the lamps, the drops and the stream of tea show corners from close by. In the blue shelves moving things throw no shadow, and in the sideways hall the tea stands still in the air.

## Source

`source/` holds the scripts that made the files out of the scenes of the film. Those scenes take several gigabytes and are not included, so `export.py`, `atlas.py` and `textures.py` are there to be read. `props.py` runs as it is with Python, numpy, scipy and numba, and so does `check.py`.

## Credits

See [CREDITS.md](CREDITS.md). The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0), the scripts and the viewer under the [MIT License](../../LICENSE-MIT).
