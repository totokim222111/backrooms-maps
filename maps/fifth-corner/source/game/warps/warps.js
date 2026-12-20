// The ways this place bends, in glTF axes (metres, Y up). Keep physics and game logic in the flat map and bend only what is drawn:
// the vertices with the GLSL below, the camera with `frame`. Both use the same formulas, so a player always stands upright on the local floor.

// corridor B turns about its own axis, a line along z
export const TWIST = { x: 19.5, y: 1.5, z0: 4.5, z1: 22.5 };
// the hall curls up south of z and comes back overhead. At fold = 1 the bend is half a circle of radius R
export const FOLD = { z: 37.5, R: 13 };

export const GLSL = /* glsl */`
uniform float uTheta, uFold, uRigid;
// 1. twist: the angle grows smoothly from 0 to uTheta between the two ends
void bendTwist(inout vec3 p, inout vec3 n) {
  float v = clamp((p.z - 4.5) / 18., 0., 1.), a = uTheta * v * v * (3. - 2. * v), da = uTheta * 6. * v * (1. - v) / 18.;
  float c = cos(a), s = sin(a); vec2 q = p.xy - vec2(19.5, 1.5);
  p.xy = vec2(19.5, 1.5) + vec2(c * q.x - s * q.y, s * q.x + c * q.y);
  n = normalize(vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z - da * (q.x * n.y - q.y * n.x)));
}
// 2. fold: lengths along the floor are kept, uFold runs from 0 (flat) to 1 (half a circle, then flat again overhead)
void bendFold(inout vec3 p, inout vec3 n) {
  float s = p.z - 37.5; if (s <= 0. || uFold < 1e-4) return;
  float k = uFold / 13., a = min(s, 40.8407), f = a * k, c = cos(f), d = sin(f), st = s < 40.8407 ? 1. - k * p.y : 1.;
  p = vec3(p.x, (1. - c) / k + d * (s - a) + c * p.y, 37.5 + d / k + c * (s - a) - d * p.y);
  n = normalize(vec3(n.x, d * n.z / st + c * n.y, c * n.z / st - d * n.y));
}
// everything behind the twisted corridor turns with its far end while uTheta is not a whole number of turns
void turnRigid(inout vec3 p, inout vec3 n) {
  float c = cos(uRigid), s = sin(uRigid); vec2 q = p.xy - vec2(19.5, 1.5);
  p.xy = vec2(19.5, 1.5) + vec2(c * q.x - s * q.y, s * q.x + c * q.y); n.xy = vec2(c * n.x - s * n.y, s * n.x + c * n.y);
}`;

// 3. hyper: lift space onto the three-sphere in four dimensions, turn it there in two planes at once, put it back down.
// Angles are kept, sizes are not. The centre stays where it is after a whole turn, and everything else is back in place too.
export const HYPER = /* glsl */`
uniform float uAlpha, uHyperR; uniform vec3 uHyperC;
vec3 hyper(vec3 p) {
  vec3 q = (p - uHyperC) / uHyperR; float r = dot(q, q), c = cos(uAlpha), s = sin(uAlpha); vec4 X = vec4(2. * q, r - 1.) / (1. + r);
  X = vec4(c * X.x - s * X.y, s * X.x + c * X.y, c * X.z + s * X.w, c * X.w - s * X.z);
  return uHyperC + uHyperR * X.xyz / max(1. - X.w, 1e-4);
}`;

const ramp = v => v * v * (3 - 2 * v), clamp01 = v => Math.min(1, Math.max(0, v));
export const twistAngle = (z, theta) => theta * ramp(clamp01((z - TWIST.z0) / (TWIST.z1 - TWIST.z0)));

// where a point of the flat map is drawn, and how the local axes are turned there.
// region: 'twist' (corridor B), 'fold' (the hall), 'rigid' (corridor D and the room), anything else stays flat.
// returns { p: [x, y, z], x: [...], y: [...], z: [...] } with the images of the three axes
export function frame(p, region, { theta = 0, fold = 0 } = {}) {
  let q = [...p], X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1];
  if (region === 'fold') {
    const s = p[2] - FOLD.z;
    if (s > 0 && fold > 1e-4) {
      const k = fold / FOLD.R, a = Math.min(s, Math.PI * FOLD.R), f = a * k, c = Math.cos(f), d = Math.sin(f);
      q = [p[0], (1 - c) / k + d * (s - a) + c * p[1], FOLD.z + d / k + c * (s - a) - d * p[1]]; Y = [0, c, -d]; Z = [0, d, c];
    }
  }
  const a = region === 'twist' ? twistAngle(p[2], theta) : region === 'fold' || region === 'rigid' ? theta : 0;
  if (a) {
    const c = Math.cos(a), s = Math.sin(a), turn = v => [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]];
    const r = turn([q[0] - TWIST.x, q[1] - TWIST.y, q[2]]); q = [r[0] + TWIST.x, r[1] + TWIST.y, r[2]]; X = turn(X); Y = turn(Y); Z = turn(Z);
  }
  return { p: q, x: X, y: Y, z: Z };
}

// ------------------------------------------------------------------ the endless corridors
// Three families of corridors run along x, y and z on a 12 m grid and never touch. All are put together from 3 m pieces (cells.glb).
export const PITCH = 12;
export function hash(...a) { let h = 2166136261; for (const x of a) { h ^= x + 1000; h = Math.imul(h, 16777619); h ^= h >>> 13; } h = Math.imul(h ^ h >>> 16, 2246822507); return ((h ^ h >>> 13) >>> 0) / 4294967296; }
// family 0 runs along x, 1 along y, 2 along z. (i, j) numbers the corridor, k the piece. Returns the axes and the origin of the piece.
export function cell(f, i, j, k) {
  const c = f === 0 ? [0, PITCH * i, PITCH * j] : f === 1 ? [PITCH * i + 6, 0, PITCH * j + 6] : [PITCH * i, PITCH * j + 6, 0];
  const rot = v => f === 0 ? v : f === 1 ? [v[2], v[0], v[1]] : [v[1], v[2], v[0]], up = v => [v[0], v[2], -v[1]];              // worked out with z up, handed over with y up
  const o = rot([3 * k, 0, -1.5]).map((v, n) => v + c[n]); o[2] += 1.5;
  return { origin: up(o), x: up(rot([1, 0, 0])), y: up(rot([0, 0, 1])), z: up(rot([0, -1, 0])), centre: up(rot([1.5, 0, 1.5]).map((v, n) => v + o[n])) };
}
export const exists = (f, i, j) => (f === 0 && i >= 0 && i <= 2 && Math.abs(j) < 2) || hash(f, i, j, 77) > .44;
export const kind = (f, i, j, k) => { if (f === 0 && j === 0 && (i === 0 || i === 1)) return k === 2 ? 'half' : 'shut'; const h = hash(f, i, j, Math.floor(k / 2), 5); return h < .12 ? 'shut' : h < .27 ? 'half' : 'open'; };
