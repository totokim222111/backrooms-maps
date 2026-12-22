// Riding and floating in the Duck Slides. Plain JavaScript, no dependencies. Metres, seconds, glTF axes (Y up).
// A ring runs down a line under its own weight, climbs the wall of the slide in the bends, shoots out at the end and floats until it drifts into the next mouth.
//
//   import {load, Ring} from './ride/ride.js';
//   const map = await load(cfg, base);          // cfg is scene.json
//   const ring = new Ring(map); ring.begin(0);
//   const pose = ring.step(dt, {forward, turn}); // forward and turn: -1 .. 1.   pose: {hall, position, forward, up, speed, state}
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], len = a => Math.hypot(a[0], a[1], a[2]), norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const G = 9.81, SINK = .55;                                                      // how far the ring hangs below the middle of a pipe of .86 m
export async function load(cfg, base) {
  const r = await fetch(new URL(cfg.ride.lines, base)); if (!r.ok) throw Error(`${cfg.ride.lines} ${r.status}`); const F = new Float32Array(await r.arrayBuffer());
  for (const h of cfg.halls) for (const l of h.lines) { l.P = F.subarray(l.at * 10, (l.at + l.points) * 10); l.length = l.P[(l.points - 1) * 10 + 9]; }      // ten numbers a point: place, forward, up, way so far
  return cfg;
}
/** place, forward, up on a line, s metres from its beginning */
export function on(l, s) {
  let a = 0, b = l.points - 1; while (b - a > 1) { const m = a + b >> 1; if (l.P[m * 10 + 9] <= s) a = m; else b = m; } const x = l.P[a * 10 + 9], y = l.P[b * 10 + 9], k = clamp((s - x) / (y - x || 1), 0, 1), q = i => l.P[a * 10 + i] * (1 - k) + l.P[b * 10 + i] * k, f = norm([q(3), q(4), q(5)]); let u = [q(6), q(7), q(8)]; u = norm(add(u, f, -dot(u, f))); return {p: [q(0), q(1), q(2)], f, u};
}
export class Ring {
  constructor(map) { this.map = map; this.begin(0); }
  /** in the pool of a hall. spot: which of its places */
  begin(hall, spot = 0) { const h = this.map.halls[hall], b = h.begin[spot] || h.begin[0]; this.hall = hall; this.pool = b.pool || 0; this.line = null; this.p = [...b.position]; this.u = [...h.pools[this.pool].up]; this.f = norm(b.forward); this.v = [0, 0, 0]; this.state = 'float'; this.phi = this.om = 0; this.dip = 0; this.dv = 0; this.time = 0; return this; }
  /** onto a line, s metres from its beginning */
  board(hall, line, s = 0, speed = 3) { this.hall = hall; this.line = this.map.halls[hall].lines.findIndex(l => l.name === line); this.s = s; this.speed = speed; this.phi = this.om = 0; this.state = 'ride'; return this; }
  down(l, q) { return l.sticks ? q.u.map(v => -v * G) : [0, -G * (l.turned ? -1 : 1), 0]; }
  ride(dt) {
    const l = this.map.halls[this.hall].lines[this.line], q = on(l, this.s), g = this.down(l, q);
    if (l.film) { this.speed = l.film; } else { const a = dot(g, q.f) - l.drag * this.speed * this.speed - .03 * G; this.speed = clamp(this.speed + a * dt, l.slow, l.fast); }
    // the bend throws the ring outwards: it swings like a pendulum in the round of the slide
    const e = .6, q2 = on(l, Math.min(this.s + e, l.length)), K = add(q2.f, q.f, -1).map(v => v / e), side = cross(q.f, q.u), eff = add(add(g, q.f, -dot(g, q.f)), K, -this.speed * this.speed), want = l.film ? 0 : Math.atan2(dot(eff, side), -dot(eff, q.u)), w2 = len(eff) / .52;
    this.om += (w2 * Math.sin(want - this.phi) - 2 * this.om) * dt; this.phi = clamp(this.phi + this.om * dt, -l.lean, l.lean); const c = Math.cos(this.phi), s = Math.sin(this.phi), out = add(q.u.map(v => -v * c), side, s);
    this.u = out.map(v => -v); this.f = q.f; this.p = l.film ? q.p : add(q.p, out, SINK); this.s += this.speed * dt; this.v = q.f.map(v => v * this.speed);
    if (this.s >= l.length) this.leave(l);
  }
  leave(l) {
    const n = l.next; if (n.line) { const v = this.speed, h = this.map.halls.findIndex(q => q.id === n.hall); this.board(h, n.line, n.s || 0, v); return; }
    if (n.hall) { this.begin(this.map.halls.findIndex(q => q.id === n.hall), n.spot || 0); return; }
    this.pool = n.pool || 0; this.line = null; this.state = l.film ? 'float' : 'air'; this.up = this.map.halls[this.hall].pools[this.pool].up;
  }
  /** height above the water of the pool we belong to */
  height() { const q = this.map.halls[this.hall].pools[this.pool]; return dot(q.up, this.p) - q.level; }
  float(dt, {forward = 0, turn = 0}) {
    const h = this.map.halls[this.hall], q = h.pools[this.pool], u = q.up, flat = v => add(v, u, -dot(v, u)); this.time += dt;
    if (this.state === 'air') { this.v = add(this.v, u, -G * dt); this.p = add(this.p, this.v, dt); if (this.height() < 0) { this.fell = Math.abs(dot(this.v, u)); this.dv = -Math.min(this.fell, 9); this.v = flat(this.v).map(v => v * .8); this.p = add(this.p, u, -this.height()); this.dip = 0; this.state = 'float'; this.splash = this.fell; } this.u = norm(this.u.map((v, i) => v + (u[i] - v) * Math.min(1, dt * 4))); return; }
    const a = -turn * dt * 1.5, c = Math.cos(a), s = Math.sin(a); let f = norm(flat(this.f)); f = norm(add(f.map(v => v * c), cross(u, f), s)); this.f = f; this.v = add(this.v, f, forward * dt * 2.2);
    for (const z of h.pulls || []) { const d = flat(add(z.to, this.p, -1)), r = len(d); if (z.pool === undefined || z.pool === this.pool) if (r < z.reach && r > .05) this.v = add(this.v, d, dt * z.strength * (1 - r / z.reach) / r); }
    this.v = flat(this.v).map(v => v * Math.exp(-dt * .55)); let p = add(this.p, this.v, dt);
    for (let k = 0; k < 3; k++) { if (Math.abs(u[k]) > .5) continue; const lo = q.min[k] + .7, hi = q.max[k] - .7; if (p[k] < lo) { p[k] = lo; this.v[k] = Math.abs(this.v[k]) * .4; } if (p[k] > hi) { p[k] = hi; this.v[k] = -Math.abs(this.v[k]) * .4; } }
    for (const b of h.blocks || []) { const x = clamp(p[0], b[0], b[2]), z = clamp(p[2], b[1], b[3]), dx = p[0] - x, dz = p[2] - z, r = Math.hypot(dx, dz); if (r > .66 || Math.abs(u[1]) < .5) continue; if (r > 1e-4) { p[0] = x + dx / r * .66; p[2] = z + dz / r * .66; const n = [dx / r, 0, dz / r], k = dot(this.v, n); if (k < 0) this.v = add(this.v, n, -1.4 * k); } else { p = this.p; this.v = this.v.map(v => -v * .3); } }
    this.dv += (-this.dip * 22 - this.dv * 3.2) * dt; this.dip += this.dv * dt; this.p = add(p, u, q.level + this.dip - dot(u, p)); const t = this.time, w = .02; this.u = norm(add(add(u, f, w * Math.sin(t * 1.9)), cross(u, f), w * Math.sin(t * 1.3 + 2)));
    for (let i = 0; i < h.lines.length; i++) { const l = h.lines[i]; if (!l.enter || (l.pool || 0) !== this.pool) continue; const d = flat(add(l.enter.position, this.p, -1)); if (len(d) < l.enter.radius && dot(this.v, l.enter.forward) > -.4) { this.board(this.hall, l.name, 0, Math.max(len(this.v), l.slow)); return; } }
    if (h.door && this.pool === 0 && len(flat(add(h.door.position, this.p, -1))) < h.door.radius) this.begin(this.map.halls.findIndex(q => q.id === h.door.hall));
  }
  step(dt, input = {}) { this.splash = 0; for (let n = Math.ceil(dt / .008), i = 0; i < n; i++) this.state === 'ride' ? this.ride(dt / n) : this.float(dt / n, input); return {hall: this.hall, position: this.p, forward: this.f, up: this.u, speed: this.state === 'ride' ? this.speed : len(this.v), state: this.state, splash: this.splash}; }
}
