// The fire, the hall, bells and the carol as files, steps and clicks computed. MIT, totokim222111
export class Sound {
  constructor(base) {
    const c = this.c = new AudioContext(), n = c.sampleRate * 3, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; this.noise = b; this.out = c.createGain(); this.out.gain.value = .7; this.out.connect(c.destination); this.on = true; this.files = {};
    const get = async f => c.decodeAudioData(await (await fetch(base + f + '.mp3')).arrayBuffer()), loop = f => { const g = c.createGain(); g.gain.value = 0; g.connect(this.out); get(f).then(b => { const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = .06; s.loopEnd = b.duration - .06; s.connect(g); s.start(0, .06); }); return g; };
    this.fire = loop('fire'); this.hall = loop('hall'); for (const f of ['bells', 'bells_far', 'carol', 'something_soft']) get(f).then(b => { this.files[f] = b; });
  }
  play(f, v = 1) { const b = this.files[f]; if (!b) return; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; g.gain.value = v; s.connect(g).connect(this.out); s.start(); return { s, g }; }
  set(fire, hall, asleep) { const t = this.c.currentTime, k = 1 - .7 * asleep, s = (g, v) => g.gain.setTargetAtTime(v, t, .3); s(this.fire, fire * .9 * k); s(this.hall, hall * .5 * k); }
  hit(f, d, v) { const c = this.c, t = c.currentTime, g = c.createGain(), s = c.createBufferSource(), l = c.createBiquadFilter(); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(1e-4, t + d); s.buffer = this.noise; l.type = 'bandpass'; l.frequency.value = f; l.Q.value = .9; s.connect(l).connect(g).connect(this.out); s.start(t, Math.random() * 2, d + .02); }
  step() { this.hit(210, .10, .5); setTimeout(() => this.hit(900, .05, .10), 70); }
  click() { this.hit(2600, .03, .22); setTimeout(() => this.hit(2100, .03, .16), 90); }
  clack() { this.hit(700, .09, .7); setTimeout(() => this.hit(1300, .05, .4), 160); }
  paper() { this.hit(3200, .28, .16); }
  cloth() { this.hit(700, .5, .35); this.hit(110, .3, .5); }
  bells() { this.play('bells', .7); setTimeout(() => this.play('something_soft', .6), 3200); }
  carol(on) { if (on) this.song ||= this.play('carol', .5); else { this.song?.s.stop(); this.song = null; } }
  toggle() { this.on = !this.on; this.out.gain.setTargetAtTime(this.on ? .7 : 0, this.c.currentTime, .1); return this.on; }
}
