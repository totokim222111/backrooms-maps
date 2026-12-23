# Merry Christmas, Level 0

A string of coloured lights lies on the carpet of an endless yellow hall. At its end somebody has built a small living room: a fire, a tree, two mugs of cocoa, slippers for two, and snow behind a window that cannot be there. Nobody is home. You can sit down. If you stay long enough, you fall asleep, and when you wake up there is a blanket over you.

| ![The string of lights in the yellow hall](preview/hall.jpg) | ![The living room at its end](preview/lights.jpg) |
| --- | --- |
| ![Somebody left the fire on](preview/room.jpg) | ![The tree](preview/tree.jpg) |
| ![Cocoa for two](preview/table.jpg) | ![The box that was not there before](preview/box.jpg) |
| ![The tape](preview/tape.jpg) | ![The way he went](preview/away.jpg) |

These pictures are screenshots from the browser viewer. The film made in this place: https://www.youtube.com/watch?v=80oN5FHviZE

## The evening

1. **Follow the lights.** The string is 37 m long. The tubes on the ceiling go out behind you, one row after the other.
2. **Sit down** on the sofa. The dark glass of the television shows the room behind you. Look at it for a while.
3. **Fall asleep.** It takes half a minute. When you wake up it is 12:25, one mug is empty, a cookie is gone, and a red box stands by the fire.
4. **Open the box.** There is a tape in it. The recorder stands under the television.
5. **Watch the tape.** It shows the way you came, filmed by somebody who walked behind you.
6. **Go back.** There are boot prints now, and the tubes come on again above you.

## Files

| File | Contents |
| --- | --- |
| `hall.glb` | The yellow hall with the string of lights, 325,000 triangles (15 MB) |
| `room.glb` | The living room, 530,000 triangles (19 MB) |
| `tree.glb` | The tree with needles, baubles and lamps, 384,000 triangles (49 MB) |
| `things.glb` | 67 nodes for everything that changes, 263,000 triangles (10 MB): mugs, slippers, cookies, clock hands, blanket, box, lid, tag, tape, 48 boot prints, and the visitor |
| `merry_christmas_collision.glb` | Simple shapes for walking, 2,640 triangles |
| `tape.mp4` | The tape, 68 s with sound, 640 x 480 |
| `reflection.mp4` | What the dark television shows while you sit, 24 s |
| `sound/` | Fire, hall, bells near and far, the carol, one soft note |
| `textures/` | 32 pictures and normal maps |
| `scene.json` | Start, seat, television, the points you can reach, the string of lights and the way he went as lists of points, eight named views, all materials |

## Things that change

Every node in `things.glb` has `extras`:

- `when`: `before` you fall asleep, `after` it, or `behind you`. Nodes without it are always there.
- `strength`: how clearly a boot print can be seen, from 0 to 1.

The node `visitor` is the man in red, 2 m tall, standing behind the sofa. The viewer never shows him in the room. You see him only on the glass and on the tape.

## Light

The light is baked into the corners of the mesh, in seven parts that a game can switch separately.

| Attribute | Light of |
| --- | --- |
| `_LIGHT.rgb` | the string of lights, tree, window, candles and floor lamp, in colour |
| `_LIGHT.a` | the television |
| `_LIGHT2.x` | the fire |
| `_LIGHT2.y` | the tubes farther than 22 m from the room |
| `_LIGHT2.z` | the tubes from 12 to 22 m |
| `_LIGHT2.w` | the other tubes |

All values are stored as `light = value * value * value * 16`. The colours of the single lights are in `scene.json` under `light.colours`. The picture is the sum of all parts, each times its colour and its brightness at the moment: a flickering fire is one number.

Without a shader of your own, use the materials as they are and add lamps. They are ordinary glTF materials with textures.

## Engine notes

- **three.js**: [`viewer/merry-christmas-level-0/`](../../viewer/merry-christmas-level-0/) is the whole evening, with fire, steam, snow, television, sleep and sound.
- **Godot 4**: the collision node ends in `-colonly`, which the importer turns into a static body.
- **Unity, Unreal**: use the collision file as a mesh collider. Both import the extra attributes only with a small import script.
- The fire and the steam are not in the files. The viewer draws them as two small shaders, `FIREV` and `FIREF`. Their places are in `scene.json` under `reach`.

## What has been checked

- **In the viewer**: the whole evening from the first step to the way back, played by a script: walk in along the lights, sit, sleep, box, tape, recorder, and the tubes on the way home.
- **Files**: the Khronos glTF validator finds no errors in the five GLB files. It does warn about the missing tangents, which engines work out on import.
- Blender, Godot, Unity and Unreal were not tried.

## Building it from source

Needs Python with NumPy, SciPy, Pillow, OpenCV, Numba, ModernGL, SoundFile and fast-simplification, FFmpeg, and a graphics card with OpenGL 4.3 for the light. Start in the `source/` folder.

```
python assets.py               # sofa and stockings
python tex.py                  # textures
python things.py               # everything that changes
python place.py                # hall, room and tree
python prep.py                 # the tree for the light rays
python bake.py                 # light for every corner and for the grid
python tape.py                 # the tape
python tape.py back            # what the dark television shows
python game/export.py          # glTF files
python game/sound.py           # the carol first: render source/xmas/music/no-address-daw.json to a WAV file
python game/pack.py            # collision, scene.json and the two videos
```

## Credits

See [CREDITS.md](CREDITS.md).
