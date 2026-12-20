# Backrooms maps

Game-ready 3D maps of places that should not be there. Every map is a set of plain glTF files with baked light, collision and separate props, so it opens in three.js, Godot, Unity, Unreal or Blender.

[한국어 설명](README.ko.md)

| ![The Sixth Floor in the browser viewer](maps/sixth-floor/preview/out_of_the_corridor.jpg) | ![The concourse of The Sixth Floor](maps/sixth-floor/preview/hall.jpg) | ![The road climbing the wall on The Sixth Floor](maps/sixth-floor/preview/edge.jpg) |
| --- | --- | --- |
| ![MOTTOM station in the browser viewer](maps/mottom-station/preview/platform.jpg) | ![The Grand Atrium in the browser viewer](maps/atrium/preview/overlook.jpg) | ![The Fifth Corner in the browser viewer](maps/fifth-corner/preview/hall_folding.jpg) |

## Maps

| Map | What it is | Size |
| --- | --- | --- |
| [MOTTOM station](maps/mottom-station/) | An empty metro station. The platform across the tracks is an exact mirror of yours. | 56 m hall, two platforms, tunnels 75 m each way |
| [The Grand Atrium](maps/atrium/) | A hotel lobby with two galleries. The model in the middle of the floor is the same building, and it has a model in it. | 24 x 33 m, 11.7 m high |
| [The Fifth Corner](maps/fifth-corner/) | Four corridors around a square. One turns around its own axis, the hall folds over your head, time runs backwards past the glass, and there is a fifth corner. | 24 x 27 m loop, 60 x 84 m hall |
| [The Sixth Floor](maps/sixth-floor/) | A city on the inside of a cube. The road goes up the wall and over the ceiling, gravity turns with it, and in the concourse three people stand upright in three directions. | 256 m cube, 990 m ring road, 2,391 objects |

## Look around in a browser

The viewer needs a local web server because browsers do not load models from `file://`.

```
git clone https://github.com/totokim222111/backrooms-maps
cd backrooms-maps
python -m http.server 8000
```

Then open `http://localhost:8000/viewer/`. To load another map add `?map=<folder name>`, for example `http://localhost:8000/viewer/?map=atrium`.

Walk with W A S D, run with Shift, jump with Space. In the station T calls a train, in the atrium L lifts the lid. At the fifth corner F folds the hall, T untwists the second corridor and H turns everything behind the opening through four dimensions. On the sixth floor the keys 1 to 6 ride to that floor, G makes the wall you look at the floor of the concourse, and F flies. R returns to the start, M turns the sound off.

The viewer loads three.js from jsDelivr, so the first visit needs a connection. The Sixth Floor is the heaviest map and needs a desktop graphics card with about 1 GB of free memory. Add `&q=low` to its address for a lighter picture.

## Layout

```
maps/<name>/
  station.glb, atrium.glb, fifth_corner.glb or sixth_floor.glb    the whole map (scene.json has the file names)
  *_collision.glb         simple collision shapes
  lightmap*.png / .exr    baked light for the large surfaces (second UV set)
  scene.json              dimensions, spawn point, lamps, view points, moving parts
  props/                  single objects with their own origin
  textures/               the tiling PBR materials on their own
  light/, gravity/        sixth-floor only: baked light as 3D grids, and the function that says which way is down
  warps/, variants/       fifth-corner only: the formulas that bend the place, and the bent parts as plain meshes
  source/                 the Blender Python scripts that build the map
viewer/                   the walkable viewer (spaces.js holds the logic for places that bend, sixth-floor/ the walker for places with more than one gravity)
```

## Conventions

- 1 unit is 1 metre. glTF axes: Y up, floor at y = 0. On the sixth floor the origin is the middle of the cube.
- `*_orm` textures: red is occlusion, green is roughness, blue is metalness. Normal maps are OpenGL (green up).
- No file is larger than 100 MB, so a plain `git clone` is enough.

## Credits and licence

Third-party material and its licences are listed per map, in [MOTTOM station credits](maps/mottom-station/CREDITS.md) and [Grand Atrium credits](maps/atrium/CREDITS.md). [The Fifth Corner](maps/fifth-corner/CREDITS.md) and [The Sixth Floor](maps/sixth-floor/CREDITS.md) use none. Seven surfaces and the leaves of The Sixth Floor start from pictures made with an image model.

- **Maps**: everything under `maps/` except the scripts is licensed under [CC BY 4.0](LICENSE-CC-BY-4.0). You can use and change the maps in games, films and other work, also commercially, as long as you give credit.
- **Code**: `viewer/`, `maps/*/warps/`, `maps/*/gravity/` and the scripts in `maps/*/source/` are licensed under the [MIT License](LICENSE-MIT).
- **Third-party scans**: the Poly Haven files named in the credits stay CC0.

A credit can look like this:

> "MOTTOM station" from Backrooms maps by totokim222111, https://github.com/totokim222111/backrooms-maps, CC BY 4.0
