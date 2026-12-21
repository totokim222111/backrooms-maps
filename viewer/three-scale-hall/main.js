// Three-Scale Hall: rooms that hang one below the other. ?map=three-scale-hall&seed=<anything>&room=<number>&scale=<0.4 to 1>
import * as E from './engine.js'; import {Order} from './order.js'; import {Player, ground} from './player.js'; import {Sound} from './sound.js'; import {Events} from './events.js';
const {api, zup, ss} = E, $ = id => document.getElementById(id), query = new URLSearchParams(location.search), name = (query.get('map') || 'three-scale-hall').replace(/[^\w-]/g, ''), base = new URL(`../../maps/${name}/`, import.meta.url).href, get = async f => { const r = await fetch(base + f); if (!r.ok) throw Error(`${f} ${r.status}`); return r.json(); };
const cfg = await get('scene.json'), info = await get(cfg.connector), TL = info.length, JD = info.joint.depth, seed = query.get('seed') || String(Math.floor(Math.random() * 9000) + 1000), order = new Order(cfg.rooms.length, seed, cfg.order?.round), me = new Player(), keys = new Set(); document.title = cfg.title; $('name').textContent = cfg.title; document.body.classList.add('fall');
{ const u = new URL(location.href); if (!query.get('seed')) { u.searchParams.set('seed', seed); history.replaceState(null, '', u); } }
const say = (t => (s, ms = 5000) => { $('place').textContent = s; $('place').classList.add('on'); clearTimeout(t); t = setTimeout(() => $('place').classList.remove('on'), ms); })(0);
const canvas = document.createElement('canvas'); canvas.style.cssText = 'width:100%;height:100%'; document.body.prepend(canvas); let scale = Number(query.get('scale')) || 1; const fixed = query.has('scale') || query.has('size'), px = () => { const s = query.get('size'); if (s) return s.split('x').map(Number); const k = Math.min(devicePixelRatio, 1.25) * scale, w = innerWidth * k, m = Math.min(1, 1920 * scale / w); return [w * m | 0, innerHeight * k * m | 0]; }; E.setup(canvas, ...px()); E.at(base); addEventListener('resize', () => E.size(...px()));
// ---- rooms come over the net while one falls through another
const pool = new Map(), frame = () => new Promise(k => { if (document.hidden) setTimeout(k, 30); else requestAnimationFrame(k); }); let use = 0;
function fetchRoom(k, tell) {
  let q = pool.get(k); if (!q) { q = {part: 0, ready: false, used: 0}; pool.set(k, q); q.done = (async () => { const c = cfg.rooms[k], r = await E.loadRoom(c.folder, (a, n) => { q.part = a / (n || 40e6); q.tell?.(q.part); }); r.grid = await ground(r.solid, c.cell || 3, frame); r.live = new Events(r); while (!E.warm(r)) await frame(); q.r = r; q.ready = true; return r; })().catch(e => { pool.delete(k); throw e; }); }
  q.tell = tell || q.tell; q.used = ++use; return q;
}
function tidy(now) { for (const [k, q] of [...pool].filter(([k, q]) => q.ready && !now.includes(k)).sort((a, b) => a[1].used - b[1].used)) { if (pool.size <= (cfg.keep || 4)) break; E.drop(q.r); pool.delete(k); } }
let i = 0, R = null, K = 0, ride = null, prevK = -1, T = 0, sound = null, loose = 0;
const nextK = () => order.at(i + 1); function ahead() { const n = nextK(); fetchRoom(n).done.catch(e => say('A room could not be loaded. ' + e.message)); tidy([K, n, i ? order.at(i - 1) : K]); }
function into(k, from) { K = k; R = fetchRoom(k).r; if (R.J.water) R.water = {level: R.J.water.level, bottom: R.J.water.bottom}; E.enter(R, from); me.ground = R.grid; ahead(); }
const spin = (v, a) => { const c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180); return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]; }, inverse = m => { const a = [m[0], m[4], m[8], m[1], m[5], m[9], m[2], m[6], m[10]], t = [m[12], m[13], m[14]]; return new Float64Array([m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, ...[0, 1, 2].map(r => -(a[r * 3] * t[0] + a[r * 3 + 1] * t[1] + a[r * 3 + 2] * t[2])), 1]); };
/** down through the joint into the next room, or up into the last one. nothing of either can be seen there */
function pass(down) {
  if (down) { const e = R.exit, m = E.place([e[0], e[1], e[2] - TL], e[3]), n = inverse(m); me.eye = [0, 1, 2].map(r => n[r] * me.eye[0] + n[4 + r] * me.eye[1] + n[8 + r] * me.eye[2] + n[12 + r]); me.v = spin(me.v, -e[3]); me.yaw += e[3] * Math.PI / 180; i++; into(order.at(i), n); }
  else { const o = fetchRoom(order.at(i - 1)).r, e = o.exit, m = E.place([e[0], e[1], e[2] - TL], e[3]); me.eye = [0, 1, 2].map(r => m[r] * me.eye[0] + m[4 + r] * me.eye[1] + m[8 + r] * me.eye[2] + m[12 + r]); me.v = spin(me.v, e[3]); me.yaw -= e[3] * Math.PI / 180; i--; into(order.at(i), m); }
  say(cfg.rooms[K].title);
}
async function visit(k) { ride = null; say(cfg.rooms[k].title + ' is on its way'); await fetchRoom(k).done; order.put(i + 1, k); i++; into(k); me.fly = false; me.v = [0, 0, -2]; me.eye = [0, 0, TL - 3.6]; me.look([0, .25, -1]); say(cfg.rooms[k].title); }
function start(fresh) { if (!fresh) { order.put(i + 1, 0); i++; } into(0); const s = cfg.spawn; me.eye = zup(s.position); me.eye[2] += 1.55; me.v = [0, 0, 0]; me.fly = false; ride = null; me.look(zup(s.look)); say(`${cfg.rooms[0].title}. Seed ${seed}`); }
// ---- the camera of the film, room by room. a room without one is fallen through in a straight line
function pathAt(r, f) { const c = r.path, e = r.exit; if (!c) { const z0 = TL - JD, z1 = e[2] - JD, n = Math.abs(z0 - z1) / 2 * 24, k = ss(.2, .8, f / n); return {n, p: [e[0] * k, e[1] * k, z0 + (z1 - z0) * f / n], f: [0, .02, -1], u: [0, 1, 0], fov: 80}; } const n = r.J.camera.frames - 1, a = Math.min(n - .001, Math.max(0, f)), j = Math.floor(a), t = a - j, q = Array.from({length: 11}, (_, k) => c[j * 11 + k] * (1 - t) + c[(j + 1) * 11 + k] * t); return {n, p: zup(q), f: E.norm(zup(q.slice(3))), u: E.norm(zup(q.slice(6))), fov: q[9], ev: q[10]}; }
function join() { let best = 0, d = 1e9; const n = pathAt(R, 0).n; for (let f = 0; f <= n; f += 6) { const p = pathAt(R, f).p, q = Math.hypot(p[0] - me.eye[0], p[1] - me.eye[1], p[2] - me.eye[2]); if (q < d) { d = q; best = f; } } ride = {f: best, k: 0, p: [...me.eye], d: me.dir}; say('With the camera. P lets go'); }
// ---- hands
addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey) return; keys.add(e.code); const d = e.code.match(/^(?:Digit|Numpad)([1-9])$/); if (d && cfg.rooms[d[1] - 1]) visit(d[1] - 1).catch(e => say(e.message)); if (e.code === 'KeyP') ride ? letGo() : join(); if (e.code === 'KeyF') { me.fly = !me.fly; ride = null; say(me.fly ? 'Flying, through everything' : 'Falling again'); } if (e.code === 'KeyR') start(); if (e.code === 'KeyM' && sound) say(sound.toggle() ? 'Sound on' : 'Sound off'); if (e.code === 'Space') e.preventDefault(); }); addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
function letGo() { const q = pathAt(R, ride.f); me.look(q.f); me.v = [0, 0, -2]; ride = null; say('On your own again'); }
const locked = () => document.pointerLockElement === canvas, walking = on => document.body.classList.toggle('walking', on); let drag = false; async function lock() { try { await canvas.requestPointerLock(); drag = false; } catch (e) { if (window.top !== window || /WrongDocument|NotSupported/.test(e.name)) { drag = true; walking(true); } } }
$('enter').addEventListener('click', () => { sound ||= new Sound(); sound.c.resume(); lock(); $('enter').blur(); }); canvas.addEventListener('click', () => { if (!locked()) lock(); }); document.addEventListener('pointerlockchange', () => walking(locked())); addEventListener('mousemove', e => { if (locked() || drag && e.buttons) me.head(e.movementX * .0021, e.movementY * .0021); });
const pad = () => { const g = [...navigator.getGamepads?.() || []].find(Boolean), z = v => Math.abs(v) > .15 ? v : 0; return g ? {x: z(g.axes[0]), z: -z(g.axes[1]), rx: z(g.axes[2] || 0), ry: z(g.axes[3] || 0), up: g.buttons[0]?.pressed, run: g.buttons[1]?.pressed || g.buttons[7]?.pressed} : null; };
// ---- one frame
let lastStep = 0, slow = 0, count = 0, clock = 0; const times = [];
function tick(dt, force) {
  T += dt; const w = force || {x: (keys.has('KeyD') || keys.has('ArrowRight')) - (keys.has('KeyA') || keys.has('ArrowLeft')), z: (keys.has('KeyW') || keys.has('ArrowUp')) - (keys.has('KeyS') || keys.has('ArrowDown')), run: keys.has('ShiftLeft') || keys.has('ShiftRight'), up: keys.has('Space')}, g = force ? null : pad(); if (g) { w.x += g.x; w.z += g.z; w.run ||= g.run; w.up ||= g.up; me.head(g.rx * dt * 2.4, g.ry * dt * 2); }
  let cam; if (ride) { const n = pathAt(R, 0).n; ride.f += dt * 24; ride.k = Math.min(1, ride.k + dt / 1.4); if (ride.f >= n) { if (fetchRoom(nextK()).ready) { const f = ride.f - n; me.eye = pathAt(R, n).p; pass(true); ride.f = f; } else ride.f = n - .01; } const q = pathAt(R, ride.f), k = ss(0, 1, ride.k), p = q.p.map((v, j) => ride.p[j] + (v - ride.p[j]) * k), f = E.norm(q.f.map((v, j) => ride.d[j] + (v - ride.d[j]) * k)); me.eye = p; me.v = [0, 0, -2]; me.look(f); cam = {p, f, u: k < 1 ? upOf(f) : q.u, fov: 80 + (q.fov - 80) * k, ev: k >= 1 ? q.ev : undefined}; }
  else {
    const h = E.state(me.eye); me.go(dt, w, {...h, fall: cfg.rooms[K].fall || R.J.fall_speed, exit: R.exit, turn: R.exit[3], water: R.water}); const s = E.state(me.eye);
    if (s.in1 && s.h1 >= JD) { if (fetchRoom(nextK()).ready) pass(true); else { me.eye[2] = R.exit[2] - JD + .01; me.v[2] = 0; const q = fetchRoom(nextK()); say(`The next room is on its way, ${Math.round(q.part * 100)} %`, 900); } }
    else if (s.in0 && s.h0 < JD - .15 && !me.fly) { if (i > 0 && me.v[2] > 0 && fetchRoom(order.at(i - 1)).ready) pass(false); else { me.eye[2] = TL - JD + .15; me.v[2] = Math.min(0, me.v[2]); } }
    const lo = Math.min(R.J.bounds.min[1], R.exit[2]) - 12; if (me.eye[2] < lo || !me.eye.every(Number.isFinite)) { me.eye = [0, 0, TL - 3.6]; me.v = [0, 0, -2]; loose++; }
    const f = me.dir; cam = {p: me.eye, f, u: upOf(f), fov: 86};
    if (sound && me.stood && me.step - lastStep > 1.25) { lastStep = me.step; sound.step(); }
  }
  R.live.step(dt, T, cam.p, api.GL);
  if (sound) sound.set(Math.hypot(...me.v) * (!ride && me.wet ? .4 : 1), R.J.air.kind !== 'floors', R.J.air.kind === 'floors' ? .8 : 0); return cam;
}
function upOf(f) { return Math.abs(f[2]) > .9995 ? [Math.sin(me.yaw), Math.cos(me.yaw), 0] : [0, 0, 1]; }
function loop(now) {
  requestAnimationFrame(loop); if (window.hall.hold) return; const real = (now - clock) / 1000, dt = Math.min(.05, Math.max(.001, real)); clock = now; const c = tick(dt); api.still = false; E.render({...c, t: T, dt});
  // when the card cannot keep up, the picture gets coarser before it gets slower
  if (!fixed && !document.hidden && real < .5) { times.push(real); if (times.length >= 90) { const m = times.sort((a, b) => a - b)[45]; times.length = 0; if (m > 1 / 48 && scale > .55) { scale = Math.max(.5, scale * .85); E.size(...px()); slow++; } else if (m < 1 / 58 && scale < 1 && slow < 4) { scale = Math.min(1, scale * 1.1); E.size(...px()); } } }
}
// ---- first the room in which one stands, then the one below
const bar = v => $('bar').style.transform = `scaleX(${v})`; let a = 0, b = 0; const both = () => bar(.65 * a + .35 * b); const t0 = performance.now(); await Promise.all([E.loadThroat(info), fetchRoom(0, v => { a = v; both(); }).done, E.compile(v => { b = v; both(); })]);
window.hall = {E, api, me, cfg, order, seed, tick, visit, start, join, pathAt, loadMs: Math.round(performance.now() - t0), get hold() { return this.h; }, set hold(v) { this.h = v; }, get now() { return {i, k: K, room: cfg.rooms[K].folder, eye: [...me.eye], ride: ride?.f, loose, stood: me.stood > 0, next: fetchRoom(nextK()).ready}; }, letGo, frame: (o = {}, n = 1, dt = 1 / 60) => { for (let k = 0; k < n; k++) E.render({p: me.eye, f: me.dir, u: upOf(me.dir), fov: 86, t: T, dt, ...o}); }, get R() { return R; }, fetchRoom};
start(true); if (query.get('room')) await visit(Math.min(cfg.rooms.length, Math.max(1, query.get('room') | 0)) - 1); $('load').hidden = true; $('enter').hidden = false; document.body.dataset.ready = '1'; requestAnimationFrame(t => { clock = t; loop(t); });
