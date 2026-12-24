// Wind, tubes and the groan of a folding street as files, steps computed. MIT, totokim222111
export class Sound {
  constructor(base) {
    const c = this.c = new AudioContext(), n = c.sampleRate * 3, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; this.noise = b; this.out = c.createGain(); this.out.gain.value = .8; this.out.connect(c.destination); this.on = true; this.files = {};
    const get = async f => c.decodeAudioData(await (await fetch(base + f + '.mp3')).arrayBuffer()), loop = f => { const g = c.createGain(); g.gain.value = 0; g.connect(this.out); get(f).then(b => { const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = .06; s.loopEnd = b.duration - .06; s.connect(g); s.start(0, .06); }); return g; };
    this.wind = loop('wind'); this.weight = loop('weight'); this.hum = loop('hum'); for (const f of ['fold', 'open']) get(f).then(b => { this.files[f] = b; });
  }
  play(f, v = 1, rate = 1) { const b = this.files[f]; if (!b) return; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = v; s.connect(g).connect(this.out); s.start(); }
  set(wind, hum, lamps) { const t = this.c.currentTime, s = (g, v) => g.gain.setTargetAtTime(Math.max(0, v), t, .5); s(this.wind, wind * .7); s(this.weight, (1 - wind) * .6); s(this.hum, hum * .5 * lamps); }
  hit(f, d, v) { const c = this.c, t = c.currentTime, g = c.createGain(), s = c.createBufferSource(), l = c.createBiquadFilter(); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(1e-4, t + d); s.buffer = this.noise; l.type = 'bandpass'; l.frequency.value = f; l.Q.value = .9; s.connect(l).connect(g).connect(this.out); s.start(t, Math.random() * 2, d + .02); }
  step(soft) { this.hit(soft ? 180 : 320, .09, soft ? .3 : .45); if (!soft) setTimeout(() => this.hit(1900, .06, .10), 60); }
  click() { this.hit(2600, .03, .22); setTimeout(() => this.hit(2100, .03, .16), 90); }
  fold(d) { this.play('fold', .9, d > 0 ? 1 : 1.12); }
  open() { this.play('open', 1); }
  toggle() { this.on = !this.on; this.out.gain.setTargetAtTime(this.on ? .8 : 0, this.c.currentTime, .1); return this.on; }
}
