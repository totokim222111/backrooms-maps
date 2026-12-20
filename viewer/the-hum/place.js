// The Hum as a place: where things stand, what they run into, how the room folds open. Axes of the film: x to the right, y ahead, z up, metres.
import {mul, move, turn, cross, add} from './engine.js';
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sst = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, quint = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10); };
export const EYE = 1.62, AX = 2.4, AY = 59.4, WY = 65.52, FAR = 30, SHUT = .26, yB = g => WY + g + 6.12, LOOP = [AX, yB(SHUT) + 13.8];                                          // LOOP: from the hall to the hall behind the last doorway
export const LH = [-28.8, -10.8, 3.6, 4.8, 16, 14, 2.7], LC = [2.4, 17.7, 1000, 3.6, 0, 11, 2.7], LR = (y, x = AX) => [x - 1.5, y, 3, 1000, 1, 0, 3];
export const gap = k => lerp(FAR, SHUT, quint(0, 1, k));
const rot = (a, v) => { const c = Math.cos(a), s = Math.sin(a); return [c * v[0] - s * v[2], v[1], s * v[0] + c * v[2]]; };
/** the hollow: one leaf of office, 176 times, folded like the skin of an accordion. k 0 open, 1 closed. Rows of 3 x 4 matrices */
export function hollow(k, t) {
  const p = lerp(11.6, 4.1, quint(0, 1, k)), th = Math.asin(p / 14.4), o = [], n = 16, dr = Math.sin(t * .21) * .02;
  for (const [off, rad] of [[0, 14.4], [Math.PI / 4, 22.6]]) for (let s = 0; s < 4; s++) { const a = off + s * Math.PI / 2 + dr, out = rot(a, [0, 0, -1]); for (let i = -6; i < n; i++) { const e = i & 1 ? -1 : 1, yl = add(out.map(x => x * Math.cos(th)), [0, 1, 0], e * Math.sin(th)), zl = add(out.map(x => -x * Math.sin(th)), [0, 1, 0], e * Math.cos(th)), xl = cross(yl, zl), P = [AX + out[0] * rad, WY + 5 + (i + (i & 1 ? 1 : 0)) * p, 1.5 + out[2] * rad]; o.push(xl[0], yl[0], zl[0], P[0], xl[1], yl[1], zl[1], P[1], xl[2], yl[2], zl[2], P[2]); } }
  return new Float32Array(o);
}
const hinge = (ax, a, p) => mul(mul(move(...p), turn(ax, a)), move(-p[0], -p[1], -p[2]));
/** walls of the room about their lower edges, the ceiling about its rear edge. k 0 room, 1 laid open */
export function leaves(k) { const D = Math.PI / 180, b = (i, a) => { const x = clamp((k - i * .16) / .52); return a * D * (x * x * (3 - 2 * x)) * (1 + .03 * Math.sin(x * 9) * x * (1 - x) * 4); }; return {north: hinge('x', -b(0, 180), [0, 6.06, -.14]), east: hinge('y', b(1, 118), [3.06, 0, -.14]), west: hinge('y', -b(2, 118), [-3.06, 0, -.14]), ceil: hinge('x', b(3, 104), [0, -.06, 3.05])}; }
export const DOOR = {x: AX - .454, y: 15.7, w: .908}, WINDOW = WY - .06;
/** The corridor stands where the hall goes on behind its wall. Which of the two you are in depends on the way you came: hall, or corridor and room */
export const THRESHOLD = 15.75, enter = (z, y0, p) => z === 'hall' ? y0 < THRESHOLD && p[1] >= THRESHOLD && Math.abs(p[0] - AX) < .6 ? 'corridor' : 'hall' : p[1] < THRESHOLD ? 'hall' : p[1] < 59.25 ? 'corridor' : 'room';
/** boxes to run into where you are: [x0, x1, y0, y1] */
export function solids(coll, o, place = 'hall') {
  const B = [], hall = coll.filter(c => c[0] === 'hall').map(c => [c[1][0], c[2][0], c[1][1], c[2][1]]), put = (...b) => B.push(b);
  const room = (x, y, s, wall, jamb = .3) => { const R = (a, b, c, d) => put(...(s > 0 ? [x + a, x + b, y + c, y + d] : [x - b, x - a, y - d, y - c])); R(-3.3, -.6, -jamb, 0); R(.6, 3.3, -jamb, 0); R(-3.4, -3, -.3, 6.3); R(3, 3.4, -.3, 6.3); if (wall) R(-3, 3, 5.75, 6.3); };
  for (const b of hall) if (place !== 'hall' && b[3] > 15.95) continue; else if (b[2] === 15.6 && b[0] < AX && b[1] > AX) { put(b[0], AX - .46, 15.6, 15.9); put(AX + .46, b[1], 15.6, 15.9); } else B.push(b);
  if (place === 'hall') { put(-31.5, -31.2, -14, 60); put(31.2, 31.5, -14, 60); put(-32, 32, 58.8, 59.1); put(-32, -.6, -13.5, -13.2); put(.6, 32, -13.5, -13.2); room(0, -13.8, -1, true); }
  if (o.door < .6) put(AX - .46, AX + .46, 15.6, 15.9); else put(AX - .52, AX - .44, 15, 15.7);
  if (place === 'hall') return B;
  put(.9, 1.2, 15.9, 59.1); put(3.6, 3.9, 15.9, 59.1); room(AX, AY, 1, o.fold < .98 || o.close < .995); room(AX, yB(gap(o.close)), -1, o.close < .995 || o.past, .6); return B;
}
/** first box along a ray in the plan: distance, normal */
export function ray(B, p, d, max) { let best = max, n = null; for (const b of B) { let t0 = 0, t1 = best, q = null; for (const i of [0, 1]) { const lo = b[i * 2], hi = b[i * 2 + 1]; if (Math.abs(d[i]) < 1e-9) { if (p[i] < lo || p[i] > hi) { t1 = -1; break; } continue; } let a = (lo - p[i]) / d[i], c = (hi - p[i]) / d[i], s = -1; if (a > c) { [a, c] = [c, a]; s = 1; } if (a > t0) { t0 = a; q = i ? [0, s, 0] : [s, 0, 0]; } t1 = Math.min(t1, c); if (t0 > t1) break; } if (t0 <= t1 && q && t0 < best) { best = t0; n = q; } } return n && {t: best, n}; }
/** out of the boxes: p is moved, r is my half width. Returns whether something was in the way */
export function push(B, p, r) { let hit = null; for (let k = 0; k < 3; k++) for (const b of B) { const x = clamp(p[0], b[0], b[1]), y = clamp(p[1], b[2], b[3]), dx = p[0] - x, dy = p[1] - y, d = Math.hypot(dx, dy); if (d >= r) continue; if (d > 1e-6) { p[0] = x + dx / d * r; p[1] = y + dy / d * r; hit = [dx / d, dy / d, 0]; } else { const q = [p[0] - b[0], b[1] - p[0], p[1] - b[2], b[3] - p[1]], i = q.indexOf(Math.min(...q)); if (i < 2) { p[0] = i ? b[1] + r : b[0] - r; hit = [i ? 1 : -1, 0, 0]; } else { p[1] = i === 3 ? b[3] + r : b[2] - r; hit = [0, i === 3 ? 1 : -1, 0]; } } } return hit; }
