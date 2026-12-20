// What can be heard is real. A list of sounds, each a ring that runs over the floor and up the walls, and the question how much of a place can be heard right now.
// Plain JavaScript without dependencies. The same numbers go to waves.glsl. Any axes, any unit: give speed and reach in yours.
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export class Waves {
  constructor({speed = 3.2, most = 24} = {}) { Object.assign(this, {speed, most, list: []}); }
  /** p: place, reach: how far it carries, hold: metres behind the front that stay real, fade: metres until it is drawn again, glow: how bright the ring is, color */
  add(p, {reach = 8, hold = 1.2, fade = 1.3, glow = .8, color = [1, .7, .34], speed = this.speed, at = 0} = {}) { const e = {p: [...p], R: reach, hold, fade, e0: glow, e: glow, c: color, v: speed, a: -at, r: 0, m: 1}; this.list.push(e); if (this.list.length > this.most) this.list.shift(); return e; }
  step(dt) { for (const e of this.list) { e.a += dt; e.r = Math.max(0, e.a * e.v); e.e = e.e0 * Math.exp(-Math.max(0, e.a) * .28); } this.list = this.list.filter(e => e.r < e.R * 1.02 + e.hold + e.fade * 2 + 1); }
  /** 0 silent, only drawn. 1 loud, real */
  at(p) { let m = 0; for (const e of this.list) { if (e.a < 0) continue; const d = Math.hypot(p[0] - e.p[0], p[1] - e.p[1], p[2] - e.p[2]), x = e.r - d; if (x > 0) m = Math.max(m, (1 - sm(.6, 1, d / e.R)) * (1 - sm(e.hold, e.hold + e.fade, x))); } return m; }
  /** for waves.glsl: uniform vec4 uEa[24], uEb[24], uEc[24]; uniform int uNE */
  uniforms(n = this.most) { const a = new Float32Array(n * 4), b = new Float32Array(n * 4), c = new Float32Array(n * 4), L = this.list.filter(e => e.a >= 0).slice(-n); L.forEach((e, i) => { a.set([...e.p, e.r], i * 4); b.set([e.R, e.hold, e.fade, e.e], i * 4); c.set([...e.c, e.m], i * 4); }); return {uEa: a, uEb: b, uEc: c, uNE: L.length}; }
  shift(d) { for (const e of this.list) e.p = e.p.map((x, i) => x + d[i]); }
}
