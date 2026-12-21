# The High Path

[Watch the 9 minute walk on MUSE MODE](https://www.youtube.com/watch?v=wSYAosBIj28)

A royal tomb of the Joseon kings in autumn, and nobody has come for a long time. Behind the red gate the stone path is split. The high side is for the spirits, the low side is for the living. The road goes on through the maples to the lodge of the keeper, where the kitchen fire is burning, and to a pond of dry lotus. At the blue hour the low side is gone and there are houses behind the hill. At night the stone figures have left their places, and a third mound with an apartment door stands on the maple road.

The place is invented. The layout and the buildings follow the royal tombs of the Joseon dynasty in Korea, above all Jangneung in Gimpo.

| ![The red gate](preview/gate.jpg) | ![The split path to the shrine](preview/paths.jpg) |
| --- | --- |
| ![The shrine](preview/shrine.jpg) | ![Inside the shrine, with the back door for the spirits](preview/inside.jpg) |
| ![The maple road](preview/maple_road.jpg) | ![The lodge of the keeper](preview/lodge.jpg) |
| ![The kitchen with its hearth](preview/hearth.jpg) | ![The lotus pond at dusk](preview/pond.jpg) |
| ![The blue hour](preview/blue.jpg) | ![The tomb at night](preview/tomb.jpg) |
| ![The mound with a door](preview/door.jpg) | ![The valley from above](preview/valley.jpg) |

These pictures are screenshots from the browser viewer.

## The place

| Place | What is there | Measures |
| --- | --- | --- |
| The red gate | *Hongsalmun*: two red posts with arrows and no door. Beside it a plate with nothing written on it | 7.5 m high, 4.7 m wide |
| The path | The raised side for the spirits and the lower side for the king, in terraces of rough stone, up to the shrine | 73 m |
| The shrine | *Jeongjagak*, shaped like the letter T: an open front hall, a closed room with tables, red posts, painted beams, a front door and a back door. Two small houses stand beside it | floor 1 m above the lawn |
| The hill | Two mounds on one hill, each with a table of stone, a lantern between them, two posts, two officials, two generals, four horses, four sheep, four tigers, a low wall behind | 19 m above the pond |
| The maple road | A sunken road with leaves on its slopes | 110 m |
| The lodge | *Jaesil*: a gate in a long wing, a yard, a main house with a wooden porch, paper doors, a chimney and a kitchen with two fire holes under iron pots | main house 12 m long |
| The pond | Dry lotus, a round island with a tree, a bank of stone | 70 x 50 m |
| Behind the hill | Apartment blocks that are only there at the blue hour, and at dusk only in the water | 67 to 78 m high |

The whole terrain is 340 x 424 m with 30,112 plants on it.

## Files

| File | Contents |
| --- | --- |
| `high_path.glb` | All buildings, paths, mounds and stone work. About 917,000 triangles (53 MB). Doors are separate nodes, shut and open: `shrine_shut`, `shrine_open` and so on |
| `terrain.glb` | The ground and the hills around it, with the ground cover as one picture (14 MB) |
| `terrain/` | The ground as a height map: raw 16 bit, 1361 x 1697, one point every 25 cm, for the landscape tools of Unity, Unreal or Godot. Two pictures say where lawn, soil, leaves and damp ground are |
| `plants.glb` | 18 plants: four maples, three pines, three oaks, a zelkova, three shrubs, four lotus. Trees have four levels of detail (49 MB) |
| `plants.json` | Where each of the 30,112 plants stands, with turn, size and lean |
| `high_path_collision.glb` | Walls and floors as boxes, the ground, 5,025 trunks as posts (6 MB) |
| `props/` | A stone official, a general, a horse and a sheep of 26,000 triangles each, the lantern and an apartment block, each with its own origin. The tigers are only there as a picture, `film/figure_tiger.webp` |
| `textures/` | 22 tiling surfaces as colour and relief (red and green: normal, blue: roughness), and three sheets of leaves |
| `scene.json` | Nine starting points, five hours of the day, doors, the places of the stone figures and the apartment blocks |
| `film/` | The camera path of the film with its light, and the pictures of the figures the viewer uses |

There is no baked light in this map. The hour changes, so the light is worked out while you walk.

## Things to use in a game

- **Two paths.** `high_path`, `low_path_first_terraces` and `low_path_rest` are separate nodes. Take the low side away and the player has no choice.
- **Five hours.** `hours` in `scene.json` holds the sun, the sky, the haze and the lamps for gold, low, dusk, blue and night. Mix two of them and the hour passes.
- **Stone figures that move while you look away.** `stone_figures` gives position and heading. The rule is one line in `viewer/high-path/main.js`, the function `creep`.
- **Houses that are only in the water.** Draw `apartment_blocks.far` in the mirror pass and leave them out of the picture.
- **The mound with a door.** `mound_with_door` belongs at night only. By day the road is free there.

## Blender

```
blender --background --python source/assemble_blender.py -- high_path.blend picture.png
```

This puts the buildings, the terrain, all plants and the figures together as linked copies, with a late sun. It takes about a minute with Blender 5.2.

The shapes themselves come from the scripts in `source/`. They are plain Python with numpy: `plan.py` is the valley, `hanok.py` the timber frames and roofs, `works.py` the gate, the paths, the shrine and the tomb, `trees.py` the plants.

## Walk in a browser

`http://localhost:8000/viewer/?map=high-path`. It loads 160 MB and needs a desktop graphics card with about 1 GB of free memory. `&q=low` gives a lighter picture. The keys 1 to 9 go to the places, N changes the hour, L holds the falling leaves, E opens doors, T is the lamp, F flies and P goes the way the film goes.
