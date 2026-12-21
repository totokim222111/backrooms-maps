// the hours of the valley. az: compass bearing of the sun, el: height above the horizon
const D = (az, el) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return [Math.sin(a) * Math.cos(e), Math.cos(a) * Math.cos(e), Math.sin(e)]; };
export const HOURS = {
  gold: {sun: D(236, 17), sunC: [9.5, 6.3, 3.3], top: [.40, .52, .74], hor: [1.05, .99, .88], glow: [1.6, 1.05, .55], bounce: [.52, .38, .22], haze: [.62, .58, .52, .0032], cloud: .55, doors: .15, fire: 1.4, lit: 0, towerK: .5, stars: 0},
  low: {sun: D(243, 9), sunC: [8.2, 4.4, 1.75], top: [.31, .39, .56], hor: [1.0, .80, .60], glow: [2.2, 1.15, .42], bounce: [.42, .27, .14], haze: [.60, .47, .35, .0034], cloud: .6, doors: .35, fire: 1.5, lit: 0, towerK: .5, stars: 0},
  dusk: {sun: D(246, 1.5), sunC: [.55, .22, .07], top: [.085, .125, .235], hor: [.44, .31, .25], glow: [.60, .27, .10], bounce: [.05, .042, .04], haze: [.17, .15, .155, .0034], cloud: .7, doors: .9, fire: 1.2, lit: .02, towerK: .35, stars: .05},
  blue: {sun: D(246, 6), sunC: [0, 0, 0], top: [.030, .050, .110], hor: [.085, .105, .165], glow: [.05, .035, .03], bounce: [.010, .012, .018], haze: [.050, .062, .095, .0042], cloud: .6, doors: .6, fire: .9, lit: .0, towerK: .2, stars: 0},
  night: {sun: D(150, 38), sunC: [.0085, .0105, .0155], top: [.0016, .0024, .0050], hor: [.0060, .0068, .0095], glow: [0, 0, 0], bounce: [.0004, .0005, .0007], haze: [.0036, .0044, .0064, .0065], cloud: .8, doors: .35, fire: .6, lit: 0, towerK: .10, stars: 0, lamp: [1., .93, .80, 15]},
};
export const mixL = (a, b, k) => { const o = {}; for (const n of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[n] ?? (Array.isArray(b[n]) ? b[n].map(() => 0) : 0), y = b[n] ?? (Array.isArray(a[n]) ? a[n].map(() => 0) : 0); o[n] = Array.isArray(x) ? x.map((v, i) => v + (y[i] - v) * k) : x + (y - x) * k; } const l = Math.hypot(...o.sun); o.sun = o.sun.map(v => v / l); return o; };
