// The sound of the place, made while you walk: the hum of the lamps, the air, your steps, water, a lamp that goes out.
const band = (c, f, q) => { const b = c.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; return b; };
export class Sound {
  constructor() {
    const c = this.c = new AudioContext(), out = this.out = c.createGain(), lim = c.createDynamicsCompressor(); out.gain.value = .9; lim.threshold.value = -10; lim.ratio.value = 10; out.connect(lim).connect(c.destination);
    const n = c.sampleRate * 3, b = this.noise = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    const loop = (f, q, g) => { const s = c.createBufferSource(), k = c.createGain(); s.buffer = b; s.loop = true; k.gain.value = 0; s.connect(band(c, f, q)).connect(k).connect(out); s.start(0, Math.random() * 2); k.full = g; return k; };
    this.hum = c.createGain(); this.hum.gain.value = 0; this.hum.connect(out); for (const [f, g] of [[60, .05], [120, .085], [120.13, .06], [180, .015], [240, .035], [360, .018], [480, .009], [840, .003]]) { const o = c.createOscillator(), k = c.createGain(); o.frequency.value = f; k.gain.value = g * .45; o.connect(k).connect(this.hum); o.start(); }
    this.air = loop(420, .35, .035); this.low = loop(58, .8, .14); this.pool = loop(700, .5, .02);
    const N = Math.floor(c.sampleRate * 3), r = c.createBuffer(2, N, c.sampleRate); for (const ch of [0, 1]) { const x = r.getChannelData(ch); let p = 0; for (let i = 0; i < N; i++) { p += (Math.random() * 2 - 1 - p) * .35; x[i] = p * Math.exp(-i / c.sampleRate * 2.8) * Math.min(1, i / 700); } } this.room = c.createConvolver(); this.room.buffer = r; this.wet = c.createGain(); this.wet.gain.value = .2; this.room.connect(this.wet).connect(out); this.drip = 4;
  }
  bit(f, q, g, dec, { at = 0, pan = 0, wet = .4 } = {}) { const c = this.c, t = c.currentTime + at, s = c.createBufferSource(), k = c.createGain(), p = c.createStereoPanner(); s.buffer = this.noise; p.pan.value = pan; k.gain.setValueAtTime(0, t); k.gain.linearRampToValueAtTime(g, t + .003); k.gain.exponentialRampToValueAtTime(1e-4, t + dec * 6); s.connect(band(c, f, q)).connect(k).connect(p).connect(this.out); const w = c.createGain(); w.gain.value = wet; p.connect(w).connect(this.room); s.start(t, Math.random() * 2, dec * 7 + .1); }
  tone(f, g, dec, { at = 0, pan = 0, wet = .4, to = f } = {}) { const c = this.c, t = c.currentTime + at, o = c.createOscillator(), k = c.createGain(), p = c.createStereoPanner(); o.frequency.setValueAtTime(f, t); if (to !== f) o.frequency.exponentialRampToValueAtTime(to, t + dec * 4); p.pan.value = pan; k.gain.setValueAtTime(0, t); k.gain.linearRampToValueAtTime(g, t + .003); k.gain.exponentialRampToValueAtTime(1e-4, t + dec * 6); o.connect(k).connect(p).connect(this.out); const w = c.createGain(); w.gain.value = wet; p.connect(w).connect(this.room); o.start(t); o.stop(t + dec * 6 + .05); }
  step(kind, side, run) {
    const g = (run ? 1.3 : 1) * (.85 + .3 * Math.random()), pan = side * .14;
    if (kind === 'water') { this.bit(620, .7, .30 * g, .07, { pan, wet: 1 }); this.bit(1700, .8, .13 * g, .10, { at: .05, pan, wet: 1 }); this.tone(330 + 120 * Math.random(), .05 * g, .03, { at: .09, to: 620, pan, wet: 1 }); }
    else if (kind === 'hard') { this.bit(950, .8, .16 * g, .012, { pan, wet: .8 }); this.tone(105, .22 * g, .03, { pan }); }
    else { this.bit(230, .8, .24 * g, .032, { pan, wet: .15 }); this.tone(66, .24 * g, .045, { pan, wet: .15 }); }
  }
  clunk(g = 1, pan = 0) { this.tone(74, .5 * g, .10, { pan }); this.bit(400, .6, .35 * g, .04, { pan, wet: 1 }); this.bit(4200, 1, .10 * g, .006, { pan }); }
  /** once a picture: how much lamp, how large, how wet */
  set({ lamps = 1, size = .3, water = false }, dt) {
    const c = this.c, q = (k, v, s = .4) => k.gain.setTargetAtTime(v, c.currentTime, s); q(this.hum, lamps, .15); q(this.air, this.air.full * (.5 + size)); q(this.low, this.low.full * size); q(this.pool, water ? this.pool.full : 0); q(this.wet, .12 + .5 * size, .5);
    if (water && (this.drip -= dt) < 0) { this.drip = 1.5 + Math.random() * 6; const f = 900 + 500 * Math.random(), pan = Math.random() * 1.6 - .8; this.tone(f, .05, .02, { to: f * 2.1, pan, wet: 3 }); }
  }
}
