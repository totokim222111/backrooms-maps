# The Last Dry Spot

A red paper boat slips away from the drain. One of the showers starts running. Watch the towel on the locker door.

| The film | The playable map |
| --- | --- |
| ![A boat drifts away from the floor drain](preview/boat.jpg) | ![The water turns and the towel hangs straight down](preview/shower.jpg) |
| ![A narrow bridge under the rain](preview/bridge.jpg) | ![The bridge in Three.js](preview/walk.jpg) |

## Walk in

From the repository root run `python -m http.server 8000 --bind 127.0.0.1` and open [The Last Dry Spot](http://127.0.0.1:8000/viewer/?map=wrong-gravity). The viewer needs WebGL 2 and a connection to load Three.js from jsDelivr. The initial map and motion data total about 46 MB.

Walk with **W A S D**, run with **Shift** and look with the mouse. If pointer lock is unavailable, drag to look. **E** works the latch, wheel and exit. **P** starts the 3 minute 57 second camera track. Press it again to resume your walk where you left it. **R** resets the stage, **M** toggles sound and **Esc** releases the mouse.

<details>
<summary>Route and valve puzzle</summary>

Cross to the locker in front of the running shower. Press E and walk into the tiled channel. Stay on the walkway as the wall becomes the floor. Turn right at the far end, pass through the tunnel and continue onto the long bridge. Close the valve. As the basin drains, look down the steps on the left. The dry passage will turn you back. Open the valve one notch, take the steps and follow the boats to the side passage. Press E inside and look up.

The test route walks 68.73 m to the wheel and 99.73 m in total, including a trip back from the dry exit. Opening the valve one notch as soon as the tank drains gives a shorter route.

</details>

## Bring it into a game

- `wrong_gravity.glb` carries the environment in metres, Y up, with embedded textures and occlusion in vertex colours. Keep the node transforms and `COLOR_0`. The open locker, wheel, dial pointer, towel, red boat, curtains and moving water are separate nodes.
- `wrong_gravity_collision.glb` contains six groups of static collision surfaces. Use a triangle mesh for the curved channel. Add the moving latch and tank state as gates in your controller. Thirteen separate exports in `props/` include local architecture sections, both boats and the overhead water.
- `scene.json` contains the spawn, valve and exit in world space. Zone matrices use row-major order and multiply local column vectors. The camera turns from world up +Y to −Z across the channel. The gravity vector changes from (0, −9.81, 0) to (0, 0, 9.81) m/s².
- The [reference controller](gravity/gravity.js) follows the support surface, with walkable bounds in the local frame. Call `start()` once, `tick(state, seconds, forward, right, running)` in steps of at most 1/30 s, and `use(state)` for interaction. `pose(state)` returns the eye position, view direction, up and gravity. The [viewer](../../viewer/wrong-gravity/main.js) uses this controller for collision and generates its own spray, fleet and sound.
- The binary tracks share 5,688 frames at 24 fps. Each frame of `film/path.bin` is ten little-endian float32 values for eye XYZ, forward XYZ, up XYZ and vertical field of view in degrees. `film/props.bin` stores eight world transforms per frame in the node order in `scene.json`. Each matrix has three rows of four little-endian floats. Append a final row of (0, 0, 0, 1). A zero scale hides a prop.

The viewer reproduces the camera and prop blocking. The film also uses a glove rig, a shallow-water simulation, reflections, lens effects and a separate sound mix. Those effects stay in the film project.

## Rebuild and test

From the repository root with Python 3.11, NumPy, SciPy, Pillow and embreex installed, run the following from a new scratch directory as shown. The packer reads shared textures from this repository. It writes a fresh set of GLBs, metadata and tracks. Keep the existing `gravity/` folder with your build.

```sh
mkdir -p build/b017/edit
cd build/b017
python ../../maps/wrong-gravity/source/world.py
python ../../maps/wrong-gravity/source/bake.py
python ../../maps/wrong-gravity/source/pack.py stage ../../maps
cd ../..
node maps/wrong-gravity/gravity/test.mjs
```

The Node test checks the distributed tracks, the closed gate, the gravity transition, the valve, both exit states and the return to the shower. See [credits and licences](CREDITS.md).
