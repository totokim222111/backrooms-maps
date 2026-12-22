# Duck Slides

[Watch the 9 minute ride on MUSE MODE](https://www.youtube.com/watch?v=P9cpmKvp5SU)

Eight tiled halls joined by water slides. You sit in a swim ring. Every slide lets you out in a place that is four times as large as the last one, and the rubber duck in it has grown with the place: 10 cm in the first pool, 410 m in the last. It always turns to look at you. The last slide goes into the duck, and the bright door in there leads back to the first pool.

| ![The small pool](preview/small_pool.jpg) | ![The same pool, four times as large](preview/same_pool.jpg) |
| --- | --- |
| ![The knot of slides](preview/knot.jpg) | ![The dark hall](preview/pillars.jpg) |
| ![Water on six sides](preview/six_pools.jpg) | ![The hall with its own weather](preview/mist.jpg) |
| ![The sea](preview/sea.jpg) | ![Inside](preview/yellow_rooms.jpg) |

These pictures are screenshots from the browser viewer.

## The halls

| Hall | What is there | Duck |
| --- | --- | --- |
| `small_pool` | A pool of 6 x 12.6 m under a frosted skylight. A toy slide stands on the edge | 0.10 m |
| `same_pool` | The same room, four times as large. The toy slide now fits you | 0.41 m |
| `knot` | More than forty slides of three sizes round twelve tiled pillars, 124 x 92 x 52 m | 1.62 m |
| `pillars` | 56 pillars in dark water, 80 x 262 m, a drain in the floor | 6.4 m |
| `six_pools` | A cube of 112 m with a swimming pool on every face. The red slide climbs the wall and gravity goes with it | 25.6 m |
| `mist` | 600 x 660 m and 232 m high. A slide hangs from the roof and runs over the head and down the back of the duck | 102 m |
| `sea` | 1800 x 1500 m of water under office lamps. The drain is a whirlpool 46 m deep | 410 m |
| `yellow_rooms` | The inside of the duck: yellow wallpaper, humming lamps, water to the ankle | 0.10 m |

## Files

| File | Contents |
| --- | --- |
| `<hall>.glb` | One hall. Materials and pictures inside, 4 to 32 MB each |
| `<hall>_collision.glb` | Simple shapes to run into. Node names end in `-colonly` |
| `duck.glb`, `ring.glb` | The duck, one metre long, painted in vertex colours (scale it with `duck.length` of the hall), and the swim ring |
| `ride/ride.js` | The ring as a small simulation: slides, bends, flights, splashes, currents, and which slide leads where. Plain JavaScript without dependencies |
| `ride/lines.bin` | The middle line of every slide you can ride: place, forward, up and distance, every half metre |
| `light/` | Light in the air of every hall as grids of points, linear half float |
| `textures/` | Tiling materials (colour, normal, ORM) |
| `scene.json` | Halls, pools, starting points, slides with entrance and exit, currents, things in the water, ducks, lamps |

Every hall has its own frame and can be used alone.

## Riding

```js
import { load, Ring } from './ride/ride.js';
const map = await load(sceneJson, baseUrl);
const ring = new Ring(map);
const pose = ring.step(dt, { forward: 1, turn: 0 }); // hall, position, forward, up, speed, state, splash
```

On a slide the ring falls along the line. In a bend it swings up the wall like a pendulum, because the pull it feels no longer points straight down. At the end it flies until it meets the water. In a pool you paddle, and a slow current carries you to the next mouth, so nobody gets stuck. In `six_pools` the slide has `sticks: true`: down is always the floor of the slide, and the ring leaves it on the ceiling. A hall change is a change of `pose.hall`. The pipes between the halls are dark for a moment, which is the place to swap the models.

Two ways are taken from the film instead of being computed: the drain of `pillars` and the whirlpool of `sea`. They have a `film` speed.

## Light

1. **Use the baked light.** Every vertex carries the light that bounces around, separately for each group of lamps, in `_LIGHT0` and up. The four bytes are red, green, blue and an exponent: `colour = rgb / 255 * 2^(e - 128)`. `light.groups` says which lamps they are: 0 panels and daylight, 1 pool lamps, 2 what the sun throws back, 3 warm lamps. Add the sun itself as a directional light (`look.sun`).
2. **Use the grids** for things that move, such as the duck.
3. **Light it yourself.** The models are ordinary glTF with ordinary materials. Lamps are emissive.

`_WET` on slides and wet floors tells where water runs and how fast.

## Engine notes

- **three.js**: [`viewer/duck-slides/`](../../viewer/duck-slides/) is the renderer of the film, made to run live. W and S paddle, A and D turn, 1 to 8 jump to a hall, E squeaks.
- **Godot 4**: `-colonly` nodes become static bodies on import.
- **Unity, Unreal**: use the collision files as mesh colliders.
- Water is not in the models. `pools` in `scene.json` gives the box and the up direction of each surface.
- In `mist` the nodes marked `move: over` are the part of the slide that lies on the duck. Hide them when the duck turns round.
- Normal maps are OpenGL (green up).

## What has been checked

- All `.glb` files pass the Khronos glTF validator without errors.
- `source/game/ridetest.mjs` rides all the way round: with paddling in 5 minutes, without touching anything in 13. It also paddles about in every pool for half a minute and never leaves the water or enters a pillar.
- The viewer loads every hall and changes between them during the slides.
- The files have not been opened in Godot, Unity or Unreal yet.

## Building it from source

The scripts in `source/` show how everything was made: `tex.py`, `things.py` (duck, ring, slides), `h01.py` to `h567.py` (the halls), `bake.py` in Blender 5.2, `pack.py`, `story.py` (the ride), `sound.py`, then `game/`. They do not run as they are, because three surfaces start from pictures that are not in the repository.

## Credits

See [CREDITS.md](CREDITS.md).
