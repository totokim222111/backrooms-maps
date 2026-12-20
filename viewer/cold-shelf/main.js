// Walk through The Cold Shelf: a kitchen, the refrigerator in it, the black hole at its back, and the lattice of refrigerators inside a drop of water on the kitchen tap.
// Reads the same files a game would: the glTF files, the light grids, scale.js and scene.json. The renderer is the film's own (engine.js, far.js, hole.js, shaders.js).
// Everything here is in the film's axes: x to the right, y into the refrigerator, z up.
import {film} from './engine.js';
import {glb, solid, film as zup, gltf as yup} from './load.js';
import {Ground, Walker, add, sub, dot, cross, norm, len} from '../sixth-floor/body.js';

const $ = id => document.getElementById(id), query = new URLSearchParams(location.search), name = (query.get('map') || 'cold-shelf').replace(/[^\w-]/g, ''), base = new URL(`../../maps/${name}/`, import.meta.url).href, cfg = await (await fetch(base + 'scene.json')).json(), S = await import(base + cfg.scale.module);
document.title = cfg.title; $('name').textContent = cfg.title; document.body.classList.add('cold');
const canvas = document.createElement('canvas'); canvas.id = 'c'; canvas.style.cssText = 'width:100vw;height:100vh;object-fit:cover'; document.body.prepend(canvas);
const [, hit] = await Promise.all([film.init(canvas, base, cfg, k => $('bar').style.transform = `scaleX(${k})`), Promise.all([glb(base + cfg.files.shelf_collision), glb(base + cfg.files.kitchen_collision)])]);

// ------------------------------------------------------------------ the ground. On the shelf you are 1 and it is measured in metres, in the kitchen you are 150
const BIG = cfg.scale.kitchen, HOLE = zup(cfg.hole.position), RS = cfg.hole.radius, TAP = zup(cfg.tap), HINGE = zup(cfg.door.origin), OPEN = -cfg.door.open, KAP = film.more.KAP, OUT = .6 / KAP, INSIDE = film.more.dropC({}), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k, ease = k => k * k * (3 - 2 * k), span = (v, a, b) => clamp((v - a) / (b - a), 0, 1);
const shelf = new Ground(solid(hit[0]), new Uint8Array(1e5), 4), room = solid(hit[1], ['door']), leaf = solid({...hit[1], J: {...hit[1].J, nodes: hit[1].J.nodes.filter(n => n.name.startsWith('door'))}}); let kitchen, swung = null;
function swing(a) { if (swung !== null && Math.abs(a - swung) < .02) return; swung = a; const t = new Float32Array(room.length + leaf.length), c = Math.cos(-a), s = Math.sin(-a); t.set(room); for (let i = 0; i < leaf.length; i += 3) { const x = leaf[i] - HINGE[0], y = leaf[i + 1] - HINGE[1], k = room.length + i; t[k] = HINGE[0] + x * c - y * s; t[k + 1] = HINGE[1] + x * s + y * c; t[k + 2] = leaf[i + 2]; } for (let i = 0; i < t.length; i++) t[i] /= BIG; kitchen = new Ground(t, new Uint8Array(t.length / 9), .5); if (me) me.ground = where === 'shelf' ? shelf : kitchen; }

// ------------------------------------------------------------------ you
let where = 'kitchen', size = BIG, me = null, trip = null, ride = null, fade = 0, still = 0, far = {p: [0, 300, 84], v: [0, 0, 0]}; const door = {a: 0, to: 0}, torch = {on: true}, keys = new Set();
swing(0); me = new Walker(kitchen); const eye = () => where === 'kitchen' ? me.eye.map(v => v * BIG) : where === 'shelf' ? me.eye : far.p, floor = cfg.sizes.kitchen_floor;
const say = (t => s => { $('place').textContent = s; $('place').classList.add('on'); clearTimeout(t); t = setTimeout(() => $('place').classList.remove('on'), 5000); })(0);
function stand(w, p, f) { where = w; size = w === 'kitchen' ? BIG : 1; me.ground = w === 'shelf' ? shelf : kitchen; me.fly = false; me.place(w === 'kitchen' ? p.map(v => v / BIG) : p, [0, 0, 1], f); still = 0; }
const SPOT = [
  () => { stand('kitchen', [10, -300, floor], [-.05, 1, -.02]); say('The kitchen. O opens the refrigerator, E takes you in'); },
  () => { door.to = OPEN; if (door.a < 1) door.a = OPEN; stand('shelf', [0, 34, .02], [0, 1, .08]); say('The shelf. You are a hundred and fifty times smaller'); },
  () => { door.to = door.a = OPEN; stand('shelf', [4, 262, S.shelfHeight(4, -262) + .3], [-.05, 1, .12]); say('The glass sinks towards it. Walk on to fall in'); },
  () => { where = 'far'; far = {p: [40, -430, 150], v: [0, 0, 0]}; me.up = [0, 0, 1]; me.look([-.05, 1, -.08]); say('Every one of them is a refrigerator. The further you go, the faster'); },
  () => { where = 'drop'; far = {p: add(INSIDE, [1.1, -2.6, .5]), v: [0, 0, 0]}; me.up = [0, 0, 1]; me.look(sub(INSIDE, far.p)); say('The drop on the kitchen tap. They are all in there'); }];
function go(i) { trip = ride = null; fade = 0; SPOT[i](); film.LV.ev = 0; film.LV.i = 0; }

/** kitchen <-> shelf: growing and walking are one movement, so that every step stays a step */
function grow(to) {
  const a = {p: eye(), f: me.direction, s: size}, down = to === 'shelf', b = down ? {p: [0, 26, 1.6], f: [0, 1, .02], s: 1} : {p: [12, -150, floor + 1.6 * BIG * .95], f: norm([-.06, 1, -.42]), s: BIG}; door.to = OPEN;
  const c = down ? {p: [6, -175, 30], f: norm([-.02, 1, -.10])} : a, first = down ? .38 : 0, hold = down ? Math.max(0, (OPEN - door.a) / .9 - 1.2) : 0;      // first in front of the open door, bent down; then smaller and smaller
  trip = {t: -hold, T: down ? 6.5 : 4, step(k) { if (k < first) { const q = ease(clamp(k / first, 0, 1)); return {p: a.p.map((v, i) => mix(v, c.p[i], q)), f: norm(a.f.map((v, i) => mix(v, c.f[i], q)))}; } k = ease((k - first) / (1 - first)); const s = a.s * Math.pow(b.s / a.s, k), w = (s - b.s) / (a.s - b.s); size = s; return {p: b.p.map((v, i) => mix(v, c.p[i], w)), f: norm(b.f.map((v, i) => mix(v, c.f[i], down ? Math.sqrt(w) : w)))}; }, end() { if (down) SPOT[1](); else stand('kitchen', [b.p[0], b.p[1], floor], b.f); if (down) { me.place([0, 26, .02], [0, 0, 1], b.f); } } };
}
/** into the hole: out of it you come where there are many more of them */
function fall() { const a = {p: eye(), f: me.direction}, d = norm(sub(HOLE, a.p)), l = len(sub(HOLE, a.p)); trip = {t: 0, T: 4.5, step(k) { const q = k * k * k; fade = span(k, .80, 1); return {p: add(a.p, d, (l - .2) * q), f: norm(a.f.map((v, i) => mix(v, d[i], ease(Math.min(1, k * 2)))))}; }, end() { where = 'far'; far = {p: [0, 316, 84], v: [0, -26, 0]}; me.up = [0, 0, 1]; me.look([0, -1, 0]); say('Fly out, and look back'); trip = {t: 0, T: 2, step(k) { fade = 1 - k; return null; }, end() { fade = 0; }}; }}; }

function act(code) {
  if (ride && code !== 'KeyP') return; const d = code.match(/^(?:Digit|Numpad)([1-5])$/); if (d) return go(d[1] - 1); if (trip) return;
  if (code === 'KeyO') door.to = door.to > .5 ? 0 : OPEN; if (code === 'KeyT') torch.on = !torch.on; if (code === 'KeyR') go(0); if (code === 'KeyF' && (where === 'kitchen' || where === 'shelf')) { me.fly = !me.fly; me.velocity = [0, 0, 0]; }
  if (code === 'KeyE') { if (where === 'kitchen') grow('shelf'); else if (where === 'shelf') grow('kitchen'); } if (code === 'KeyP') { ride = ride ? null : {t: 24}; film.LV.ev = 0; if (!ride) go(0); } if (code === 'KeyM' && sound) sound.state === 'running' ? sound.suspend() : sound.resume();
}
addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey) return; keys.add(e.code); act(e.code); if (e.code === 'Space') e.preventDefault(); if (e.code === 'Escape' && drag) walking(false); }); addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
const locked = () => document.pointerLockElement === canvas, walking = on => document.body.classList.toggle('walking', on); let drag = false, sound = null;
// where the mouse may not be locked (a page inside another page) you look around by dragging
async function lock() { try { await canvas.requestPointerLock(); drag = false; } catch (e) { if (window.top !== window || /WrongDocument|NotSupported/.test(e.name)) { drag = true; walking(true); } } }
$('enter').addEventListener('click', () => { hum(); lock(); $('enter').blur(); }); canvas.addEventListener('click', () => { if (!locked()) lock(); }); document.addEventListener('pointerlockchange', () => walking(locked()));
addEventListener('mousemove', e => { if ((locked() || drag && e.buttons & 1) && !ride && !trip) { const c = v => clamp(v, -200, 200) * (drag ? -.003 : .0017); me.turnHead(c(e.movementX), c(e.movementY)); still = 0; } });

// ------------------------------------------------------------------ the compressor, and the air
let gain = null;
function hum() {
  if (sound) return; sound = new AudioContext(); gain = sound.createGain(); gain.gain.value = 0; gain.connect(sound.destination); const n = sound.sampleRate * 4, b = sound.createBuffer(1, n, sound.sampleRate), d = b.getChannelData(0); let a = 0, c = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; a += (w - a) * .02; c += (w - c) * .2; d[i] = a * 1.6 + c * .05; } for (let i = 0; i < 4000; i++) d[i] = d[i] * i / 4000 + d[n - 4000 + i] * (1 - i / 4000);
  const s = sound.createBufferSource(); s.buffer = b; s.loop = true; s.loopEnd = (n - 4000) / sound.sampleRate; const g = sound.createGain(); g.gain.value = .35; s.connect(g).connect(gain); s.start(); for (const [f, v] of [[50, .10], [100, .075], [150, .020], [200, .022], [300, .008]]) { const o = sound.createOscillator(), q = sound.createGain(); o.frequency.value = f; q.gain.value = v; o.connect(q).connect(gain); o.start(); }
}

// ------------------------------------------------------------------ one step
const BASE = {door: 0, bulb: 1, hall: 1, night: 1, disc: 0, town: 1, torch: 0, size: 1, fog: 1, spin: 0, lat: 0, drop: 0, neck: .3, dropz: 0, wob: 0, kit: 0, lhole: 0};
function step(dt, t) {
  door.a += clamp(door.to - door.a, -dt * .9, dt * .9); const held = k => keys.has(k) ? 1 : 0, want = {x: held('KeyD') + held('ArrowRight') - held('KeyA') - held('ArrowLeft'), z: held('KeyW') + held('ArrowUp') - held('KeyS') - held('ArrowDown'), run: held('ShiftLeft') || held('ShiftRight'), jump: held('Space')}; if (door.a === door.to) swing(door.a);
  if (ride) { ride.t += dt; if (ride.t > film.story.end - 2) ride = null, go(0); else return {ride: ride.t}; }
  let pose = null; if (trip) { const q = trip; q.t += dt; pose = q.step(Math.min(1, q.t / q.T)); if (q.t >= q.T) { trip = null; q.end(); pose = null; } }
  if (!pose && (where === 'kitchen' || where === 'shelf')) {
    const p = eye(), g = zup(S.gravityAt(yup(p), size)); if (where === 'shelf' && me.fly) want.run = want.run && .5; const v0 = me.centre; for (let n = Math.ceil(dt / .017), i = 0; i < n; i++) me.step(dt / n, norm(g), want);
    if (where === 'shelf' && !trip) { const e = me.eye; if (len(sub(e, HOLE)) < RS * 2.6 || Math.hypot(e[0] - HOLE[0], e[1] - HOLE[1]) < RS * 2) fall(); else if (e[1] < -3 || e[2] < -90) grow('kitchen'); } else if (where === 'kitchen' && me.feet[2] * BIG < floor - 80) go(0);
    const l = len(sub(v0, me.centre)); if (!want.x && !want.z && !want.jump && me.stood > 0 && !me.fly && l < .012 && !(where === 'shelf' && len(sub(p, HOLE)) < 60)) { me.centre = v0; me.velocity = [0, 0, 0]; } else if (l > 2e-4) still = 0;
  }
  if (!pose && (where === 'far' || where === 'drop')) {                                  // flying: the speed is a share of the distance, from a step to a hundred thousand kilometres
    const inn = where === 'far', r = inn ? Math.min(len(sub(far.p, [0, 0, 70])), len(sub(far.p, [0, 0, 70])) + 1) : len(sub(far.p, INSIDE)), v = (inn ? clamp(r * .55, 24, 9e4) : clamp((r - .5) * .7, .12, 60)) * (want.run ? 2.5 : 1), side = cross(me.forward, me.up), d = add(me.direction.map(q => q * want.z), side, want.x); for (let i = 0; i < 3; i++) { far.v[i] += ((d[i] + me.up[i] * want.jump * .6) * v - far.v[i]) * (1 - Math.exp(-dt * 3)); far.p[i] += far.v[i] * dt; } if (len(far.v) > v * .002) still = 0;
    const R = len(far.p), M = film.more; if (inn && R > OUT * .999) { far.p = M.toWorld(far.p, INSIDE); far.v = M.turn(far.v).map(q => q * KAP); const f = M.turn(me.direction); where = 'drop'; me.look(f); say('You were in a drop on the tap'); } else if (!inn && r < .6 * .97) { const f = M.unturn(me.direction); far.p = M.toLat(far.p, INSIDE); far.v = M.unturn(far.v).map(q => q / KAP); where = 'far'; me.look(f); say('In the drop: ice, and it is made of refrigerators'); } else if (!inn && r > 70) { SPOT[0](); stand('kitchen', [150, -110, floor], norm([.35, 1, -.15])); }
  }
  const p = pose?.p || eye(), f = pose?.f || me.direction, s = {...BASE, door: door.a, bulb: door.a > .015 ? 1 : 0, spin: t, size}; let o = {p, f, u: me.up, fov: 76, s, fade: 1 - fade};
  if (where === 'kitchen' || where === 'shelf') { s.torch = torch.on ? .55 : 0; s.disc = span(size, 24, 12); } else { o = {...o, p: [-4, 330.7, 14.2], fov: 64}; const r = len(sub(far.p, [0, 0, 70])); Object.assign(s, {size: 1, town: .3}); if (where === 'far') { const near = r < 3000; o.lp = far.p; Object.assign(s, {lat: 1, lhole: 1, disc: near ? 1 : 0, door: near ? OPEN : .1, bulb: near ? 1 : .9, hall: near ? 0 : 1, night: near ? .45 : 1, kit: near ? 0 : clamp(Math.pow(R_(r), 1.25), 0, 1)}); } else { o.p = far.p; Object.assign(s, {drop: 1, kit: 1, door: .1, bulb: .9}); } }
  still += dt; o.still = still > .35 && !trip && Math.abs(door.a - door.to) < 1e-6; if (gain) gain.gain.setTargetAtTime(where === 'far' ? .12 : where === 'shelf' ? .5 : .28, sound.currentTime, .4); return o;
}
const R_ = r => r / (OUT * 1.1);

// ------------------------------------------------------------------ run
$('load').hidden = true; $('enter').hidden = false; go((query.get('at') | 0 || 1) - 1); let last = performance.now(), hand = false, T0 = 0;
function frame(dt) { T0 += dt; return film.live(step(dt, T0), dt, T0); }
window.cold = {film, me, go, act, keys, frame, grow, get state() { return {where, size, eye: eye(), far: far.p, door: door.a, stood: me.stood, trip: !!trip}; }, set hand(v) { hand = v; }};
(function loop(now) { requestAnimationFrame(loop); const dt = Math.min(.05, (now - last) / 1000); last = now; if (document.hidden || hand || dt <= 0) return; frame(dt); })(last);
