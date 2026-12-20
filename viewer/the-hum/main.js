// Walk through The Hum. What can be heard is real, what is silent is only drawn: every step, every clap and every ball that hits the floor brings a piece of the place back.
// The renderer is the film's own (engine.js, shaders.js, people.js). place.js knows the place, sound.js makes the sound, maps/the-hum/waves/ holds the rule for use in other games.
import {Engine, mul, move, turn, basis, norm, cross, add} from './engine.js';
import {load as people} from './people.js';
import {Sound} from './sound.js';
import {clamp, lerp, sst, quint, EYE, AX, AY, WY, LOOP, yB, LH, LC, LR, gap, hollow, leaves, DOOR, WINDOW, solids, enter, ray, push} from './place.js';

const $ = id => document.getElementById(id), query = new URLSearchParams(location.search), base = new URL('../../maps/the-hum/', import.meta.url).href, cfg = await (await fetch(base + 'scene.json')).json(), {Waves} = await import(base + cfg.sound.module);
document.title = cfg.title; $('name').textContent = cfg.title; document.body.classList.add('hum');
const canvas = document.createElement('canvas'); canvas.id = 'c'; canvas.style.cssText = 'width:100vw;height:100vh;object-fit:cover'; document.body.prepend(canvas);
const say = (t => s => { $('place').textContent = s; $('place').classList.add('on'); clearTimeout(t); t = setTimeout(() => $('place').classList.remove('on'), 6000); })(0);

// ------------------------------------------------------------------ files
let scale = query.get('q') === 'low' ? .5 : query.get('q') === 'high' ? 1 : .75, fixed = query.has('q');
const size = () => { const r = Math.min(devicePixelRatio || 1, 1.5), w = innerWidth * r, h = innerHeight * r, k = Math.min(1, 1920 / w) * scale; return [Math.max(320, Math.round(w * k / 2) * 2), Math.max(180, Math.round(h * k / 2) * 2)]; };
const E = new Engine(canvas, {base, tex: 'textures/', pack: 'light/', ext: 'webp'}); [canvas.width, canvas.height] = [E.W, E.H] = size(); let got = 0, part = 0; const bar = () => $('bar').style.transform = `scaleX(${Math.min(1, got / 8 * .4 + part * .6)})`, tick = () => { got++; bar(); };
/** light/<name>.gz: five planes of bytes (red, green, blue, exponent, contact), every byte the difference to the one before it in its row */
async function sheet(name) {
  const r = await E.get(`light/${name}.gz`), a = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), n = Math.round(Math.sqrt(a.length / 5)), N = n * n, o = new Uint16Array(N * 4), f32 = new Float32Array(1), u32 = new Uint32Array(f32.buffer), half = v => { f32[0] = v; const x = u32[0], e = (x >> 23) - 112; return e <= 0 ? 0 : e > 30 ? 0x7bff : e << 10 | (x >> 13 & 1023); };
  for (let p = 0; p < 5; p++) for (let y = 0, i = p * N; y < n; y++) { let v = 0; for (let x = 0; x < n; x++, i++) a[i] = v = v + a[i] & 255; }
  const one = new Uint16Array(256); for (let i = 0; i < 256; i++) one[i] = half(i / 255); const tab = new Uint16Array(65536), seen = new Uint8Array(256); for (let i = 0; i < N; i++) { const e = a[3 * N + i]; if (!seen[e]) { seen[e] = 1; const k = 2 ** (e - 136); for (let m = 0; m < 256; m++) tab[e << 8 | m] = half(m * k); } const j = i * 4; o[j] = tab[e << 8 | a[i]]; o[j + 1] = tab[e << 8 | a[N + i]]; o[j + 2] = tab[e << 8 | a[2 * N + i]]; o[j + 3] = one[a[4 * N + i]]; }
  const g = E.g, t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA16F, n, n, 0, g.RGBA, g.HALF_FLOAT, o); E.filter(false, true); E.tex['light_' + name] = t; tick();
}
E.man = await (await E.get('light/map.json')).json(); const warm = E.warm(k => { part = k; bar(); }); await E.load(['hall', 'corr', 'room', 'slab', 'door'], {light: sheet}); tick(); await people(E); tick();
{ const n = 18, p = [], nn = [], c = [], f = []; for (let j = 0; j <= n; j++) for (let i = 0; i <= n * 2; i++) { const a = i / n * Math.PI, b = j / n * Math.PI, v = [Math.sin(b) * Math.cos(a), Math.sin(b) * Math.sin(a), Math.cos(b)]; p.push(...v.map(x => x * .045)); nn.push(...v.map(x => Math.round(x * 127)), 0); c.push(214, 66, 40, 255); } for (let j = 0; j < n; j++) for (let i = 0; i < n * 2; i++) { const a = j * (n * 2 + 1) + i, b = a + n * 2 + 1; f.push(a, b, a + 1, a + 1, b, b + 1); } E.figure('ball', {p: new Float32Array(p), n: new Int8Array(nn), c: new Uint8Array(c), f: new Uint32Array(f)}); }
tick(); await warm;

// ------------------------------------------------------------------ the state of everything
const AMBER = [1, .70, .34], ROSE = [1, .40, .30], TEAL = [.15, .85, .78], LAMPS = [1, .62, .2], HUES = [[.30, .75, 1], [1, .34, .55], [.55, 1, .55], [1, .72, .25], [.62, .42, 1]], NOTE = [0, 3, 7, 10, 14], PAT = [1, 0, 2, 0, 3, 1, 0, 2, 0, 1, 3, 0, 2, 1, 0, 3, 2, 0], STRIDE = .76, C = 3.2, rnd = (a, b) => a + (b - a) * Math.random();
const W = new Waves({speed: C}); let snd = null, t = 0, film = null, ride = null;
const me = {p: [...cfg.spawn.position], v: [0, 0], yaw: 0, pit: 0, s: 0, n: 0, real: 1, feet: {}, z: EYE, hand: null, in: 'hall'}, o = {door: 0, doorTo: 0, fold: 0, foldTo: 0, close: 0, past: 0, inB: false, rooms: 0}, keys = new Set(), balls = [], lamps = {front: 400, to: 400, row: 99, on: true, left: 11}, bend = {k: 0, to: 0}, ink = {p: [9, 30], seen: 0, on: false}, paper = {r: -3, keep: 1, on: false, t: 0}, FR = {list: [], base: 0, next: 0};
const DRIP = [[-2.0, 5.6], [-4.9, 5.2]]; let wet = 0; const head = () => [me.p[0], me.p[1], me.z], panOf = p => clamp(Math.sin(Math.atan2(p[0] - me.p[0], p[1] - me.p[1]) - me.yaw), -.9, .9), heard = p => Math.max(p[1] < lamps.front ? 1 : 0, W.at(p));
const sound = (p, q, a) => { const e = W.add(p, q); if (a) a(); return e; };
function reset(tickToo) { Object.assign(me, {p: [...cfg.spawn.position], v: [0, 0], yaw: 0, pit: 0, in: 'hall'}); Object.assign(o, {door: 0, doorTo: 0, fold: 0, foldTo: 0, close: 0, past: 0, inB: false}); balls.length = 0; W.list.length = 0; FR.list.length = 0; Object.assign(paper, {r: -3, keep: 1, on: false, t: 0}); bend.k = bend.to = 0; ink.on = false; me.hand = null; if (tickToo) { lamps.front = -400; hum(true); } else Object.assign(lamps, {front: 400, to: 400, on: true, left: 11, row: 99}); }

/** the lamps hum, or stop: row after row, towards me */
function hum(on) { lamps.on = on; if (on) { lamps.row = 99; lamps.left = 16; W.add([me.p[0], me.p[1] + 4, 2.7], {reach: 900, hold: 9e3, glow: 1.1, color: LAMPS, speed: 15}); lamps.turn = t + 4.6; snd?.tick(); } else { W.list = W.list.filter(e => e.R < 800); lamps.row = 0; lamps.t = t; } }
function lights(dt) {
  if (lamps.turn && t > lamps.turn) { lamps.turn = 0; lamps.front = 400; W.list = W.list.filter(e => e.R < 800); } if (lamps.on && !lamps.turn && !ride) { lamps.left -= dt; if (lamps.left < 0) hum(false); } if (lamps.on) return;
  if (lamps.row < 15) { const y = 56.4 - 4.8 * lamps.row; if (t - lamps.t > 5 * (lamps.row / 14) ** .82) { snd?.lamp(clamp(7 / Math.max(2, Math.abs(y - me.p[1])), .1, 1), .25 * (-1) ** lamps.row); lamps.to = y - 2.4; lamps.row++; if (lamps.row === 15) { lamps.to = -400; say('The hum has stopped. What makes no sound is only drawn. Walk, clap, throw something'); ink.on = true; far(); } } if (lamps.front > 60) lamps.front = 60; }
  lamps.front = lamps.to < -100 && lamps.front < -16 ? -400 : lamps.front + (Math.max(lamps.to, -20) - lamps.front) * (1 - Math.exp(-dt * 16));
}
/** the one without a sound stands somewhere else */
function far() { for (let i = 0; i < 40; i++) { const a = rnd(0, 6.283), r = rnd(17, 25), p = [me.p[0] + Math.sin(a) * r, me.p[1] + Math.cos(a) * r]; if (Math.abs(p[0]) < 30 && p[1] > -12 && p[1] < 58) { ink.p = p; return; } } ink.p = [me.p[0] > 0 ? -20 : 20, 30]; }

// ------------------------------------------------------------------ what I do
const look = () => { const c = Math.cos(me.pit); return [Math.sin(me.yaw) * c, Math.cos(me.yaw) * c, Math.sin(me.pit)]; };
function clap() { const f = look(), p = add(head(), f, .6); sound(p, {reach: 15, hold: 5, fade: 2.2, glow: 1.15, color: bend.to ? HUES[Math.floor(rnd(0, 5))] : AMBER}, () => snd?.clap()); FRpush([me.p[0], me.p[1], .05]); }
function toss() { const f = look(), r = norm([f[1], -f[0], 0]); balls.push({p: add(add(head(), f, .35), r, .12), v: add([me.v[0] * .6, me.v[1] * .6, 1.4], f, 8.5), hue: balls.length % 5, n: 0, age: 0, in: me.in}); if (balls.length > 8) balls.shift(); }
function use() {
  const f = look(), d = norm([f[0], f[1], 0]), z = me.in, B = walls(), h = ray(B, me.p, d, 2.4), dx = me.p[0] - AX;
  if (z === 'room' && o.rooms && !o.foldTo && Math.abs(WINDOW - me.p[1]) < 3.2) return unfold();
  if (Math.abs(dx) < 1 && me.p[1] < 15.6 && me.p[1] > 12.8 && f[1] > .4 && o.doorTo < .5) { o.doorTo = 1; me.hand = {p: [AX - .12, 15.585, 1.42], n: [0, -1, 0], a: 0, push: 1}; sound([AX - .12, 15.585, 1.42], {reach: 6.5, hold: 14, fade: 2, glow: 1.05, color: ROSE, speed: 1.5}, () => { snd?.touch(); setTimeout(() => snd?.creak(), 900); }); return say('The corridor changes with every sound in it'); }
  if (h && h.t < 1.7) { const p = add([me.p[0], me.p[1], 1.42], d, h.t); p[2] = clamp(1.6 + f[2] / Math.max(.2, Math.hypot(f[0], f[1])) * h.t, .9, 1.9); me.hand = {p, n: h.n, a: 0, push: 0}; sound(p, {reach: 7, hold: 4, fade: 2, glow: 1, color: ROSE, speed: 1.6}, () => snd?.touch()); }
}
function unfold() { o.foldTo = 1; o.foldT = t; say('It is the same room. Wait for it'); [.6, 1.5, 2.3, 3.4].forEach((a, i) => setTimeout(() => { if (o.foldTo) { snd?.thud(1, [0, .5, -.5, 0][i]); W.add([AX + [0, 3, -3, 0][i], AY + [6, 3, 3, 0][i], [0, 0, 0, 3][i]], {reach: 9, hold: i === 3 ? 60 : 2.2, fade: 1.5, glow: .9, speed: 4}); } }, a * 1000)); }
function FRpush(p, away) { if (me.in !== 'corridor') return; FR.list.push({t, p, away}); if (FR.list.length > 12) { FR.list.shift(); FR.base++; } }
function act(code) {
  if (code === 'KeyP') { if (ride) { stopFilm(); return; } return startFilm(); } if (code === 'KeyM' && snd) return snd.c.state === 'running' ? snd.c.suspend() : snd.c.resume(); if (ride) return; if (code === 'KeyR') return reset(false); if (paper.on) return;
  if (code === 'Space') clap(); if (code === 'KeyE') use(); if (code === 'KeyH') hum(!lamps.on); if (code === 'KeyB') { bend.to = bend.to ? 0 : 1; say(bend.to ? 'Every sound has a colour now. B lets go again' : 'Quiet'); if (!bend.to) snd?.suck(); } if (code === 'KeyQ') toss();
}
addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey) return; keys.add(e.code); if (e.code === 'Space') e.preventDefault(); if (document.body.classList.contains('walking') || hand) act(e.code); if (e.code === 'Escape' && drag) walking(false); }); addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
const locked = () => document.pointerLockElement === canvas, walking = on => { document.body.classList.toggle('walking', on); if (!on && ride) ride.a?.pause(); else if (ride) ride.a?.play().catch(() => {}); }; let drag = false, hand = false;
async function lock() { try { await canvas.requestPointerLock(); drag = false; } catch (e) { if (window.top !== window || /WrongDocument|NotSupported/.test(e.name)) { drag = true; walking(true); } } }
$('enter').addEventListener('click', () => { snd ??= new Sound(); snd.c.resume(); lock(); $('enter').blur(); }); canvas.addEventListener('mousedown', e => { if (locked()) { if (!ride && !paper.on && e.button === 0) toss(); } else if (!drag) lock(); }); document.addEventListener('pointerlockchange', () => walking(locked()));
addEventListener('mousemove', e => { if ((locked() || drag && e.buttons & 1) && !ride) { const c = v => clamp(v, -200, 200) * (drag ? -.003 : .0017); me.yaw += c(e.movementX); me.pit = clamp(me.pit - c(e.movementY), -1.45, 1.45); } });
async function startFilm() { film ??= await import(base + cfg.film.module); const a = new Audio(base + cfg.film.sound); ride = {t: 0, a}; if (snd) snd.out.gain.value = 0; a.play().catch(() => {}); say('The film. P goes back to your own steps'); }
function stopFilm() { ride.a.pause(); ride = null; E.was = null; if (snd) snd.out.gain.value = .9; }

// ------------------------------------------------------------------ one step of the clock
const walls = (z = me.in) => solids(cfg.solids, o, z);
function step(dt) {
  t += dt; lights(dt); W.step(dt); const held = (...k) => k.some(x => keys.has(x)) ? 1 : 0, run = held('ShiftLeft', 'ShiftRight'), x = held('KeyD', 'ArrowRight') - held('KeyA', 'ArrowLeft'), y = held('KeyW', 'ArrowUp') - held('KeyS', 'ArrowDown'), l = Math.hypot(x, y) || 1, v = paper.on ? 0 : run ? 2.9 : 1.45, c = Math.cos(me.yaw), s = Math.sin(me.yaw), want = [(x * c + y * s) / l * v, (y * c - x * s) / l * v], B = walls(), old = [...me.p];
  for (let i = 0; i < 2; i++) me.v[i] += (want[i] - me.v[i]) * (1 - Math.exp(-dt * 9)); for (let n = Math.ceil(Math.hypot(...me.v) * dt / .1) || 1, i = 0; i < n; i++) { const y0 = me.p[1]; me.p[0] += me.v[0] * dt / n; me.p[1] += me.v[1] * dt / n; push(B, me.p, .30); me.in = enter(me.in, y0, me.p); } if (o.foldTo && !o.past) me.p[1] = Math.min(me.p[1], o.close > .995 ? 1e9 : WY - .45);
  const go = Math.hypot(me.p[0] - old[0], me.p[1] - old[1]); me.speed = go / dt; me.s += go; me.real = heard(head()); const k = Math.floor(me.s / STRIDE + .5);
  if (k !== me.n) { me.n = k; const side = k % 2 ? 1 : -1, d = norm([me.v[0], me.v[1], 0]), p = [me.p[0] + d[0] * .30 + d[1] * side * .09, me.p[1] + d[1] * .30 - d[0] * side * .09, .012]; me.feet[side] = {p, t}; const hue = HUES[k % 5]; W.add(p, {reach: run ? 13 : 9.5, hold: run ? 2.2 : 1.1, fade: 1.3, glow: lamps.front > 100 ? .10 : bend.to ? .8 : run ? 1 : .75, color: bend.to ? hue : AMBER}); snd?.step(side, lamps.front > 100 || me.in !== 'hall' ? 1 : 0, run); if (k % 2) FRpush([...p.slice(0, 2), .05]); }
  // door, fold, gap
  o.door += clamp(o.doorTo - o.door, -dt * .33, dt * .33); o.fold += clamp(o.foldTo - o.fold, -dt / 4, dt / 7); if (o.fold > .97 && o.foldTo) o.close = Math.min(1, o.close + dt / 12); o.rooms = me.in !== 'hall' || o.door > .02 && me.p[1] > 4;
  if (o.close > .995 && me.p[1] > yB(gap(1)) - 5.2 && !o.inB) { o.inB = true; say('You are on the other side of the window now'); } if (o.inB) o.past = clamp(Math.max(o.past + dt / 4, (me.p[1] - yB(gap(1)) + 5.2) / 5.5));
  if (me.p[1] > yB(gap(1)) + .6) { const d = [-LOOP[0], -LOOP[1], 0]; me.p[0] += d[0]; me.p[1] += d[1]; me.in = 'hall'; W.shift(d); for (const b of balls) { b.p = add(b.p, d); b.in = 'hall'; } for (const f of Object.values(me.feet)) f.p = add(f.p, d); Object.assign(o, {door: 0, doorTo: 0, fold: 0, foldTo: 0, close: 0, past: 0, inB: false}); FR.list.length = 0; E.was = null; shifted = true; if (!lamps.on) far(); say('You have been here before'); }
  if (me.in === 'corridor' && t > FR.next) { FR.next = t + 2.6; FRpush([AX, 57.5 - rnd(0, 6), .05], true); } else if (me.in === 'hall' && me.p[1] < 15) FR.list.length = 0;
  // water
  wet += dt; if (wet > 1.75) { wet -= 1.75; const q = bend.k > .3 ? DRIP[1] : DRIP[0], d = Math.hypot(q[0] - me.p[0], q[1] - me.p[1]); if (me.p[1] < 40) W.add([...q, .012], {reach: 4.2, hold: .75, fade: .7, glow: lamps.front > 100 ? .05 : .62, color: TEAL}); snd?.drop(1 / (1 + d / 4), panOf(q), bend.to ? 960 * 2 ** (NOTE[Math.floor(rnd(0, 5))] / 12) : 1000); }
  // balls
  for (const b of balls) { b.age += dt; if (b.rest) continue; const thru = b.in === 'room' && o.close > .995 && b.p[1] > yB(gap(1)) + .6, L = thru ? LOOP : [0, 0], B = walls(thru ? 'hall' : b.in); for (let i = 0; i < 4; i++) { const h = dt / 4, y0 = b.p[1]; b.v[2] -= 9.8 * h; b.p = add(b.p, b.v, h); b.in = enter(b.in, y0, b.p); let hit = 0, n = null; if (b.p[2] < .045 && b.v[2] < 0) { b.p[2] = .045; n = [0, 0, 1]; } else if (b.p[2] > 2.655 && b.v[2] > 0 && b.in !== 'room') { b.p[2] = 2.655; n = [0, 0, -1]; } else { const q = [b.p[0] - L[0], b.p[1] - L[1]]; n = push(B, q, .045); if (n) { b.p[0] = q[0] + L[0]; b.p[1] = q[1] + L[1]; } } if (n) { const d = b.v[0] * n[0] + b.v[1] * n[1] + b.v[2] * n[2]; hit = -d; if (d < 0) b.v = add(b.v, n, -1.62 * d).map((q, j) => n[j] ? q : q * .86); } if (hit > .7) { b.n++; const g = clamp(hit / 6); W.add(b.p, {reach: 4 + 8 * g, hold: 1 + 2 * g, fade: 1.4, glow: .4 + .7 * g, color: bend.to ? HUES[b.hue] : AMBER}); snd?.ball(hit, panOf(b.p), bend.to ? NOTE[b.hue] : 0); FRpush([b.p[0], b.p[1], .05]); } else if (n && n[2] > 0 && Math.abs(b.v[2]) < .5 && Math.hypot(b.v[0], b.v[1]) < .25) b.rest = 1; } }
  // the one that has no sound: it comes when nothing sounds, and any sound that reaches it wipes it out
  if (ink.on && me.in === 'hall' && !paper.on) { const d = [me.p[0] - ink.p[0], me.p[1] - ink.p[1]], r = Math.hypot(...d), m = heard([ink.p[0], ink.p[1], 1]); if (m > .5) { if (r < 16) ink.gone = t; far(); } else if (r > 1.15) { const q = .62 * dt / r; ink.p[0] += d[0] * q; ink.p[1] += d[1] * q; } else if (me.real < .5) { paper.on = true; paper.t = 0; paper.c = [...ink.p, 1.6]; say('Nothing here makes a sound any more'); snd?.suck(); } ink.r = r; } else ink.r = 99;
  if (paper.on) { paper.t += dt; paper.r = lerp(-3, 95, quint(0, 7, paper.t)); paper.keep = 1 - sst(5, 8.5, paper.t); if (paper.t > 10.5) reset(true); }
  bend.k += clamp(bend.to - bend.k, -dt / 3, dt / 9); if (me.hand) { me.hand.a += dt; if (me.hand.a > 2.4) me.hand = null; }
  snd?.set({real: me.in === 'corridor' ? [0, 1, .6, .12][stateAt(me.p[1])] : me.in === 'room' ? (o.foldTo && !o.inB ? .6 : .25) : Math.max(lamps.front > 100 ? 1 : 0, me.real * .9), ink: paper.on ? .5 : clamp(1.3 / (1 + (ink.r ?? 99) / 5) - .2) * (me.real < .5 ? 1 : .3), hollow: o.rooms ? o.fold * (1 - o.past) * (.5 + .5 * o.close) : 0, bend: bend.k, blank: paper.on ? sst(0, 4, paper.t) : 0}, dt, t);
}
let shifted = false;
const bands = () => { const L = FR.list.map(f => [...f.p, (t - f.t) * C]); return {fr: L, st: Array.from({length: 13}, (_, i) => PAT[(FR.base + i) % PAT.length])}; }, stateAt = y => { const b = bands(); let n = 0; for (const f of b.fr) if (f[3] > Math.abs(y - f[1])) n++; return b.st[n]; };

// ------------------------------------------------------------------ the scene of one instant
const yawM = (x, y, a) => mul(move(x, y, 0), turn('z', a)), scaleM = (x, y, z) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1], row = (v = 1.2, p = 0) => Math.floor(((t * v / 1.46 + p) % 1 + 1) % 1 * 64);
/** can the ball of radius r around c be in the picture? tall: no matter how high it is, because of mirrors */
function seen(cam, c, r, tall) { const d = [0, 1, 2].map(i => c[i] - cam.p[i]), z = d[0] * cam.f[0] + d[1] * cam.f[1] + d[2] * cam.f[2], x = cross(cam.f, cam.u), a = Math.abs(d[0] * x[0] + d[1] * x[1] + d[2] * x[2]), b = Math.abs(d[0] * cam.u[0] + d[1] * cam.u[1] + d[2] * cam.u[2]), tx = cam.ty * E.W / E.H; return z > -r && a < Math.max(z, 0) * tx + r * Math.hypot(1, tx) && (tall || b < Math.max(z, 0) * cam.ty + r * Math.hypot(1, cam.ty)); }
/** the leaves of the hollow that can be seen: in the picture, and through the doorway if I am not in the room yet */
function leavesSeen(cam, H) {
  const k = AY - cam.p[1], w = (Math.abs(cam.p[0] - AX) + .75) / k, r = 16.4; let n = 0; const out = new Float32Array(H.length);
  for (let i = 0; i < H.length; i += 12) { const c = [0, 4, 8].map(j => H[i + j + 3] + H[i + j + 1] * 7.2 + H[i + j + 2] * 2.4); if (!seen(cam, c, r)) continue; if (k > .6) { const d = c[1] - cam.p[1], m = r * Math.hypot(1, w); if (Math.abs(c[0] - cam.p[0]) > d * w + m || Math.abs(c[2] - cam.p[2]) > d * 1.7 / k + r * Math.hypot(1, 1.7 / k)) continue; } out.set(H.subarray(i, i + 12), n); n += 12; } return out.subarray(0, n);
}
function scene() {
  const w = clamp((me.speed || 0) / 1.1), ph = me.s / STRIDE * Math.PI; me.z = EYE + (Math.abs(Math.cos(ph)) - .6) * .03 * w; const roll = (bend.k * 6 * Math.sin(t * .55) + Math.sin(ph) * .22 * w) * Math.PI / 180, f = look(), x = norm([Math.cos(me.yaw), -Math.sin(me.yaw), 0]), u0 = cross(x, f), u = u0.map((a, i) => a * Math.cos(roll) + x[i] * Math.sin(roll)), zn = me.in, portrait = innerWidth / innerHeight, fv = 76 + bend.k * 8 * Math.sin(t * .4);
  const cam = {p: head(), f, u, yaw: me.yaw, ty: Math.tan(fv * Math.PI / 360) * 9 / 16 * (portrait < 1.2 ? 1.35 : 1)}, inC = zn === 'corridor', dark = zn === 'room' ? 1 : inC ? .9 : 0, q = {t, cam, groups: [], figs: [], ev: [], hum: [lamps.front, 0, 0, lamps.front > 100 ? .34 * (.72 + .28 * Math.sin(t * 1.9) * Math.sin(t * .63 + 1)) : 0], amb: [.30, .24, .13], fog: [.36, .27, .13].map((a, i) => lerp(a, [.085, .055, .024][i], dark)), fogK: lerp(.005, .011, dark), ev_: .88, need: 3, bg: {r: [.055, .036, .016], p: zn === 'hall' ? [.957, .922, .862] : [.86, .60, .22], m: zn === 'hall' ? 0 : 1}, occ: [], drips: []};
  q.ev = W.list.filter(e => e.a >= 0).slice(-24).map(e => ({p: e.p, r: e.r, R: e.R, hold: e.hold, fade: e.fade, e: e.e, c: e.c, m: e.m})); if (zn === 'hall' && lamps.front > 100 && !bend.k) q.need = 1;
  const doorOpen = o.door > .002, deep = o.rooms, hallSeen = zn === 'hall' || inC && me.p[1] < 34, front = me.p[1] < 15.75, cut = inC ? [1.19, 3.61, 15.88] : doorOpen && front ? [DOOR.x, DOOR.x + DOOR.w, 15.9, 2] : null, port = zn === 'hall' ? [DOOR.x, DOOR.x + DOOR.w, 2.06, 15.9] : null;
  if (hallSeen) q.groups.push({g: 'hall', lat: LH, cut, open: sst(.15, 1, bend.k)});
  if (hallSeen) q.groups.push({g: 'door', M: mul(move(DOOR.x, DOOR.y, 0), turn('z', Math.PI / 180 * 104 * quint(0, 1, o.door))), lat: LH});
  if (doorOpen && front || zn !== 'hall') { Object.assign(q, bands()); if (o.inB < 1) q.groups.push({g: 'corr', lat: LC, band: true, wet: 1, mir: 1, port}); let n = q.fr.length + 1; q.mirror = inC && q.st.slice(0, n).includes(2); }
  if (deep && (front || zn !== 'hall')) {
    const g = gap(o.close), yb = yB(g), b = o.fold * (1 - quint(0, 1, o.past)); q.groups.push({g: 'room', M: move(AX, AY, 0), lat: LR(AY + 3), pieces: leaves(o.fold), hum: [-400, .85 * sst(.3, 1, o.fold) * (1 - o.past), 0, 0], port}, {g: 'room', M: mul(move(AX, yb, 0), turn('z', Math.PI)), lat: LR(yb - 3), pieces: leaves(b), hum: [-400, 1 - sst(.5, .9, o.close), 0, 0], port});
    const leaf = o.past < 1 ? leavesSeen(cam, hollow(o.close, t)) : []; if (leaf.length) q.groups.push({g: 'slab', inst: leaf, noink: o.close < .68, hum: [-400, 1 - sst(.7, 1, o.close), 0, 0], amb: [.6, .44, .2], port}); if (o.close > .6 || me.p[1] > AY) q.groups.push({g: 'hall', M: move(AX, yb + 13.8, 0), lat: [LH[0] + AX, LH[1] + yb + 13.8, ...LH.slice(2)], port: [AX - .6, AX + .6, 2.16, yb + .02]});
    const c = WY + g / 2, near = Math.abs(c - me.p[1]), y = 2 * c - me.p[1], er = sst(4.5, 1.3, near); if (zn !== 'hall' && o.past < .2 && near > .25) q.figs.push({mesh: 'fig', bones: 'fig_bones', tint: [1.35, 1.35, 1.35], M: yawM(2 * AX - me.p[0], y, -me.yaw + Math.PI), row: me.speed > .12 ? row(me.speed) : 64, lat: LR(yb - 3), hum: [-400, 1 - sst(.5, .9, o.close), 0, 0], force: o.close > .9 ? 0 : -1, erase: o.close > .9 ? [0, 0, 1, lerp(1.95, -.3, er)] : null, alpha: sst(.2, .5, near), line: 2.2});
  }
  if (hallSeen) { const s = Math.PI; q.groups.push({g: 'room', M: mul(move(0, -13.8, 0), turn('z', s)), lat: LR(-16.8, 0)}); }
  // bodies
  const body = (x, y, a, e = {}) => q.figs.push({mesh: 'fig', bones: 'fig_bones', tint: [1.35, 1.35, 1.35], M: yawM(x, y, a), row: 64, line: 2, ...e});
  if (inC) { const y = me.p[1], B = (Y, st, X, a, r, e = {}) => Y < 58.6 && Y > 16.3 && body(X, Y, a, {band: 1, state: st, row: r, lat: LC, mir: st === 2 ? 1 : 0, ...e}); B(y + 4.6 - .5 * Math.sin(t * .3), 1, 2.75, 0, row(1.45, .2)); B(58 - (t * 1.1) % 41, 2, 1.72, Math.PI, row(1.45, .6)); B(42.6, 3, 3.22, -Math.PI / 2, 64, {dim: 1}); B(y + 10.5, 0, 2.15, 0, row(1.45, .9)); q.figs.push({mesh: 'ink', M: yawM(2.42, Math.max(y + 9, 56), Math.PI), band: 1, state: 0, lat: LC, line: 1.6}); }
  if (zn === 'hall' && bend.k > .3) for (const [dx, d, v, p] of [[-.9, 5.5, .95, 0], [1.2, 9, .8, .35], [-2, 14, 1.1, .7]]) body(me.p[0] + dx, Math.min(57, me.p[1] + d + .6 * Math.sin(t * .4 + d)), 0, {row: row(v, p), lat: LH, alpha: sst(.3, .6, bend.k)});
  if (ink.on && zn === 'hall') { const a = Math.atan2(me.p[0] - ink.p[0], me.p[1] - ink.p[1]); q.figs.push({mesh: 'ink', M: yawM(ink.p[0], ink.p[1], -a), lat: LH, line: 1.6, force: paper.on ? 0 : -1, alpha: paper.on ? 1 - sst(7.5, 9, paper.t) : 1}); }
  for (const b of balls) { if ((b.in === 'hall') !== (zn === 'hall') && (Math.abs(b.p[1] - 15.9) > 6 || Math.abs(b.p[0] - AX) > 1.2 || !front)) continue; q.figs.push({mesh: 'ball', M: move(...b.p), lat: LH, line: 1.6}); q.occ.push({a: b.p, b: add(b.p, [0, 0, .001]), r: .045, k: .9}); }
  if (me.hand) { const h = me.hand, a = quint(0, .45, h.a) * (1 - quint(1.5, 2.3, h.a)), e = 1 - a, up = [0, 0, 1], X = cross(up, h.n), P = add(add(h.p, h.n, .018 + e * .34), up, -.10 - e * .6); q.figs.push({mesh: 'hand', M: mul(basis(X, up, h.n, P), mul(turn('z', .10 + e * .25), turn('x', -e * .75))), flex: [.10 + e * .9, .75], lat: zn === 'corridor' ? LC : zn === 'room' ? LR(AY + 3) : LH, line: 2.4}); q.occ.push({a: add(P, up, .04), b: add(P, up, .20), r: .05, k: .7 * a}); }
  if (!bend.k) q.figs = q.figs.filter(f => f.mesh === 'hand' || seen(cam, [f.M[12], f.M[13], f.M[14] + (f.mesh === 'ball' ? 0 : 1)], f.mesh === 'ball' ? .1 : 1.5, true));
  // everything at once
  if (bend.k > 0) { const k = bend.k, e = sst(.5, 1, k); q.hum = [lamps.front, 0, (.74 + .26 * Math.sin(t * .9)) * sst(0, .6, k), 0]; q.src = [me.p[0] - .4, me.p[1] + 11, 1.2]; q.warp = k * (.7 + .3 * Math.sin(t * .8)); q.twist = k * .030 * Math.sin(t * .42); q.bend = e * .018 * Math.sin(t * .13); q.piv = [me.p[0], me.p[1], 1.35]; q.sheet = sst(.3, 1, k); }
  q.drips = [{p: [...(bend.k > .3 ? DRIP[1] : DRIP[0]), 0], a: zn === 'hall' && lamps.front < 100 ? .5 : 0}].filter(d => d.a); if (paper.on) { q.pap = [...paper.c, paper.r]; q.keep = paper.keep; q.bg.p = [.957, .922, .862]; }
  if (shifted) { q.cut_ = true; shifted = false; } return q;
}

// ------------------------------------------------------------------ run
$('load').hidden = true; $('enter').hidden = false; let last = performance.now(), n = 0, slow = 0, calm = 0;
function resize(k) { if (k) scale = k; const [w, h] = size(); if (w === E.W && h === E.H) return; canvas.width = w; canvas.height = h; E.targets(w, h); E.was = null; }
addEventListener('resize', () => resize());
function frame(dt) { if (ride) { ride.t = ride.a && !ride.a.paused && ride.a.currentTime > .05 ? ride.a.currentTime : ride.t + dt; if (ride.t > cfg.film.seconds - .05) { stopFilm(); reset(false); } else { const S = film.at(ride.t); return E.live(S, n++); } } step(dt); return E.live(scene(), n++); }
window.hum = {E, me, o, W, ink, lamps, bend, paper, balls, keys, act, frame, step, scene, reset, resize, say, sound: () => snd, unfold, get t() { return t; }, set hand(v) { hand = v; }, film: async s => { film ??= await import(base + cfg.film.module); ride = {t: s, a: null}; }, off: () => { ride = null; }};
(function loop(now) { requestAnimationFrame(loop); const real = (now - last) / 1000, dt = Math.min(.05, real); last = now; if (document.hidden || hand || dt <= 0) return; frame(dt);
  if (!fixed && n > 90) { slow = real > .024 ? slow + 1 : Math.max(0, slow - .5); calm = real < .0175 ? calm + 1 : 0; if (slow > 40 && scale > .45) { resize(scale - .125); slow = 0; } else if (calm > 900 && scale < 1 && !hum.up) { hum.up = 1; resize(scale + .125); } } })(last);
