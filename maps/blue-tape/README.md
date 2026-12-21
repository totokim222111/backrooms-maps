# 18 cm

The same two windows are 82 cm apart outdoors and a metre apart inside. Find what fits between the numbers.

| Film | Three.js |
| --- | --- |
| ![Houses lifting above a wet street](preview/lift.jpg) | ![The street and the yellow measuring line](preview/lane.jpg) |
| ![Houses on the steel blade](preview/steel.jpg) | ![The far house across the schoolyard](preview/field.jpg) |

## Play the stage

Run `python -m http.server 8000 --bind 127.0.0.1` from the repository root. Open [18 cm](http://127.0.0.1:8000/viewer/?map=blue-tape) in a WebGL 2 browser. The page loads Three.js from jsDelivr.

Walk with **W A S D**, run with **Shift**, look with the mouse or drag. Stand beside each blue marker and press **E**. Once the paper opens, follow the yellow line. At the far door, choose a height with **↑** or **↓** and set the last pin with **E**. **R** restarts, **M** toggles sound and **Esc** pauses. **P** switches between the walk and the 116-second exterior camera track. The clock stops while watching the track.

<details>
<summary>What happens at the far door</summary>

The last pencil line on the jamb is at 82 cm. The second piece of blue tape belongs 18 cm higher. Choose 100. On a wrong choice or after 116 seconds, the street folds and releases you at its entrance. The two pins in the first room stay in place.
</details>

## Import

Use metres, Y up, forward along negative Z. The nominal centreline runs from Z +28 through 0 and −64 to −117. It measures 145 m. A player stops within reach of the final marker. The viewer starts at eye height 1.59 m. The doorway uses a full-size passage for play. The centimetre-scale insert in the film is a separate set.

- `blue_tape.glb` contains embedded textures, instanced mesh references and individually named objects. The street lights and windows use emissive materials. Set your scene lights and sky in the host engine.
- `blue_tape_collision.glb` contains static proxies. Add `props/gate_collision.glb` only while the paper door is shut. The sample walker uses a lightweight boundary test with a narrow entrance and a wider track.
- `props/` also contains the house, street lamp, red ball, tape measure housing, steel strip, hook and subdivided road panel. Props use metre transforms. A housing and blade have separate origins so they can be driven independently.
- `scene.json` names spawn, anchors and the camera path. Each row in `film/route.json` gives film time in seconds, eye XYZ, look target XYZ, vertical FOV in degrees and roll in radians, at 4 Hz. `film/hinges.json` gives the longitudinal fold schedule in film seconds.
- `stage.mjs` runs the mission. The Three.js walker in `../../viewer/blue-tape/main.js` rotates lots around the two curbs and integrates the road panels from one hinge to the next. The game uses a shorter failure animation. The cinematic macro shots, screen-space water, particles and final colour treatment are film effects.
- Run `node tests.mjs` here to check both window orders, countdown, recovery and the last pin.

## Rebuild the mesh files

Use Python 3.11 with NumPy and SciPy. From this directory the commands below put the results in `build/`. The packer reads texture files from other maps in the same repository.

```
python -c "from pathlib import Path; Path('edit').mkdir(exist_ok=True)"
python source/world.py
python source/pack.py build ..
```

See [credits and licences](CREDITS.md).
