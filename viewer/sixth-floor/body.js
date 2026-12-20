// Somebody who walks where down can be any direction. No dependencies. Vectors are arrays [x, y, z].
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => add(a, b, -1), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], len = a => Math.hypot(a[0], a[1], a[2]), norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const turn = (v, k, a) => { const c = Math.cos(a), s = Math.sin(a), d = dot(k, v) * (1 - c), x = cross(k, v); return [v[0] * c + x[0] * s + k[0] * d, v[1] * c + x[1] * s + k[1] * d, v[2] * c + x[2] * s + k[2] * d]; };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/** Triangles in a grid of cells. tris: nine numbers each, tag: one number per triangle. */
export class Ground {
  constructor(tris, tag, cell = 4) {
    this.t = tris; this.tag = tag; this.cell = cell; this.map = new Map(); this.seen = new Uint32Array(tris.length / 9); this.round = 0; const s = cell, e = .01;
    for (let i = 0; i < tris.length / 9; i++) {
      const p = [0, 3, 6].map(k => [tris[i * 9 + k], tris[i * 9 + k + 1], tris[i * 9 + k + 2]]), lo = [0, 1, 2].map(k => Math.floor((Math.min(p[0][k], p[1][k], p[2][k]) - e) / s)), hi = [0, 1, 2].map(k => Math.floor((Math.max(p[0][k], p[1][k], p[2][k]) + e) / s)), n = norm(cross(sub(p[1], p[0]), sub(p[2], p[0]))), d = dot(n, p[0]), r = s / 2 * (Math.abs(n[0]) + Math.abs(n[1]) + Math.abs(n[2])) + e;
      for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++) { if (Math.abs((x + .5) * s * n[0] + (y + .5) * s * n[1] + (z + .5) * s * n[2] - d) > r) continue; const k = this.key(x, y, z); let l = this.map.get(k); if (!l) this.map.set(k, l = []); l.push(i); }
    }
  }
  key(x, y, z) { return (x + 512) * 1048576 + (y + 512) * 1024 + z + 512; }
  near(lo, hi) { const s = this.cell, o = []; this.round++; for (let x = Math.floor(lo[0] / s); x <= Math.floor(hi[0] / s); x++) for (let y = Math.floor(lo[1] / s); y <= Math.floor(hi[1] / s); y++) for (let z = Math.floor(lo[2] / s); z <= Math.floor(hi[2] / s); z++) for (const i of this.map.get(this.key(x, y, z)) || []) if (this.seen[i] !== this.round) { this.seen[i] = this.round; o.push(i); } return o; }
  /** deepest contact of a round bar from a to b with radius r: { normal, depth, tag } or null */
  contact(a, b, r, list) {
    let best = null, t = this.t;
    for (const i of list) {
      const o = i * 9, A = [t[o], t[o + 1], t[o + 2]], B = [t[o + 3], t[o + 4], t[o + 5]], C = [t[o + 6], t[o + 7], t[o + 8]]; const [p, q] = closest(a, b, A, B, C), d = sub(p, q), l = len(d);
      if (l >= r) continue; let n; if (l > 1e-5) n = [d[0] / l, d[1] / l, d[2] / l]; else { n = norm(cross(sub(B, A), sub(C, A))); if (dot(n, sub([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], A)) < 0) n = n.map(v => -v); }
      if (!best || r - l > best.depth) best = { normal: n, depth: r - l, tag: this.tag[i] };
    }
    return best;
  }
}
function onTriangle(p, a, b, c) {                                                    // closest point of a triangle
  const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap); if (d1 <= 0 && d2 <= 0) return a; const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp); if (d3 >= 0 && d4 <= d3) return b;
  const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return add(a, ab, d1 / (d1 - d3)); const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp); if (d6 >= 0 && d5 <= d6) return c;
  const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return add(a, ac, d2 / (d2 - d6)); const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return add(b, sub(c, b), (d4 - d3) / (d4 - d3 + d5 - d6));
  const k = 1 / (va + vb + vc); return add(add(a, ab, vb * k), ac, vc * k);
}
function lines(a, b, c, d) {                                                        // closest points of two segments
  const u = sub(b, a), v = sub(d, c), w = sub(a, c), A = dot(u, u), E = dot(v, v), f = dot(v, w), e = dot(u, w), g = dot(u, v), m = A * E - g * g; let s = m > 1e-9 ? clamp((g * f - e * E) / m, 0, 1) : 0, t = E > 1e-12 ? (g * s + f) / E : 0; if (t < 0) { t = 0; s = clamp(-e / A, 0, 1); } else if (t > 1) { t = 1; s = clamp((g - e) / A, 0, 1); } return [add(a, u, s), add(c, v, t)];
}
function closest(a, b, A, B, C) {                                                  // closest points of a segment and a triangle
  const n = cross(sub(B, A), sub(C, A)), da = dot(n, sub(a, A)), db = dot(n, sub(b, A));
  if (da * db < 0) { const p = add(a, sub(b, a), da / (da - db)), q = onTriangle(p, A, B, C); if (len(sub(p, q)) < 1e-6) return [p, p]; }
  let best = [a, onTriangle(a, A, B, C)], l = len(sub(...best)); for (const c of [() => [b, onTriangle(b, A, B, C)], () => lines(a, b, A, B), () => lines(a, b, B, C), () => lines(a, b, C, A)]) { const q = c(), m = len(sub(q[0], q[1])); if (m < l) { l = m; best = q; } } return best;
}

const R = .30, HALFLEN = .56, EYE = .74, GRAVITY = 9.81;                            // 1.72 m tall, eyes at 1.6 m
export class Walker {
  constructor(ground) { this.ground = ground; this.centre = [0, 0, 0]; this.up = [0, 1, 0]; this.forward = [0, 0, -1]; this.pitch = 0; this.velocity = [0, 0, 0]; this.stood = 0; this.wet = 0; this.bob = 0; this.fly = false; }
  /** feet at p, upright along up, looking along forward */
  place(p, up, forward) { this.up = norm(up); this.centre = add(p, this.up, R + HALFLEN + .02); this.velocity = [0, 0, 0]; this.look(forward); this.stood = 0; this.wet = 0; this.dry = [p, this.up]; }
  look(d) { const u = this.up, v = dot(norm(d), u); this.pitch = Math.asin(clamp(v, -1, 1)); const f = sub(d, u.map(x => x * dot(d, u))); this.forward = len(f) > 1e-3 ? norm(f) : norm(cross(u, Math.abs(u[0]) < .9 ? [1, 0, 0] : [0, 0, 1])); }
  get feet() { return add(this.centre, this.up, -(R + HALFLEN)); }
  get eye() { return add(this.centre, this.up, EYE + Math.sin(this.bob) * .010); }
  get direction() { return norm(add(this.forward.map(v => v * Math.cos(this.pitch)), this.up, Math.sin(this.pitch))); }
  turnHead(dx, dy) { this.forward = norm(turn(this.forward, this.up, -dx)); this.pitch = clamp(this.pitch - dy, -1.55, 1.55); }
  /** leans the body so that its up becomes u, at most by an angle */
  lean(u, most) {
    const c = clamp(dot(this.up, u), -1, 1), a = Math.acos(c); if (a < 1e-5) return; let k = cross(this.up, u); k = len(k) > 1e-4 ? norm(k) : cross(this.up, this.forward).map(v => -v); const b = Math.min(a, most);
    this.up = norm(turn(this.up, k, b)); const f = turn(this.forward, k, b); this.forward = norm(sub(f, this.up.map(v => v * dot(f, this.up))));
  }
  /** dt seconds. down: unit vector or zero. want: { x, z, run, jump }, x to the right and z ahead */
  step(dt, down, want) {
    const heavy = len(down) > .5, up = heavy ? down.map(v => -v) : this.up; if (heavy && !this.fly) this.lean(up, dt * 2.5); const side = cross(this.forward, this.up);
    if (this.fly || !heavy) { const d = add(this.direction.map(v => v * want.z), side, want.x); if (this.fly) { const v = want.run ? 45 : 12; this.velocity = this.velocity.map((q, i) => q + (d[i] * v + this.up[i] * (want.jump ? v * .6 : 0) - q) * (1 - Math.exp(-dt * 5))); } else this.velocity = this.velocity.map((q, i) => (q + d[i] * 5 * dt) * Math.exp(-dt * .25)); }
    else {
      const flat = d => { const f = sub(d, up.map(v => v * dot(d, up))); return len(f) > 1e-4 ? norm(f) : f; }, speed = want.run ? 6.2 : 1.9, f = flat(this.forward), s = flat(side); let d = add(f.map(v => v * want.z), s, want.x); if (len(d) > 1) d = norm(d);
      let fall = dot(this.velocity, up), v = sub(this.velocity, up.map(q => q * fall)); const k = 1 - Math.exp(-dt * (this.stood > 0 ? 10 : 1.2)); v = v.map((q, i) => q + (d[i] * speed - q) * k); fall = Math.max(fall - GRAVITY * dt, -32); if (this.stood > 0 && want.jump) { fall = 4.6; this.stood = 0; } this.velocity = add(v, up, fall); this.bob += this.stood > 0 ? dt * len(v) * 4.2 : 0;
    }
    this.stood = Math.max(0, this.stood - dt); this.centre = add(this.centre, this.velocity, dt); let wet = false; if (this.fly) return;
    const reach = R + HALFLEN + .2, list = this.ground.near(this.centre.map(v => v - reach), this.centre.map(v => v + reach));
    for (let i = 0; i < 5; i++) {
      const c = this.ground.contact(add(this.centre, this.up, -HALFLEN), add(this.centre, this.up, HALFLEN), R, list); if (!c || c.depth < 1e-5) break; const into = dot(this.velocity, c.normal); this.centre = add(this.centre, c.normal, c.depth); if (into < 0) this.velocity = add(this.velocity, c.normal, -into);
      if (heavy && dot(c.normal, up) > .5) { this.stood = .12; if (c.tag) wet = true; else if (dot(up, this.up) > .99) this.dry = [this.feet, this.up]; }
    }
    this.wet = wet ? this.wet + dt : 0;
  }
}
