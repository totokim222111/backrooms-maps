# The Ninety-Nine Kan

[Watch the nine minute walk on MUSE MODE](https://www.youtube.com/watch?v=oqiFXI8FSLU)

An old Korean house on the night of the winter solstice. The gate is open, every lamp is lit, there is a bowl of red bean porridge in every room, and nobody is there. You count the kan as you walk. After the painted shelves the same room comes ten times and somebody has been eating. Then every room is a tenth smaller than the last, until you crawl under the floor and come out in one single kan that was built for something else. Tradition says a private house could have ninety-nine kan and only the palace more. The hundredth has a throne in it.

A *kan* is the space between four posts, the old Korean unit for the size of a house. The law books of Joseon in fact set lower limits by rank, for example 10 kan for commoners. On the winter solstice, *dongji*, red bean porridge was placed in the rooms and smeared or sprinkled at the gate and on the walls to keep evil spirits out ([Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0016784)). The red marks in the map are porridge. The place itself is invented.

| ![The gate in the snow](preview/gate.jpg) | ![The veranda](preview/veranda.jpg) |
| --- | --- |
| ![The rooms in a row](preview/rooms.jpg) | ![The open hall and the court of the jars](preview/hall.jpg) |
| ![The painted shelves, one of them real](preview/shelves.jpg) | ![The last of the ten bowls](preview/bowls.jpg) |
| ![The shrinking rooms](preview/shrinking.jpg) | ![Under the floor](preview/under_floor.jpg) |
| ![The giant room](preview/giant.jpg) | ![The well](preview/well.jpg) |
| ![The hundredth kan](preview/throne.jpg) | ![The way back from the throne](preview/line.jpg) |

These pictures are screenshots from the browser viewer.

## The place

| Kan | Place | What is there | Measures |
| --- | --- | --- | --- |
| 1 | The gate | Plank doors standing open, two paper lamps, smears of porridge on the posts | 3 x 2.7 m |
| 2 to 9 | The veranda | Eight kan along a lit paper wall, a court in the snow, a persimmon tree with its last fruit | 22 m |
| 10 to 20 | The rooms | Eleven rooms in a row round a corner, with desks, screens, quilts, a brazier. In room 19 somebody outside wets the paper with a finger and looks in | 2.7 x 2.7 m each |
| 21 to 29 | The hall | Nine kan under one roof with crooked beams. Three doors hang from the eaves over the court of the jars, 99 of them | 8.1 x 8.1 m |
| 30 to 39 | The painted shelves | Ten kan with bookshelves painted on folding screens. One shelf is real | 27 m |
| 40 to 49 | The ten bowls | The same room ten times. The bowl is full in the first and empty in the last, and its spoon still swings | 27 m |
| 50 to 58 | The shrinking rooms | Every room is 0.9 times the last. Lamp, table and bowl keep their size | from 2.7 to 1.16 m |
| 59 to 66 | Under the floor | The space the smoke of the hearth went through: stone piers, light through the joints, steps overhead | 0.70 m high |
| 67 | The giant room | One kan with all its things, fourteen times as large | 37.8 x 37.8 m, 33 m high |
| 68 to 96 | The well | Seven floors of galleries round a small court with snow. The lamps go on one floor after the other | 10.8 x 10.8 m, 21 m high |
| 97 to 99 | The last rooms | Porridge on every wall. Each room goes dark behind you | 2.7 x 2.7 m each |
| 100 | The throne hall | Red columns, candles, a throne before a screen with sun, moon and five peaks. When you turn round, the way back is one straight line of ninety-nine rooms, and the lamps go out from the far end | 24 x 24.3 m |

The way from the gate to the throne is about 240 m long.

## Files

| File | Contents |
| --- | --- |
| `court_and_rooms.glb` | Gate, court, veranda, rooms, hall, court of the jars, roofs. 788,000 triangles (40 MB) |
| `gallery_and_small_rooms.glb` | Painted shelves, ten bowls, shrinking rooms. 97,000 triangles (11 MB) |
| `under_floor_and_giant_room.glb` | 33,000 triangles (7 MB) |
| `well_and_last_rooms.glb` | The well, the rooms 97 to 99 and the red doors. 151,000 triangles (17 MB) |
| `throne.glb` | The throne hall. 98,000 triangles (11 MB) |
| `ninety_nine_kan_collision.glb` | 953 boxes for walls, floors, ceilings and things. The nodes `lift0` to `lift2` and `royal` belong to the doors, `line` is one room of the endless line, `border` closes the open snow |
| `props/` | Bowl of porridge with spoon, empty bowl, tray table, paper floor lamp, candle stand, four folding screens, blanket chest with quilts, brazier, jar with snow, paper door leaf, and `room_module.glb`, one room of the endless line. Each has its own origin on the floor |
| `textures/` | The surfaces as colour, normal (green up) and occlusion-roughness-metal, and the paintings. `surfaces.json` says how many metres one repeat covers |
| `scene.json` | Twelve starting points, all hundred kan with number, centre and size, doors, lamps, bowls and how full they are, the endless line, the places with snow |
| `film/` | What the browser viewer loads: the shapes with the light in full detail, in one packed file for each zone, the same collision boxes as numbers, the pictures |

All five map files share one origin, so they fit together when you load them side by side. The pieces are separate nodes under one node for each zone.

## The light

The light of paper, lamps, candles and sky is baked into the corners of the meshes (`COLOR_0`).

- **The look of the film**: use an unlit material, texture times vertex colour. In three.js that is `MeshBasicMaterial` with `map` and `vertexColors`, in Godot `Unshaded` with *Vertex Color > Use as Albedo*.
- **Your own light**: ignore `COLOR_0`. The materials hold colour, normal and roughness, glowing paper and lamps are emissive materials. `paper_lamps` and `candles` in `scene.json` say where lights belong.
- Do not add the two together: with `COLOR_0` on, a lit material counts the light twice.

Every zone is exposed for itself, as the eye does it. With `k` from `light.k` in `scene.json` the light of the film is `-ln(1 - COLOR_0) / (1.5 k)` for each colour. The glowing paper never uses a `k` above 1.2, or it would lose its warm colour.

## Things to use in a game

- **Count to one hundred.** `kan` in `scene.json` gives every kan its number and outline. Show the number of the kan the player stands in and the highest one so far.
- **The spoon that still swings.** `spoon` in the tenth bowl is a node with its hinge as origin: `13 sin(6.4 t) exp(-0.42 t)` degrees.
- **Doors that fall.** `lift0` to `lift2` hang from the eaves of the hall. Turned by -90 degrees around x they are up, at 0 they are shut.
- **Rooms that shrink.** A player of 1.7 m has to crouch from room 52 on and crawls from room 58. The collision fits a player with a radius of 0.25 m who can make himself 0.55 m low and climbs steps of 0.36 m.
- **A way back that is another way.** `endless_line` in `scene.json`: while the player does not see the door of the throne hall, take the house away and draw 99 copies of `room_module.glb`. When he turns round, put them out one after the other. `lamps_out` holds the pauses.

The slope down to the flue is a little steeper in the collision file than the one you see, so that a crouching player fits under the lintel.

## Build it again

The scripts in `source/` are plain Python with numpy, scipy and Pillow. `plan.py` says where every kan stands, `house.py` builds the house, `parts.py` the doors, walls and things, `hanok.py` the roofs, `trees.py` the tree.

```
cd source
python bake.py          # the light, needs embreex, about ten minutes on 12 cores. Can be left out
python pack.py          # shapes and light -> film/pack, only after bake.py
python textures.py      # textures/
python export.py        # the GLB files and props/. With "npm install meshoptimizer" it leaves out triangles nobody needs
python collision.py
python scene.py
python walk_test.py     # walks through the collision file and looks for walls in the way
```

Without `bake.py` and `pack.py` the light is taken from `film/pack`.

## Walk in a browser

`http://localhost:8000/viewer/?map=ninety-nine-kan`. It loads 22 MB at the start and 12 MB more in the background, and needs a desktop graphics card. `&q=low` gives a lighter picture. The keys 1 to 9, 0, - and = go to the twelve places, E moves the hanging doors of the hall and the red doors, C crouches, F flies and H shows the keys. The number in the corner is the kan you stand in.
