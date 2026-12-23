// Everything one hears is computed: the air of a big building, falling water, steps, the lift bell. No recordings. MIT, totokim222111
export class Sound {
  constructor() {
    const c = this.c = new AudioContext(), n = c.sampleRate * 5, b = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let q = 0; for (let i = 0; i < n; i++) { q = q * .985 + (Math.random() * 2 - 1) * .12; d[i] = q; } for (let i = 0; i < 4000; i++) { const w = i / 4000; d[i] = d[i] * w + d[n - 4000 + i] * (1 - w); } }
    this.out = c.createGain(); this.out.gain.value = .6; this.out.connect(c.destination); this.on = true; this.noise = b;
    const layer = (type, f, q) => { const s = c.createBufferSource(), l = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; l.type = type; l.frequency.value = f; l.Q.value = q; g.gain.value = 0; s.connect(l).connect(g).connect(this.out); s.start(0, Math.random() * 4); return g; };
    this.air = layer('lowpass', 420, .3); this.water = layer('bandpass', 900, .5); this.belt = layer('bandpass', 190, 2.5); this.under = layer('lowpass', 160, .8);
  }
  set(open, water, belt, under) { const t = this.c.currentTime, s = (g, v) => g.gain.setTargetAtTime(v, t, .35); s(this.air, .05 + .16 * open); s(this.water, water * .5); s(this.belt, belt * .5); s(this.under, under * .9); }
  hit(f, d, v, noise = 0) { const c = this.c, t = c.currentTime, g = c.createGain(); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(1e-4, t + d); g.connect(this.out); if (noise) { const s = c.createBufferSource(), l = c.createBiquadFilter(); s.buffer = this.noise; l.type = 'bandpass'; l.frequency.value = f; l.Q.value = 1; s.connect(l).connect(g); s.start(t, Math.random() * 4, d + .02); } else { const o = c.createOscillator(); o.frequency.value = f; o.connect(g); o.start(t); o.stop(t + d + .02); } }
  step(wet) { wet ? this.hit(900, .25, .9, 1) : (this.hit(420, .06, .8, 1), setTimeout(() => this.hit(1500, .035, .3, 1), 85)); }
  bell() { this.hit(1318, 1.4, .10); this.hit(1976, .9, .05); }
  clunk() { this.hit(120, .4, .35); this.hit(700, .15, .8, 1); }
  toggle() { this.on = !this.on; this.out.gain.setTargetAtTime(this.on ? .6 : 0, this.c.currentTime, .1); return this.on; }
}
