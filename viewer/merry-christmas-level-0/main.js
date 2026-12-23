// Walk through Merry Christmas, Level 0: follow the string of lights, sit down, wait. Reads the same files a game would. MIT, totokim222111
import * as T from 'three-film';
import { QUADV, PLACEV, PLACEF, FIREV, FIREF, DOWNF, UPF, POSTF } from './shaders.js';
import { download as fetchFile, parse } from '../sixth-floor/glb.js';
import { Ground, Walker, add, sub, dot, cross, norm, len } from '../sixth-floor/body.js';
import { Sound } from './sound.js';

const query = new URLSearchParams(location.search), $ = id => document.getElementById(id), low = query.get('q') === 'low', U = value => ({ value }), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
let busy = 0; const waiting = [];                                                    // four files at a time, and ask again when a small server refuses
async function download(url, tell = () => {}) {
  if (busy > 3) await new Promise(r => waiting.push(r)); else busy++;
  try { for (let n = 0; ; n++) { let part = 0; try { return await fetchFile(url, k => { part += k; tell(k); }); } catch (e) { tell(-part); if (n > 4) throw e; await new Promise(r => setTimeout(r, 300 * 2 ** n)); } } }
  finally { waiting.length ? waiting.shift()() : busy--; }
}
const base = new URL('../../maps/merry-christmas-level-0/', import.meta.url).href, cfg = await (await fetch(base + 'scene.json')).json(); document.title = $('name').textContent = cfg.title; document.body.classList.add('merry');
let got = 0; const tell = n => { got += n; $('bar').style.transform = `scaleX(${Math.min(1, got / 125e6)})`; };
const R = new T.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }), gl = R.getContext(); R.autoClear = false; R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; document.body.prepend(R.domElement);
const [hitBuf, thingBuf, ...parts] = await Promise.all([cfg.files.collision, cfg.files.things, ...cfg.files.map].map(f => download(base + f, tell)));

// materials as a table for the shaders, pictures as two stacks
const NAMES = Object.keys(cfg.materials), PICS = [...new Set(NAMES.map(n => cfg.materials[n].texture).filter(Boolean))], BUMPS = [...new Set(NAMES.map(n => cfg.materials[n].normal).filter(Boolean))], KIND = { solid: 0, glass: 1, cutout: 2 }, GLOW = { screen: 9, night: 8, sign: 0, signglow: 7, digit: 7, tube: 6, bulb: 5, ember: 4, flamelet: 3 };
const row = f => { const a = Array.from({ length: 80 }, () => new T.Vector4(-1, -1, 1, .04)); NAMES.forEach((n, i) => a[i].set(...f(cfg.materials[n], n))); return U(a); };
const ma = row(m => [m.texture ? PICS.indexOf(m.texture) : -1, m.normal ? BUMPS.indexOf(m.normal) : -1, m.rough, m.f0]), mb = row(m => [m.mirror, m.metal, KIND[m.kind], 0]), mc = row((m, n) => [...m.emission, GLOW[n] || 0]);
async function stack(list, size) {
  const t = new T.DataArrayTexture(null, size, size, list.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = low ? 2 : 8; t.generateMipmaps = true; t.source.dataReady = false; t.needsUpdate = true; R.initTexture(t);
  await Promise.all(list.map(async (n, i) => { const raw = await download(base + cfg.files.textures + n, tell), b = await createImageBitmap(new Blob([raw], { type: n.endsWith('png') ? 'image/png' : 'image/jpeg' }), { resizeWidth: size, resizeHeight: size, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    R.state.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(t).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, size, size, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); }));
  R.state.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(t).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); R.state.unbindTexture(); return t;
}
const pics = await stack(PICS, low ? 512 : 1024), bumps = await stack(BUMPS, low ? 256 : 1024);

// ------------------------------------------------------------------ what is drawn
const half = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }, rt = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { ...half, ...o }), cube = s => new T.WebGLCubeRenderTarget(s, { ...half, depthBuffer: true, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
const ES = low ? 64 : 128, E = { now: cube(ES), next: cube(ES), none: cube(4), face: 0 }, video = f => { const v = document.createElement('video'); v.src = base + f; v.playsInline = true; v.preload = 'auto'; v.crossOrigin = 'anonymous'; const t = new T.VideoTexture(v); t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = T.LinearFilter; return { v, t }; };
const tape = video(cfg.files.tape), glass = video(cfg.files.reflection); glass.v.muted = true; const col = cfg.light.colours, V3 = a => new T.Vector3(...a);
const u = { vp: U(new T.Matrix4()), cam: U(new T.Vector3()), time: U(0), ma, mb, mc, pics: U(pics), bumps: U(bumps), env: U(E.none.texture), tape: U(tape.t), back: U(glass.t), cTv: U(V3(col.television)), cFire: U(V3(col.fire)), cTube: U(col.tubes.map(V3)), tubes: U(new T.Vector3(1, 1, 1)), fireK: U(1), tvOn: U(0), backK: U(0), cordK: U(1), asleep: U(0) };
const raw = (vs, fs, uniforms, o = {}) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms, side: T.DoubleSide, ...o }), CLEAR = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.SrcAlphaFactor, blendDst: T.OneMinusSrcAlphaFactor }, LIGHTEN = { ...CLEAR, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };
const S = { solid: new T.Scene(), clear: new T.Scene(), glow: new T.Scene() }; for (const s of Object.values(S)) s.matrixWorldAutoUpdate = false;
const solid = raw(PLACEV, PLACEF, { ...u, at: U(new T.Matrix4()), tint: U(1) }), pane = raw(PLACEV, PLACEF, { ...u, at: U(new T.Matrix4()), tint: U(1) }, { ...CLEAR, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
/** all primitives of one mesh in one geometry; the number of the material goes into the free fourth byte of the colour */
function join(file, prims) {
  const J = file.json, P = prims.map(p => ({ ...p.attributes, i: p.indices, m: NAMES.indexOf(J.materials[p.material].name) })), n = P.reduce((s, p) => s + J.accessors[p.POSITION].count, 0), k = P.reduce((s, p) => s + J.accessors[p.i].count, 0), g = new T.BufferGeometry();
  const A = { position: [Float32Array, 3, 'POSITION'], normal: [Float32Array, 3, 'NORMAL'], uv: [Float32Array, 2, 'TEXCOORD_0'], color: [Uint8Array, 4, 'COLOR_0'], light: [Uint8Array, 4, '_LIGHT'], light2: [Uint8Array, 4, '_LIGHT2'] }, ix = new Uint32Array(k);
  for (const [name, [K, s, key]] of Object.entries(A)) { const a = new K(n * s); let o = 0; for (const p of P) { const q = file.read(p[key]); a.set(q, o * s); if (name === 'color') for (let j = o * 4 + 3; j < (o + q.length / 4) * 4; j += 4) a[j] = p.m; o += q.length / s; } g.setAttribute(name, new T.BufferAttribute(a, s, K === Uint8Array)); }
  let o = 0, b = 0; for (const p of P) { const q = file.read(p.i); for (let j = 0; j < q.length; j++) ix[o + j] = q[j] + b; o += q.length; b += J.accessors[p.POSITION].count; } g.setIndex(new T.BufferAttribute(ix, 1)); return g;
}
function mesh(sc, geo, mat) { const m = new T.Mesh(geo, mat); m.matrixAutoUpdate = m.matrixWorldAutoUpdate = false; m.frustumCulled = false; sc.add(m); return m; }
const isClear = (J, p) => cfg.materials[J.materials[p.material].name].kind !== 'solid'; let triangles = 0;
for (const b of parts) { const f = parse(b); for (const q of f.nodes) for (const c of [false, true]) { const l = f.json.meshes[q.mesh].primitives.filter(p => isClear(f.json, p) === c); if (!l.length) continue; const g = join(f, l); triangles += g.index.count / 3; mesh(c ? S.clear : S.solid, g, c ? pane : solid); } }
// things: every node with its own place, shown before one falls asleep, after it, or always
const F = parse(thingBuf), things = {};
for (const q of F.nodes) { const ex = F.json.nodes.find(n => n.name === q.name).extras, t = things[q.name] = { ...ex, home: Float32Array.from(q.matrix), at: U(new T.Matrix4().fromArray(q.matrix)), meshes: [], hidden: false }; for (const c of [false, true]) { const l = F.json.meshes[q.mesh].primitives.filter(p => isClear(F.json, p) === c); if (!l.length) continue; const g = join(F, l); triangles += g.index.count / 3; const m = raw(PLACEV, PLACEF, { ...u, at: t.at, tint: U(ex.strength ?? 1) }, c ? { ...CLEAR, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 } : {}); t.meshes.push(mesh(c ? S.clear : S.solid, g, m)); } }
const quadGeo = new T.BufferGeometry(); quadGeo.setAttribute('position', new T.BufferAttribute(new Float32Array(12), 3)); quadGeo.setIndex([0, 1, 2, 2, 1, 3]); const board = (at, size, what, k) => { const m = raw(FIREV, FIREF, { vp: u.vp, cam: u.cam, time: u.time, at: U(V3(at)), size: U(new T.Vector2(...size)), k, what: U(what) }, LIGHTEN); return mesh(S.glow, quadGeo, m); };
const fk = cfg.reach.fire; board([fk[0], fk[1] - .19, fk[2] + .02], [.66, .72], 0, u.fireK); const steam = cfg.reach.cups.map((c, i) => board([c[0], c[1], c[2]], [.11, .34], 1, U(1)));

// ------------------------------------------------------------------ passes
const quad = new T.Mesh(new T.BufferGeometry()), flat = new T.Scene(), eye = new T.PerspectiveCamera(); quad.geometry.setAttribute('position', new T.BufferAttribute(new Float32Array(9), 3)); quad.geometry.setDrawRange(0, 3); quad.frustumCulled = false; flat.add(quad); eye.matrixWorldAutoUpdate = false;
const FQ = { depthTest: false, depthWrite: false }, downM = raw(QUADV, DOWNF, { src: U(null), px: U(new T.Vector2()), first: U(0) }, FQ), upM = raw(QUADV, UPF, { src: U(null), add: U(null), px: U(new T.Vector2()), k: U(.55) }, FQ), postM = raw(QUADV, POSTF, { src: U(null), bl: U(null), expo: U(1), frame: U(0), grain: U(.035) }, FQ), full = (m, t) => { quad.material = m; R.setRenderTarget(t); R.render(flat, eye); };
let W = 0, H = 0, main, down = [], up = [];
function resize() { const d = Math.min(devicePixelRatio, low ? 1 : 1.5), w = Math.max(2, Math.round(innerWidth * d)), h = Math.max(2, Math.round(innerHeight * d)); if (w === W && h === H) return; W = w; H = h; R.setPixelRatio(1); R.setSize(w, h, false); R.domElement.style.width = '100%'; R.domElement.style.height = '100%'; for (const t of [main, ...down, ...up]) t?.dispose(); main = rt(w, h, { depthBuffer: true, samples: low ? 0 : 4 }); const S_ = i => [Math.max(2, w >> i + 1), Math.max(2, h >> i + 1)]; down = [0, 1, 2, 3, 4, 5].map(i => rt(...S_(i))); up = [0, 1, 2, 3, 4].map(i => rt(...S_(i))); }
const NEAR = .04, FAR = 90, VW = new T.Matrix4(), PJ = new T.Matrix4();
function look(p, x, y, z, tx, ty) { VW.set(x[0], x[1], x[2], -dot(x, p), y[0], y[1], y[2], -dot(y, p), -z[0], -z[1], -z[2], dot(z, p), 0, 0, 0, 1); PJ.set(1 / tx, 0, 0, 0, 0, 1 / ty, 0, 0, 0, 0, -(FAR + NEAR) / (FAR - NEAR), -2 * FAR * NEAR / (FAR - NEAR), 0, 0, -1, 0); u.vp.value.multiplyMatrices(PJ, VW); u.cam.value.set(...p); }
function draw(target, face) { R.setRenderTarget(target, face); R.clear(); R.render(S.solid, eye); R.render(S.glow, eye); R.render(S.clear, eye); }
const FACES = [[[0, 0, -1], [0, -1, 0], [1, 0, 0]], [[0, 0, 1], [0, -1, 0], [-1, 0, 0]], [[1, 0, 0], [0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, -1], [0, -1, 0]], [[1, 0, 0], [0, -1, 0], [0, 0, 1]], [[-1, 0, 0], [0, -1, 0], [0, 0, -1]]];
const side = (t, k, p) => { const [x, y, z] = FACES[k]; look(p, x, y, z, 1, 1); draw(t, k); };

// ------------------------------------------------------------------ the evening
const st = { t: 0, slept: false, seated: null, sat: 0, lids: 0, box: 0, tape: 0, played: false, left: false, tv: 0, tubes: [1, 1, 1], want: [1, 1, 1], still: null, visitor: false }, shown = t => t.hidden ? false : t.when === 'before' ? !st.slept : t.when === 'after' ? st.slept : t.when === 'behind you' ? false : true;
let sound = null, walking = false, last = 0, frame = 0, bright = .1, expo = 2, stride = 0, note = 0;
const show = (s, sec = 4) => { $('place').textContent = s; $('place').classList.add('on'); clearTimeout(note); note = setTimeout(() => $('place').classList.remove('on'), sec * 1000); };
const w = (() => { const hit = parse(hitBuf), tris = []; for (const q of hit.nodes) for (const p of hit.json.meshes[q.mesh].primitives) { const v = hit.read(p.attributes.POSITION), ix = hit.read(p.indices); for (const k of ix) tris.push(v[k * 3], v[k * 3 + 1], v[k * 3 + 2]); } return new Walker(new Ground(new Float32Array(tris), new Uint8Array(tris.length / 9))); })(), keys = new Set(), M4 = m => new T.Matrix4().fromArray(m);
const move = (t, d) => { t.at.value.copy(M4(t.home)); t.at.value.elements[12] += d[0]; t.at.value.elements[13] += d[1]; t.at.value.elements[14] += d[2]; };
function reset() { Object.assign(st, { slept: false, seated: null, sat: 0, lids: 0, box: 0, tape: 0, played: false, left: false, tv: 0, want: [1, 1, 1], visitor: false, hint: false, rung: false, hand: false, seated: null }); for (const t of Object.values(things)) { t.hidden = false; t.at.value.copy(M4(t.home)); } things.lid_off.hidden = true; things.folded.hidden = true; tape.v.pause(); glass.v.pause(); sound?.carol(false); w.fly = false; w.place(cfg.start.at, [0, 1, 0], cfg.start.look); }
function sleepNow() { st.slept = true; things.lid_off.hidden = true; things.folded.hidden = true; things.blanket.hidden = false; }
const near = (p, d) => len(sub(p, st.seated !== null ? cfg.seat.eye : w.eye)) < d;
function stand() { st.seated = null; w.place(cfg.seat.step_out, [0, 1, 0], [0, 0, -1]); if (st.slept) { things.blanket.hidden = true; things.folded.hidden = false; show('Something red stands by the fire', 5); } }
function use() {
  if (st.seated !== null) { if (st.lids < .05 || st.slept) stand(); return; }
  if (st.slept && st.box < 1 && near(cfg.reach.box, 2.4)) { st.box = 1; things.lid.hidden = true; things.lid_off.hidden = false; sound?.paper(); show('A tape: LEVEL 0, Dec. 24.  E: take it'); return; }
  if (st.slept && st.box === 1 && near(cfg.reach.box, 2.4)) { st.box = 2; things.tape.hidden = true; sound?.paper(); show('The recorder stands under the television'); return; }
  if (st.box === 2 && near(cfg.reach.recorder, 2.3)) { if (tape.v.paused) { st.tape = 1; st.left = false; tape.v.currentTime = 0; tape.v.muted = !(sound?.on ?? true); tape.v.play().catch(() => {}); sound?.clack(); } else { tape.v.pause(); st.tape = 0; } return; }
  if (near(add(cfg.seat.eye, [.37, -.5, 0]), 1.9)) { st.seated = st.t; st.sat = 0; w.look(cfg.seat.look); sound?.cloth(); show(st.slept ? 'E: stand up' : 'Stay for a while.  E: stand up', 5); }
}
addEventListener('keydown', e => { if (e.repeat) return; keys.add(e.code); const c = e.code; if (c === 'KeyE') use(); else if (c === 'KeyR') reset(); else if (c === 'KeyF') { w.fly = !w.fly; } else if (c === 'KeyL') { const on = st.want.some(v => v > .5); st.want = on ? [0, 0, 0] : [1, 1, 1]; st.hand = true; } else if (c === 'KeyM') { const on = sound?.toggle(); tape.v.muted = !on; } else if (/^Digit[1-4]$/.test(c)) { const k = +c[5]; reset(); if (k === 2) w.place([-.55, .02, 1.3], [0, 1, 0], [0, 0, -1]); if (k === 3) { w.place([-.55, .02, 1.3], [0, 1, 0], [0, 0, -1]); st.seated = st.t; w.look(cfg.seat.look); st.want = [0, 0, 0]; } if (k === 4) { sleepNow(); st.want = [0, 0, 0]; things.blanket.hidden = true; things.folded.hidden = false; w.place([-.5, .02, -3.2], [0, 1, 0], [0, 0, -1]); } } if (/^(Space|Arrow)/.test(c)) e.preventDefault(); });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
const canvas = R.domElement, lock = () => canvas.requestPointerLock?.()?.catch?.(() => {}); $('enter').onclick = () => { sound ||= new Sound(base + cfg.files.sound); sound.c.resume(); walking = true; document.body.classList.add('walking'); lock(); show('Follow the lights'); }; canvas.onclick = () => walking && lock();
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement) { walking = false; document.body.classList.remove('walking'); keys.clear(); } }); addEventListener('mousemove', e => { if (document.pointerLockElement) w.turnHead(e.movementX * .0021, e.movementY * .0021); });

const n1 = (t, s) => { const h = i => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); }, i = Math.floor(t), f = t - i; return h(i) + (h(i + 1) - h(i)) * f * f * (3 - 2 * f); };
function step(dt) {
  st.t += dt; const t = st.t, z = w.feet[2]; u.time.value = t; u.fireK.value = .82 + .22 * n1(t * 7, 1) + .14 * n1(t * 17, 2) - .10 * smooth(.3, 0, n1(t * 1.3, 3)); u.cordK.value = 1;
  // the rows of tubes go out behind somebody who follows the string; they come back, one after another, over somebody who goes home
  if (!st.hand) { if (!st.slept && z < 25) st.want = [z < 16 ? 0 : 1, z < 10 ? 0 : 1, z < 5.5 ? 0 : 1]; if (st.slept) st.want = st.played ? [z > 13 ? 1 : 0, z > 6 ? 1 : 0, z > 1.2 ? 1 : 0] : [0, 0, 0]; }
  st.want.forEach((v, i) => { const d = v - st.tubes[i]; if (Math.abs(d) > .5 && !st['f' + i]) { st['f' + i] = t; sound?.click(v); } const f = st['f' + i]; if (f) { const a = t - f; st.tubes[i] = a < .8 ? (n1(t * 19, 7 + i) > .5 ? 1 : .15) * (v > .5 ? 1 : .8) : v; if (a >= .8) st['f' + i] = 0; } });
  const dim = 1; u.tubes.value.set(st.tubes[0] * dim + .02, st.tubes[1] * dim + .02, st.tubes[2] * dim + .02);
  if (st.seated !== null) {
    st.sat += dt; if (!st.slept) { if (st.sat > 5 && glass.v.paused && !st.visitor) { glass.v.currentTime = 0; glass.v.play().catch(() => {}); st.visitor = true; } st.lids = Math.max(smooth(31, 34, st.sat), .8 * Math.max(0, 1 - Math.abs(st.sat - 27) / .5)); if (st.sat > 32 && !st.rung) { st.rung = true; sound?.bells(); } if (st.sat > 38) { sleepNow(); st.lids = 1; st.sat = 0; st.woke = t; st.rung = false; show('12:25', 4); } }
    else st.lids = 1 - smooth(1.5, 4, st.sat); w.centre = add(cfg.seat.eye, [0, 1, 0], -.74); w.velocity = [0, 0, 0];
  } else {
    st.lids = Math.max(0, st.lids - dt * 2); let want = { x: 0, z: 0, run: false, jump: false }; if (walking) want = { x: (keys.has('KeyD') || keys.has('ArrowRight')) - (keys.has('KeyA') || keys.has('ArrowLeft')), z: (keys.has('KeyW') || keys.has('ArrowUp')) - (keys.has('KeyS') || keys.has('ArrowDown')), run: keys.has('ShiftLeft') || keys.has('ShiftRight'), jump: keys.has('Space') };
    w.step(dt, [0, -1, 0], want); if (w.centre[1] < -3) reset(); const v = Math.hypot(w.velocity[0], w.velocity[2]); if (w.stood > 0 && v > .4) { stride += v * dt; if (stride > (v > 3 ? 1.25 : .72)) { stride = 0; sound?.step(); } }
    if (!st.slept && z < 2.4 && !st.hint && Math.abs(w.feet[0]) < 3) { st.hint = true; show('Somebody left the fire on.  E: sit down', 6); } if (st.slept && st.played && z > 7 && !st.left) { st.left = true; sound?.carol(true); show('Even here, someone remembered you.', 9); }
  }
  if (st.tape && tape.v.ended) { st.tape = 0; st.played = true; sound?.clack(); show('He went the way you came', 6); } st.tv += ((st.tape ? 1 : 0) - st.tv) * Math.min(1, dt * 7); const tm = Math.floor(tape.v.currentTime * 8); u.tvOn.value = st.tv * (.86 + .14 * n1(tm, 5)); u.backK.value = (!st.slept && !glass.v.paused ? .55 : 0) * (1 - st.tv);
  for (const t of Object.values(things)) { const on = shown(t); for (const m of t.meshes) m.visible = on; } if (things.digits_after) things.digits_after.meshes.forEach(m => m.visible = st.slept && t % 1 < .55); steam.forEach((m, i) => m.visible = !st.slept);
  const h = st.slept ? 12 + 25 / 60 : 23 + 52 / 60, turn = (q, a) => q.at.value.copy(M4(q.home)).multiply(new T.Matrix4().makeRotationZ(-a)); turn(things.hour, (h % 12) / 12 * 2 * Math.PI); turn(things.minute, (h % 1) * 2 * Math.PI);
  if (sound) { const p = st.seated !== null ? cfg.seat.eye : w.eye; sound.set(clamp(1.5 / (len(sub(p, cfg.reach.fire)) + .5), 0, 1), clamp((p[2] + 1) / 8, .15, 1), st.lids); if (st.tape) tape.v.volume = clamp(1.7 / (len(sub(p, cfg.television.centre)) + .6), .02, 1); }
}
function picture() {
  resize(); frame++; let c; const v = st.still; if (v) { const z = norm(v.look); c = { p: v.at, z, x: norm(cross(z, v.up)), fov: v.fov }; } else { const z = w.direction; c = { p: st.seated !== null ? cfg.seat.eye : w.eye, z, x: norm(cross(z, w.up)), fov: 74 }; } const y = cross(c.x, c.z), wide = innerWidth / innerHeight, tx = Math.tan(c.fov * Math.PI / 360) * (wide < 1.2 ? .75 : 1), ty = tx / wide;
  for (let k = 0; k < (frame < 14 ? 6 : 1); k++) { u.env.value = frame < 3 ? E.none.texture : E.now.texture; side(E.next, E.face, c.p); if (++E.face === 6) { E.face = 0; [E.now, E.next] = [E.next, E.now]; } } u.env.value = E.now.texture;
  look(c.p, c.x, y, c.z, tx, ty); draw(main, 0);
  let src = main.texture; down.forEach((t, i) => { const q = downM.uniforms; q.src.value = src; q.px.value.set(1 / (i ? down[i - 1].width : W), 1 / (i ? down[i - 1].height : H)); q.first.value = i ? 0 : 1; full(downM, t); src = t.texture; }); for (let i = 4; i >= 0; i--) { const q = upM.uniforms, a = i === 4 ? down[5] : up[i + 1]; q.src.value = a.texture; q.add.value = down[i].texture; q.px.value.set(1 / a.width, 1 / a.height); full(upM, up[i]); }
  if (frame % 12 === 1) { const t = down[5], b = new Uint16Array(t.width * t.height * 4); R.readRenderTargetPixelsAsync(t, 0, 0, t.width, t.height, b).then(() => { let s = 0; for (let i = 0; i < b.length; i += 4) s += Math.min(2, .3 * T.DataUtils.fromHalfFloat(b[i]) + .59 * T.DataUtils.fromHalfFloat(b[i + 1]) + .11 * T.DataUtils.fromHalfFloat(b[i + 2])); bright = s / (b.length / 4); }).catch(() => {}); }
  expo += (clamp(Math.pow(.17 / Math.max(bright, .002), .6), .9, 3.4) - expo) * (st.still ? .3 : .03); const q = postM.uniforms; q.src.value = main.texture; q.bl.value = up[0].texture; q.expo.value = expo * Math.pow(1 - st.lids, 1.5); q.frame.value = frame % 61; full(postM, null);
}
reset(); const view = cfg.views[query.get('view')]; if (query.get('after')) sleepNow(), things.blanket.hidden = true, things.folded.hidden = false; if (query.get('tubes')) { st.hand = true; st.want = st.tubes = query.get('tubes').split('').map(Number); } if (view) { st.still = view; document.body.classList.add('walking'); }
$('load').hidden = true; $('enter').hidden = false; $('enter').focus();
const stop = +query.get('frames') || Infinity; window.merry = { u, E, S, st, w, cfg, things, triangles, R, step, picture, reset, use, sleepNow, tape, glass, T, view: v => { st.still = v; }, fps: 0 }; let count = 0, since = performance.now();
R.setAnimationLoop(now => { const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; if (document.hidden || frame >= stop) return; step(dt); picture(); count++; if (frame >= stop) window.merry.done = true; if (now - since > 1000) { window.merry.fps = Math.round(count * 1000 / (now - since)); count = 0; since = now; } });
