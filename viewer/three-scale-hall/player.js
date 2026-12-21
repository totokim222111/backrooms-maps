// Somebody who falls slowly, steers in the air, lands, walks and floats up again. metres, z up. MIT, totokim222111
import {Ground} from '../sixth-floor/body.js';
const R = .27, HALF = .55, EYE = .72, add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const box = {x0: 1.1 + R};
/** the grid of a room's collision triangles, built in slices so that no frame waits for it */
export async function ground(tris, cell, pause) {
  const g = new Ground(new Float32Array(0), [], cell), n = tris.length / 9; g.t = tris; g.tag = new Uint8Array(n); g.seen = new Uint32Array(n); let t0 = performance.now();
  for (let i = 0; i < n; i++) {
    if ((i & 255) === 0 && performance.now() - t0 > 4) { await pause(); t0 = performance.now(); } const o = i * 9, lo = [], hi = []; for (let k = 0; k < 3; k++) { lo.push(Math.floor((Math.min(tris[o + k], tris[o + 3 + k], tris[o + 6 + k]) - .01) / cell)); hi.push(Math.floor((Math.max(tris[o + k], tris[o + 3 + k], tris[o + 6 + k]) + .01) / cell)); }
    const a = [tris[o + 3] - tris[o], tris[o + 4] - tris[o + 1], tris[o + 5] - tris[o + 2]], b = [tris[o + 6] - tris[o], tris[o + 7] - tris[o + 1], tris[o + 8] - tris[o + 2]], N = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], l = Math.hypot(...N) || 1, d = (N[0] * tris[o] + N[1] * tris[o + 1] + N[2] * tris[o + 2]) / l, r = cell / 2 * (Math.abs(N[0]) + Math.abs(N[1]) + Math.abs(N[2])) / l + .02;
    for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++) { if (Math.abs(((x + .5) * N[0] + (y + .5) * N[1] + (z + .5) * N[2]) * cell / l - d) > r) continue; const k = g.key(x, y, z), L = g.map.get(k); L ? L.push(i) : g.map.set(k, [i]); }
  } return g;
}
/** the triangles whose own box touches the box lo..hi. rows of small things fill a cell with hundreds of others */
function near(g, lo, hi) { const t = g.t; return g.near(lo, hi).filter(i => { const o = i * 9; for (let k = 0; k < 3; k++) { const a = t[o + k], b = t[o + 3 + k], c = t[o + 6 + k]; if (a < lo[k] && b < lo[k] && c < lo[k] || a > hi[k] && b > hi[k] && c > hi[k]) return false; } return true; }); }
export class Player {
  constructor() { this.eye = [0, 0, 5]; this.v = [0, 0, -2]; this.yaw = 0; this.pitch = -.4; this.fly = false; this.stood = 0; this.step = 0; this.ground = null; }
  get dir() { const c = Math.cos(this.pitch); return [Math.sin(this.yaw) * c, Math.cos(this.yaw) * c, Math.sin(this.pitch)]; }
  look(d) { this.pitch = Math.asin(Math.max(-1, Math.min(1, d[2] / Math.hypot(...d)))); if (Math.hypot(d[0], d[1]) > 1e-3) this.yaw = Math.atan2(d[0], d[1]); }
  head(dx, dy) { this.yaw += dx; this.pitch = Math.max(-1.57, Math.min(1.57, this.pitch - dy)); }
  /** want: { x, z, run, up }. here: { fall, exit [x, y, z], in0, in1, h0, h1 } */
  go(dt, want, here) {
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), w = [s * want.z + c * want.x, c * want.z - s * want.x], l = Math.hypot(...w); if (l > 1) { w[0] /= l; w[1] /= l; } const mix = (a, b, k) => a + (b - a) * (1 - Math.exp(-dt * k)), v = this.v;
    if (this.fly) { const d = this.dir, q = want.run ? 24 : 6; for (let i = 0; i < 3; i++) v[i] = mix(v[i], (d[i] * want.z + [c, -s, 0][i] * want.x + (i === 2 && want.up ? .7 : 0)) * q, 6); this.eye = add(this.eye, v, dt); return; }
    const wet = here.water && this.eye[2] - .25 < here.water.level && this.eye[2] - EYE > here.water.bottom - .1 && !(here.in1 && here.h1 > -.2); this.wet = !!wet; const shaft = here.in0 && here.h0 < 7.8 || here.in1 && here.h1 > 0, fall = shaft ? 2 : here.fall, stands = this.stood > 0;
    if (stands) { const q = want.run ? 5.2 : 2.1; v[0] = mix(v[0], w[0] * q, 11); v[1] = mix(v[1], w[1] * q, 11); v[2] -= 9 * dt; if (want.up) { v[2] = Math.max(v[2], 3.4); this.stood = 0; } this.step += Math.hypot(v[0], v[1]) * dt; }
    else if (wet) {      // slower than in the air: one goes where one looks, and sinks a little when one does nothing
      const d = this.dir, q = want.run ? 3.6 : 1.7, top = here.water.level + .12; let tx = d[0] * want.z * q + c * want.x * q, ty = d[1] * want.z * q - s * want.x * q, tz = d[2] * want.z * q + (want.up ? 1.5 : l < .05 ? -.42 : -.10); const ex = here.exit[0] - this.eye[0], ey = here.exit[1] - this.eye[1]; if (l < .05 && Math.hypot(ex, ey) < 5) { tx += Math.max(-.8, Math.min(.8, ex * .5)); ty += Math.max(-.8, Math.min(.8, ey * .5)); }
      v[0] = mix(v[0], tx, 1.2); v[1] = mix(v[1], ty, 1.2); v[2] = mix(v[2], tz, v[2] < -1.8 ? 2.6 : 1.3); if (want.up && this.eye[2] > top - .3) v[2] = Math.max(v[2], 2.4); }
    else { const q = shaft ? 1.1 : want.run ? 11 : 4.2, k = l > .05 ? 2.6 : 1.3; let tx = w[0] * q, ty = w[1] * q; const e = here.in0 && here.h0 < 8.6 ? [0, 0] : [here.exit[0], here.exit[1]], ex = e[0] - this.eye[0], ey = e[1] - this.eye[1], far = Math.hypot(ex, ey), above = this.eye[2] - here.exit[2]; if (l < .05 && (shaft || far < 5 && above < 9 && above > -9)) { tx += ex * .9; ty += ey * .9; }
      v[0] = mix(v[0], tx, k); v[1] = mix(v[1], ty, k); v[2] = mix(v[2], want.up ? Math.min(3.4, fall * 1.15) : -fall, v[2] < -fall ? 3 : 1.7); }
    this.stood = Math.max(0, this.stood - dt); const n = Math.max(1, Math.ceil(Math.hypot(...v) * dt / .12)); for (let i = 0; i < n; i++) { this.eye = add(this.eye, v, dt / n); this.touch(here); }
  }
  touch(here) {
    const g = this.ground; let m = add(this.eye, [0, 0, -EYE]); const v = this.v;
    for (const [on, x, y] of [[here.in0 && m[2] + HALF > 0, 0, 0], [here.in1 && m[2] - HALF < here.exit[2], here.exit[0], here.exit[1]]]) if (on) { const a = here.turn || 0; for (const [i, o] of [[0, x], [1, y]]) { const d = m[i] - o, lim = box.x0 - 2 * R; if (a % 90 === 0 && Math.abs(d) > lim && Math.abs(d) < 1.6) { m[i] = o + Math.sign(d) * lim; if (v[i] * d > 0) v[i] = 0; } } }
    if (g) { const q = R + HALF + .1, list = near(g, m.map(x => x - q), m.map(x => x + q)); for (let i = 0; i < 6; i++) { const c = g.contact(add(m, [0, 0, -HALF]), add(m, [0, 0, HALF]), R, list); if (!c || c.depth < 1e-4) break; m = add(m, c.normal, c.depth); const into = dot(v, c.normal); if (into < 0) for (let k = 0; k < 3; k++) v[k] -= c.normal[k] * into; if (c.normal[2] > .5) this.stood = .14; } }
    this.eye = add(m, [0, 0, EYE]);
  }
}
