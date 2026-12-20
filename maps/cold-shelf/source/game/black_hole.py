"""python game/black_hole.py    the black hole of the film as one GLSL file that needs nothing else -> game/out/hole/black_hole.glsl"""
import pathlib, re
RT = pathlib.Path(__file__).resolve().parent.parent; h = (RT / 'web/hole.js').read_text(encoding='utf8'); s = (RT / 'web/shaders.js').read_text(encoding='utf8'); body = h[h.index('`') + 1:h.rindex('`')].strip(); need = '\n'.join(re.search(p, s, re.M).group(0) for p in (r'^float hash\(vec3 p\).*$', r'^float vn\(vec3 p\).*$')); U = body.index('uniform'); body = body.replace('// hk: rs, reach of the bending, disc on, time', '// uHk: radius of the hole, how far light is bent, brightness of the disc, time in seconds')
(RT / 'game/out/hole').mkdir(exist_ok=True); (RT / 'game/out/hole/black_hole.glsl').write_text(f'''// A Schwarzschild black hole with a disc of gas, for a fragment shader (GLSL ES 3.0). Light is followed step by step, so the sky bends, the far side of the disc shows over the top
// and the side that comes towards you is brighter and bluer. MIT License, from https://github.com/totokim222111/backrooms-maps (The Cold Shelf).
//
//   uHole    centre, uDiscN axis of the disc, both in world space
//   uHk      x radius of the hole (4 on the shelf), y distance at which light starts to bend (44), z brightness of the disc (1), w time in seconds
//
//   vec3 p = camera, d = normalize(direction); float T; bool gone;
//   vec3 light = hole(p, d, random0to1, T, gone, 1e9);          // p and d come back as the place and direction in which the light left the hole's surroundings
//   if (!gone) light += T * textureLod(uScene, d, 0.).rgb;      // look up your own scene or sky along d
//
// In the film the scene behind is first looked up on the screen, then in a cube map taken from the middle of the hole (viewer/cold-shelf/far.js).
#ifndef PI
#define PI 3.14159265
#endif
{need}
{body}
''', encoding='utf8', newline='\n'); print('black_hole.glsl', (RT / 'game/out/hole/black_hole.glsl').stat().st_size)
