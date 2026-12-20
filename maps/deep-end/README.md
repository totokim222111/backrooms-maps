# The Deep End

[Watch the 3 minute 54 second walk on MUSE MODE](https://www.youtube.com/watch?v=unCqRldr960)

Start between the filing cabinets and the orange waiting chairs. The lockers lead to a dry swimming pool. At the far end of the deck a narrow passage takes you past a row of aluminium shutters. Look between them before you leave the building.

| ![The changing room](preview/baths.jpg) | ![Looking across the dry pool](preview/court.jpg) |
| --- | --- |
| ![The maintenance passage](preview/turn.jpg) | ![The other pool](preview/water.jpg) |

These four frames are from the film. [This is the playable version](preview/walk.jpg).

## Walk the route

From the repository root run `python -m http.server 8000 --bind 127.0.0.1` and open [The Deep End](http://127.0.0.1:8000/viewer/?map=deep-end). The viewer loads three.js from jsDelivr. It uses the shared surface textures in the Sixth Floor, MOTTOM and Grand Atrium folders.

- **W A S D** to walk, **Shift** to run, **Space** to jump. Move the mouse to look around. If the browser declines pointer lock, drag to look.
- **P** follows the film camera. Press **P** again to walk from there.
- **R** returns to the lobby. **M** toggles the room tone. **Escape** pauses the walk.

## Use it in a game

The main path is one continuous surface. Two 64 m straights are joined by semicircles of radius 14 m. The two pool decks are 28 m apart. The whole circuit is 215.965 m long. The visitor's up vector follows the surface.

| File | Use |
| --- | --- |
| `deep_end.glb` | Nine named mesh groups in metres, glTF Y up. Indexed triangles, vertex colour with ambient light, tiling UVs and material slots. The distant buildings are in `blocks`. |
| `deep_end_collision.glb` | Static proxy geometry with ramps, walls, deck furniture and obstacles. Keep it invisible. The viewer uses the analytic floor and obstacle list instead. |
| `props/` | Seven reusable GLBs. The ladder and room bay retain their construction offsets. |
| `scene.json` | Starting position, gravity, obstacles, pool dimensions, light and camera data. |
| `gravity/gravity.js` | Standalone functions for floor coordinates, gravity and walking. |
| `film/path.bin` | 5,616 samples at 24 Hz. Each sample has ten little-endian float32 values in order — eye XYZ, forward XYZ, up XYZ and vertical field of view in degrees. |
| `source/` | Geometry, light baking, path and GLB build scripts. |

The local coordinates are **x** across the walkway, **s** along it and **h** above the floor. In the obstacle list each box is `[x,s,h,width,length,height]` about its centre. Lamp entries are `[x,s,h,type]`. Type 1 is fluorescent and 2 is warm.

```js
import { frame, gravityAt, height, step } from './gravity/gravity.js'
const map = await (await fetch('./scene.json')).json()
const [x,s] = step(map, map.start.x, map.start.s, 0, 0.04)
const {p, up, forward} = frame(x, s, height(x,s) + 1.52)
const down = gravityAt(p)
```

The water in the GLB is a separate mesh. The viewer replaces it with a reflective surface. The filled basin is closed to walkers. The empty basin has steps at both ends. The upper balconies, city beyond the railings and closed rooms are scenery. The film uses its own optics, water shader, wet prints, airborne water and stereo sound. Those effects are separate from the portable meshes.

## Rebuilding the geometry

Use Python 3.11 with NumPy, SciPy and embreex. In a fresh working folder make an `edit` directory. Run these commands with paths to the source folder.

```sh
python source/world.py
python source/bake.py
python source/path.py
python source/package_map.py build
```

This regenerates the meshes and camera files. Keep the JS gravity module, viewer and documentation from this repository. See [credits](CREDITS.md) for asset provenance and licences.
