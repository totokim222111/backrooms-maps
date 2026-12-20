// A Schwarzschild black hole with a disc of gas, for a fragment shader (GLSL ES 3.0). Light is followed step by step, so the sky bends, the far side of the disc shows over the top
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
float hash(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
uniform vec3 uHole, uDiscN; uniform vec4 uHk;                                        // uHk: radius of the hole, how far light is bent, brightness of the disc, time in seconds
vec3 black(float T){ T = clamp(T, 800., 16000.) / 100.; vec3 c; c.r = T <= 66. ? 1. : 1.29294 * pow(T - 60., -.1332); c.g = T <= 66. ? .39008 * log(T) - .63184 : 1.12989 * pow(T - 60., -.0755); c.b = T >= 66. ? 1. : T <= 19. ? 0. : .54321 * log(T - 10.) - 1.19625; return pow(clamp(c, 0., 1.), vec3(2.2)); }
float fbm(vec3 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.03 + vec3(17.1, 3.7, 9.2); a *= .5; } return s; }
float windowR(float r){ return smoothstep(uHk.y, uHk.y * .55, r); }
// gas of the disc: x in units of rs in the plane of the disc, height h; density, and how hot it is
float gas(vec2 q, float h, out float heat, float lod){
  float r = length(q), f = atan(q.y, q.x); heat = 0.; if (r < 2.75 || r > 10.5) return 0.; float om = .62 * pow(3. / r, 1.5), H = .055 * r * (1. + .4 * smoothstep(5., 10., r)); float e = h / H; if (abs(e) > 2.6) return 0.;
  float d = 0., n1 = 0.; for (int k = 0; k < 2; k++) { float t0 = uHk.w * .5 + float(k) * 7., ph = fract(t0 / 14.), a = f - om * (ph * 14. + 40.), w = 1. - abs(2. * ph - 1.); vec3 c = vec3(cos(a) * 2.3, sin(a) * 2.3, float(k) * 13. + floor(t0 / 14.) * 5.); float spiral = r * 3.1 + a * 0.; n1 += w * (.56 * fbm(vec3(c.xy * 1.4, r * 5.2 + c.z)) + .34 * fbm(vec3(c.xy * 4.5, r * 19. + c.z + e * .35)) + .13 * vn(vec3(c.xy * 7., r * 47. + c.z)) + .06 * vn(vec3(c.xy * 15., r * 90. + c.z))); }
  float band = .55 + .45 * sin(r * 8.3 + 2.4 * vn(vec3(r * 2.1, 1.3, 2.2))) * vn(vec3(r * 3.7, 5., 1.)); float s = smoothstep(.30, .74, n1) * (.45 + .75 * band); float edge = smoothstep(2.75, 3.25, r) * smoothstep(10.5, 6.2, r);
  heat = pow(3. / r, .75) * (.78 + .5 * n1); return s * edge * exp(-e * e * 1.1); }
// crumbs, peas, ice: solid things on the same orbits, further out
bool crumb(vec3 p, vec3 d, float st, vec3 X, vec3 Y, vec3 N, out vec3 col, out float at){
  float best = st; bool hit = false; for (int lay = 0; lay < 2; lay++) { float cs = lay == 0 ? .42 : .20; vec3 m = p + d * st * .5; float r = length(m - N * dot(m, N)); if (r < 4.2 || r > 12.5) continue; float ring = floor(r / cs), rc = (ring + .5) * cs, om = .62 * pow(3. / rc, 1.5), nA = floor(6.2831853 * rc / cs), f = atan(dot(m, Y), dot(m, X)) - om * uHk.w, cell = floor(f / 6.2831853 * nA);
    for (int k = -1; k <= 1; k++) { float ce = mod(cell + float(k), nA); vec3 id = vec3(ring, ce, float(lay) + 3.); float h0 = hash(id), keep = (lay == 0 ? .16 : .30) * smoothstep(4.2, 7.5, rc) * smoothstep(12.5, 10., rc); if (h0 > keep) continue; float h1 = hash(id + 7.7), h2_ = hash(id + 3.3), a = (ce + .5 + (h1 - .5) * .5) / nA * 6.2831853 + om * uHk.w, rr = cs * (.10 + .26 * h2_ * h2_), y = (hash(id + 1.9) - .5) * .5 * rc * .10; vec3 c = (X * cos(a) + Y * sin(a)) * (rc + (h2_ - .5) * cs * .5) + N * y, o = p - c;
      float b = dot(o, d), q = dot(o, o) - rr * rr, D = b * b - q; if (D < 0.) continue; float t = -b - sqrt(D); if (t < 0. || t > best) continue; vec3 P = o + d * t, n = P / rr; n = normalize(n + (vec3(vn(P / rr * 3.1 + id), vn(P / rr * 3.1 + id + 9.), vn(P / rr * 3.1 + id + 19.)) - .5) * 1.1);
      vec3 alb = h1 < .22 ? vec3(.16, .34, .06) : h1 < .45 ? vec3(.62, .46, .32) : h1 < .72 ? vec3(.70, .78, .84) : vec3(.45, .25, .12), L = -normalize(c); float nl = max(dot(n, L), 0.) + .06 + .25 * pow(max(dot(n, normalize(L - d)), 0.), 24.), ir = 30. / (rc * rc); col = alb * vec3(1., .62, .30) * nl * ir * 1.6 + alb * vec3(1., .42, .13) * .22; best = t; at = t; hit = true; } }
  return hit; }
// p, d in scene units.  Returns light; T: what is left of the light behind; gone: swallowed
vec3 hole(inout vec3 p, inout vec3 d, float j, out float T, out bool gone, float stopAt){
  float rs = uHk.x, R = uHk.y / rs; vec3 x = (p - uHole) / rs, L = vec3(0.); T = 1.; gone = false; float s = 0.;
  float b0 = dot(x, d), c0 = dot(x, x) - R * R; if (c0 > 0.) { float D = b0 * b0 - c0; if (D <= 0. || b0 > 0.) return L; s = -b0 - sqrt(D); x += d * s; }
  float r = length(x); { float f = 1. - min(1. / max(r, 1.0005), .9999) * windowR(r * rs); vec3 er = x / r; float cr = dot(d, er); vec3 tg = d - er * cr; float sn = length(tg); float b = r * sn / sqrt(f); float vr2 = max(1. - f * b * b / (r * r), 0.); d = er * sign(cr) * sqrt(vr2) + (sn > 1e-6 ? tg / sn : vec3(0.)) * b / r; }
  vec3 N = normalize(uDiscN), X = normalize(cross(N, vec3(0., 1., 1e-3))), Y = cross(N, X);
  for (int i = 0; i < 260; i++) {
    r = length(x); if (r < 1.012) { gone = true; T = 0.; break; } if (r > R && dot(x, d) > 0.) break;
    float st = clamp(.11 * (r - .92), .012, 1.1), hd = dot(x, N), vh = abs(dot(d, N)); float rp = length(x - N * hd); if (uHk.z > 0. && rp < 13. && rp > 2.2) { float H = .16 * max(rp, 3.); st = min(st, max(abs(hd) - H, 0.) / max(vh, .02) * .8 + .055 + .02 * rp * smoothstep(0., .5, 1. - vh)); }
    if (i == 0) st *= j; vec3 h = cross(x, d); float h2v = dot(h, h); vec3 a = -1.5 * windowR(r * rs) * h2v * x / pow(r, 5.); vec3 d1 = d + a * st * .5, x1 = x + d1 * st; float r1 = length(x1); vec3 h1v = cross(x1, d1); vec3 a1 = -1.5 * windowR(r1 * rs) * dot(h1v, h1v) * x1 / pow(r1, 5.); vec3 nd = d1 + a1 * st * .5;
    if (uHk.z > 0. && abs(hd) < .14 * max(rp, 3.) + st) {
      vec3 cc; float at; if (crumb(x, normalize(d1), st, X, Y, N, cc, at)) { L += T * cc * uHk.z; T = 0.; break; }
      vec3 m = mix(x, x1, .5); float hm = dot(m, N); vec2 q = vec2(dot(m, X), dot(m, Y)); float heat, g = gas(q, hm, heat, st); if (g > .002) { float rm = length(q), v = sqrt(.5 / max(rm - 1., .6)); vec3 vd = normalize(cross(N, m)) * v; float gam = 1. / sqrt(max(1. - v * v, .05)), dop = 1. / (gam * (1. + dot(normalize(d1), vd) * .62)), gr = sqrt(max(1. - 1. / rm, .02)), z = dop * gr; float tau = g * 2.3 * st; float e = 1. - exp(-tau); float I = pow(heat, 4.) * pow(z, 3.2) * 46.; L += T * e * black(4300. * heat * z + 350.) * I * uHk.z; T *= exp(-tau * .82); if (T < .004) break; } }
    x = x1; d = nd; s += st; }
  d = normalize(d); p = x * rs + uHole; return L; }
