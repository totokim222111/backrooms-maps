// What is lit, open, falling or gone. In the film this follows a clock, here it follows where you stand.
import {turn, V} from './engine.js';
const cl = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); }, lerp = (a, b, k) => a + (b - a) * k;
const fl = (t, s = 0) => 1 + .05 * Math.sin(t * 7.3 + s) * Math.sin(t * 2.1 + s * 3) + .035 * Math.sin(t * 13.7 + s * 5);
export const PLACE = {out: ['court', 'gate', 'rooms'], rooms: ['court', 'rooms', 'hall', 'inner'], hall: ['court', 'inner', 'rooms', 'hall', 'gallery'], gallery: ['hall', 'inner', 'gallery', 'bowls'], bowls: ['gallery', 'bowls', 'small'], small: ['bowls', 'small', 'flue'], flue: ['small', 'flue', 'giant'], giant: ['flue', 'giant', 'well'], well: ['giant', 'well', 'last'], last: ['well', 'last', 'throne'], throne: ['last', 'throne'], line: ['throne', 'line', 'linefar']};
export const ALL = ['court', 'gate', 'rooms', 'hall', 'inner', 'gallery', 'bowls', 'small', 'flue', 'giant', 'well', 'last', 'throne', 'line', 'linefar'];
// brightness the film likes in each place, compared with an even picture
const BIAS = {out: -.15, rooms: -.4, hall: -.25, gallery: -.15, bowls: -.45, small: -.45, flue: -.5, giant: -.3, well: -.7, last: -1.1, throne: -.6, line: -.4};
// the pause before the next lamp of the endless line goes out: 99 rooms, the farthest first
const GAP = [...Array(12).keys()].map(i => .62 - .02 * i).concat([...Array(40).keys()].map(i => .38 - .22 * i / 39), Array(30).fill(.15), [...Array(11).keys()].map(i => .17 + .025 * i), [.55, .72, .95, 1.25, 1.7]), OUT = [0]; GAP.forEach(g => OUT.push(OUT.at(-1) + g));
export const DARK = 2.2 + OUT[98];
export class House {
  constructor(E) { this.E = E; this.P = E.J.plan; this.pv = {}; for (const p of E.parts) if (p.dyn) this.pv[p.dyn] = p.pivot; this.t = 0; this.shut = false; this.shutT = -99; this.open = false; this.openT = -99; this.clear(); }
  /** forgets what has happened in the places, not the doors */
  clear() { this.ev = {}; this.line = false; this.dark = null; this.up = 0; }
  since(n) { return n in this.ev ? this.t - this.ev[n] : -99; }
  mark(n) { if (!(n in this.ev)) this.ev[n] = this.t; }
  zone([x, y]) { const P = this.P; if (this.line && y > P.T0 - 99.6 * P.K && (y > P.T0 || Math.abs(x - P.FX) < 1.4)) return 'line'; if (y > P.T0) return 'throne'; if (y > P.WE) return 'last'; if (y > P.G1 + .4) return 'well'; if (y > P.G0 - .3) return 'giant'; if (y > P.Y0) return 'flue'; if (x > 28.35 && y > 55) return 'small'; if (x > 1.35 && y > 55) return 'bowls'; if (y > 31.5) return 'gallery'; if (y < 12.7) return 'out'; if (x > 20.2 || x > 6.75 && y > 26.05) return 'rooms'; return 'hall'; }
  /** turn of a hanging door: it falls and swings a little, or is pulled up again */
  lift(i) { const d = this.t - this.shutT; if (!this.shut) return d > 90 ? -90 : -90 * ss(0, 1.4, d - (2 - i) * .25); const u = d - (2 - i) * .85, T = .52; if (u < 0) return -90; if (u < T) return -90 * (1 - (u / T) ** 2.2); const w = u - T; return -Math.abs(Math.sin(w * 9)) * 7 * Math.exp(-w * 4.2); }
  toggleLifts() { this.shut = !this.shut; this.shutT = this.t; }
  toggleRoyal() { const a = this.royal(); this.open = !this.open; this.openT = this.t - (this.open ? a : 1 - a) * 3.2; }
  royal() { const k = ss(0, 1, (this.t - this.openT) / 3.2); return this.open ? k : 1 - k; }
  /** groups of boxes that stand in the way now */
  solid(g) { return g === 'royal' ? this.royal() < .75 : g.startsWith('lift') ? this.shut && this.lift(+g[4]) > -40 : g !== 'line'; }
  /** how many kan of the well are lit: 68 when you crawl in, 96 when all seven floors burn */
  ladder() { const u = this.since('up'); return u < 0 ? 68 : Math.min(96, 68 + Math.floor(28 * cl((u - 1) / 12.6) + 1e-6)); }
  step(dt, me, fwd) {
    this.t += dt; const P = this.P, [x, y] = me.p, z = this.zone(me.p), h = this.E.J.hole; if (me.fly) return z;
    if (z === 'rooms' && Math.hypot(x - h[0], y - h[1]) < 1.9) this.mark('hole'); if (z === 'flue' && y > P.Y0 + 2.6) this.mark('thumps'); if (z === 'giant' && y > P.G0 + 7) this.mark('band'); if (z === 'well' && y > P.WC - 2.6) this.mark('up');
    if (z === 'last') { this.mark('last'); if (y > P.WE + P.K) this.mark('r98'); if (y > P.WE + 2 * P.K) this.mark('r99'); }
    const back = fwd[1] < -.55; if (z === 'throne') { if (y > P.T0 + 3 && fwd[1] > -.1) this.line = true; } else if (z !== 'line') { this.line = false; this.dark = null; }
    if (this.line && this.dark === null && back && y > P.T0 + 1 && Math.abs(x + fwd[0] / -fwd[1] * (y - P.T0) - P.FX) < 3.4) this.dark = this.t;
    return z;
  }
  /** seconds since the last lamp went out, below 0 before that */
  black() { return this.dark === null ? -99 : this.t - this.dark - DARK; }
  scene(z, cam, fly) {
    const {E, P, pv, t} = this, J = E.J, sc = {sky: [.030, .050, .105], skyIn: 1, mirZ: P.FL, fog: 0, fogC: [0, 0, 0], kan: {}, dyn: {}, out: ['out', 'rooms', 'hall', 'gallery', 'well'].includes(z), steam: [], zones: new Set(PLACE[z])}, a = [0, 1, 2].map(i => this.lift(i)), shut = a.reduce((s, v) => s + 1 + v / 90, 0) / 3; a.forEach((v, i) => sc.dyn['lift' + i] = turn(pv['lift' + i], 'x', v));
    if (z === 'hall' && cam.p[1] > 23.4 || z === 'gallery') sc.skyIn = 1 - .93 * shut; if (z === 'gallery' && shut < .99) sc.zones.add('court');
    sc.dyn.spoon = turn(pv.spoon, 'z', 13); sc.dyn.tspoon = turn(pv.tspoon, 'z', 40);
    if (['out', 'hall', 'rooms'].includes(z)) { sc.fog = .0065; sc.fogC = [.013, .022, .048]; const f = {n: 11000, box: 16, size: .0042, fall: .85, lim: [-60, 60, -30, 9.4], z: [0, 30], col: [.055, .08, .15], k: .9}; sc.snow = z === 'hall' ? [{...f, lim: [-7, 20, 16.8, 21.8]}] : z === 'out' ? [f] : []; }
    if (['rooms', 'gallery', 'bowls', 'small'].includes(z)) { sc.fog = z === 'bowls' ? .004 : .003; sc.fogC = [.10, .075, .04]; }
    if (z === 'hall') sc.dust = [{n: 1400, box: 7, size: .0011, fall: .02, lim: [-1.3, 6.7, 23.5, 31.4], z: [0, 9], col: [.09, .09, .10], k: .8}];
    if (z === 'rooms') { const u = this.since('hole'), v = u - 8.8, wet = .034 * ss(.6, 3.6, u) + .004 * ss(4, 8, u), open = ss(3.9, 4.35, u) * .72 + ss(4.9, 5.2, u) * .28; let l = 2.6; if (v > 1) l = v < 2.7 ? .012 : v < 3.55 ? 2.6 : v < 3.72 ? .012 : 2.6; if (u > 0) sc.holes = [{p: J.hole, r: .0105, wet, open, light: l}]; }      // somebody wets the paper from the other side and looks in
    if (z === 'flue') { sc.mirZ = 0; sc.fog = .05; sc.fogC = [.006, .0045, .003]; const u = this.since('thumps'); for (let i = 0; i < 8; i++) { const d = u - .3 - i * 1.22; sc.kan[59 + i] = d > 0 ? 1 - .93 * ss(0, .07, d) * (1 - ss(.42, .75, d)) : 1; } sc.dust = [{n: 900, box: 3, size: .0008, fall: .05, lim: [26, 34, 60, 90], z: [-1, 2], col: [.10, .07, .04], k: .7}]; }
    if (z === 'giant') { sc.mirZ = 0; sc.fog = .0075; sc.fogC = [.085, .062, .034]; const u = this.since('band'); if (u > 0 && u < 24) { sc.bandA = [lerp(P.G0 - 7, P.G1 + 9, u / 8.2), 6.5, P.FX - P.GS * P.K / 2, .97]; sc.bandB = [lerp(P.FX - 28, P.FX + 28, (u - 7.6) / 8.6), 6.5, P.G1, .97]; const k = ss(1, 3, u) * (1 - ss(14, 16.5, u)); sc.warm = [1 - .18 * k, .99 - .18 * k, .95 - .17 * k]; } sc.dust = [{n: 2200, box: 12, size: .0016, fall: .015, lim: [0, 60, 60, 140], z: [0, 14], col: [.11, .08, .05], k: .8}]; }
    if (z === 'well') { sc.sky = [.0042, .0066, .0135]; sc.fog = .004; sc.fogC = [.03, .03, .035]; sc.snow = [{n: 13000, box: 16, size: .0042, fall: .8, lim: [P.FX - 3.0, P.FX + 3.0, P.WC - 3.0, P.WC + 3.0], z: [0, 26], col: [.13, .115, .10], k: .9}]; const u = this.since('up'); for (let s = 0; s < 7; s++) { const on = s === 0 ? 1 : ss(0, .25, u - 1 - s * 1.8); let l = lerp(.05, 1, on); if (on > 0 && on < 1) l *= .5 + .5 * Math.abs(Math.sin(u * 40)); sc.kan[200 + s] = l * fl(t, s); } }
    if (z === 'last') { sc.sky = [.012, .021, .046]; const off = (n, d) => 1 - .985 * ss(0, .15, this.since(n) - d); for (let s = 1; s < 7; s++) sc.kan[200 + s] = .03; sc.kan[200] = off('last', 2.4); sc.kan[97] = off('r98', 1.4); sc.kan[98] = off('r99', 1.6); sc.kan[99] = fl(t, 4); }      // every room goes dark behind you
    const open = this.royal(), w = 84 * open; sc.dyn['royal-1'] = turn(pv['royal-1'], 'z', w); sc.dyn['royal+1'] = turn(pv['royal+1'], 'z', -w * (1 - .06 * Math.sin(open * 3)));
    if (z === 'throne' || z === 'line' || z === 'last') { sc.points = J.lamps; sc.ptI = fl(t * 1.3, 2); if (z !== 'last') { sc.fog = .0045; sc.fogC = [.007, .009, .015]; sc.dust = [{n: 1500, box: 8, size: .0012, fall: .02, lim: [10, 50, 100, 170], z: [0, 14], col: [.07, .06, .05], k: .7}]; } if (z === 'throne') { sc.kan[97] = sc.kan[98] = .015; } }
    if (z === 'line') { const l = new Float32Array(99), d = this.dark === null ? -99 : t - this.dark - 2.2; for (let k = 0; k < 99; k++) l[k] = 1 - ss(0, .06, d - OUT[98 - k]); const here = Math.floor((P.T0 - cam.p[1]) / P.K); sc.line = {at: [P.FX, P.T0 - P.K / 2, P.FL], light: l, from: Math.max(0, here - 10), near: 20}; sc.fogC = [.004, .0035, .003]; sc.fog = .0022; const b = this.black(); if (b > 0) { const o = [1.5, 2.1, 2.6, 3.0]; sc.points = J.lamps.filter((p, i) => { const g = Math.floor(i % 12 / 3); return b < o[3 - g] + (i >= 12 ? .12 : 0); }); sc.kan[100] = Math.max(0, 1 - ss(1.4, 3.4, b)); } }
    if (fly) { sc.out = true; if (z !== 'line') sc.zones = new Set(ALL.filter(q => !q.startsWith('line'))); }
    for (const s of J.steam) { const d = V.len(V.sub(s.slice(0, 3), cam.p)); if (d < 4.2 * s[3] && s[3] < 3 || s[3] >= 3 && z === 'giant') sc.steam.push({at: [s[0], s[1], s[2] + .004 * s[3], s[3]], col: z === 'out' ? [.20, .17, .13] : [.36, .28, .17], k: .34 * ss(4.2 * s[3], 2.6 * s[3], d) + (s[3] >= 3 ? .3 : 0), slow: s[3] >= 3 ? .35 : 1}); }
    return sc;
  }
  look(z) { const L = {grain: z === 'out' ? .05 : z === 'flue' ? .055 : .04, wb: z === 'out' ? [1.04, 1, .98] : [1, 1, 1]}, b = this.black(); if (b > 0) L.fade = 1 - ss(3.2, 4.4, b); return L; }
  exposure(z, level) { const e = (-2.45 - level) * .8 + BIAS[z]; return this.dark !== null ? Math.min(e, 2.1) : Math.min(e, z === 'throne' ? 3.6 : 4.6); }
}
