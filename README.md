# Backrooms maps

Game-ready 3D maps of places that should not be there. Every map is a set of plain glTF files with baked light, collision and separate props, so it opens in three.js, Godot, Unity, Unreal or Blender.

[한국어 설명](README.ko.md)

![MOTTOM station in the browser viewer](maps/mottom-station/preview/platform.jpg)

## Maps

| Map | What it is | Size |
| --- | --- | --- |
| [MOTTOM station](maps/mottom-station/) | An empty metro station. The platform across the tracks is an exact mirror of yours. | 56 m hall, two platforms, tunnels 75 m each way |

## Look around in a browser

The viewer needs a local web server because browsers do not load models from `file://`.

```
git clone https://github.com/totokim222111/backrooms-maps
cd backrooms-maps
python -m http.server 8000
```

Then open `http://localhost:8000/viewer/`. To load another map add `?map=<folder name>`.

Walk with W A S D, run with Shift, jump with Space. T calls a train, R returns to the start, M turns the sound off.

The viewer loads three.js 0.180 from jsDelivr, so the first visit needs a connection.

## Layout

```
maps/<name>/
  station.glb             the whole map
  station_collision.glb   simple collision shapes
  lightmap.png / .exr     baked light for the large surfaces (second UV set)
  scene.json              dimensions, spawn point, lamps, train path, view points
  props/                  single objects with their own origin
  textures/               the tiling PBR materials on their own
  source/                 the Blender Python scripts that build the map
viewer/                   the walkable viewer
```

## Conventions

- 1 unit is 1 metre. glTF axes: Y up, floor at y = 0.
- `*_orm` textures: red is occlusion, green is roughness, blue is metalness. Normal maps are OpenGL (green up).
- No file is larger than 100 MB, so a plain `git clone` is enough.

## Credits and licence

Third-party material and its licences are listed per map, for example in [MOTTOM station credits](maps/mottom-station/CREDITS.md). A licence for the maps and code in this repository has not been chosen yet.
