// Things that move by themselves, and things that are undone when somebody comes near. MIT, totokim222111
import {pose, zup} from './engine.js';
const NEAR = 2.7, FAR = 7;      // metres. an event starts when one is nearer than NEAR, and is made ready again when one is farther away than FAR
export class Events {
  constructor(r) {
    const E = r.J.events || [], own = new Set(E.map(e => e.animation)); this.r = r; this.loops = Object.keys(r.anims).filter(n => !own.has(n)); this.list = E.map(e => ({...e, p: zup(e.position), t: 0, on: false, done: false}));
    for (const e of E) for (const m of r.L) if (m.userData.group === e.after) m.userData.off = true;      // the end of the animation looks like this node, so it is not shown twice
    for (const m of r.L) if (m.userData.name === 'candle_flame') this.flame = m;
    for (const e of this.list) pose(r, e.animation, 0);
  }
  /** dt: seconds, T: the clock, p: the eye */
  step(dt, T, p, GL) {
    const {r} = this; for (const n of this.loops) { const A = r.anims[n].times; pose(r, n, T % A[A.length - 1]); }
    for (const e of this.list) { const d = Math.hypot(e.p[0] - p[0], e.p[1] - p[1], e.p[2] - p[2]); if (!e.on && !e.done && d < NEAR) e.on = true; if (e.on) { e.t += dt * .9; if (e.t >= e.seconds) { e.t = e.seconds; e.on = false; e.done = true; } pose(r, e.animation, e.t); } else if (e.done && d > FAR) { e.done = false; e.t = 0; pose(r, e.animation, 0); } }
    if (this.flame) { const m = this.flame.material.uniforms.uObj.value.elements; GL.uFk.value.set(m[12], m[13], m[14], .055 * (Math.sin(T * 5.1) * .4 + Math.sin(T * 8.7 + 1) * .3 + Math.sin(T * 2.3 + 2) * .5)); }
  }
}
