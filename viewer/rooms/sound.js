// Steps, room tone and water from recordings in sounds/. A missing file is left out without a word. MIT
export class Sound {
  constructor(cfg = {}) { this.cfg = { tone: 'hum', step: 'tile', rate: 1, ...cfg }; this.on = true; this.ctx = null; this.b = {}; this.loops = {}; }
  async start() {
    if (this.ctx) return this.ctx.resume(); const c = this.ctx = new AudioContext(), at = f => new URL(`./sounds/${f}.mp3`, import.meta.url).href; this.out = c.createGain(); this.out.gain.value = .9; this.out.connect(c.destination);
    const get = async f => { if (!this.b[f]) try { const r = await fetch(at(f)); if (r.ok) this.b[f] = await c.decodeAudioData(await r.arrayBuffer()); } catch (e) { console.warn('sound', f, e.message); } return this.b[f]; }; this.get = get;
    await Promise.all([this.loop(this.cfg.tone, 0), this.loop('water', 0), get('step_' + this.cfg.step), get('step_water'), ...(this.cfg.shots || []).map(get)]);
  }
  async loop(f, gain) { if (!f || this.loops[f]) return this.loops[f]; const b = await this.get(f); if (!b) return; const o = this.ctx.createBufferSource(), g = this.ctx.createGain(); o.buffer = b; o.loop = true; g.gain.value = gain; o.connect(g).connect(this.out); o.start(); return this.loops[f] = g; }
  level(f, v) { this.loops[f]?.gain.setTargetAtTime(this.on ? v : 0, this.ctx.currentTime, .5); }
  /** one step out of a recording that holds several, a little different every time */
  step(wet = false, run = false, kind) { const b = this.b[wet ? 'step_water' : 'step_' + (kind || this.cfg.step)]; if (!this.ctx || !this.on || !b) return; const n = Math.max(1, Math.round(b.duration / .5)), o = this.ctx.createBufferSource(), g = this.ctx.createGain(); o.buffer = b; o.playbackRate.value = .94 + Math.random() * .12; g.gain.value = (run ? .8 : .5) * (.8 + Math.random() * .3); o.connect(g).connect(this.out); o.start(0, Math.floor(Math.random() * n) * .5, .5); }
  /** a short sound once. at, long: which part of the file (seconds) */
  play(f, gain = .8, rate = 1, at = 0, long) { const b = this.b[f]; if (!this.ctx || !this.on || !b) return; const o = this.ctx.createBufferSource(), g = this.ctx.createGain(); o.buffer = b; o.playbackRate.value = rate; g.gain.value = gain; o.connect(g).connect(this.out); o.start(0, at, long); }
  mute(v) { this.on = !v; this.out?.gain.setTargetAtTime(v ? 0 : .9, this.ctx.currentTime, .05); }
}
