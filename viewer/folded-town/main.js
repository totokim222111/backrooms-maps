// Walk through The Folded Town: an ordinary street, until you fold it. Reads the same files a game would. MIT, totokim222111
import * as T from 'three-film';
import { QUADV, TOWNV, TOWNF, SKYF, HALOF, ADDF, DOWNF, UPF, POSTF } from './shaders.js';
import { download as fetchFile } from '../sixth-floor/glb.js';
import { parse } from './glb.js';
import { Sound } from './sound.js';

const query = new URLSearchParams(location.search), $ = id => document.getElementById(id), low = query.get('q') === 'low', U = value => ({ value }), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); }, mix = (a, b, k) => a + (b - a) * k;
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), len = a => Math.hypot(...a), norm = a => { const l = len(a) || 1; return a.map(v => v / l); };
/** v turned by a (radians) about the unit axis u */
const spin = (v, u, a) => { const c = Math.cos(a), s = Math.sin(a), k = dot(u, v) * (1 - c), x = cross(u, v); return v.map((q, i) => q * c + x[i] * s + u[i] * k); };
let busy = 0; const waiting = [];                                                    // four files at a time, and ask again when a small server refuses
async function download(url, tell = () => {}) {
  if (busy > 3) await new Promise(r => waiting.push(r)); else busy++;
  try { for (let n = 0; ; n++) { let part = 0; try { return await fetchFile(url, k => { part += k; tell(k); }); } catch (e) { tell(-part); if (n > 4) throw e; await new Promise(r => setTimeout(r, 300 * 2 ** n)); } } }
  finally { waiting.length ? waiting.shift()() : busy--; }
}
const base = new URL('../../maps/folded-town/', import.meta.url).href, get = async f => (await fetch(base + f)).json(), cfg = await get('scene.json'), [F, walls] = await Promise.all([import(base + cfg.files.fold), get(cfg.files.walls)]); document.title = $('name').textContent = cfg.title; document.body.classList.add('town');
let got = 0; const tell = n => { got += n; $('bar').style.transform = `scaleX(${Math.min(1, got / cfg.bytes)})`; };
const R = new T.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }), gl = R.getContext(); R.autoClear = false; R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; document.body.prepend(R.domElement);

// materials as a table for the shaders, pictures as two stacks
const NAMES = Object.keys(cfg.materials), PICS = [...new Set(NAMES.map(n => cfg.materials[n].texture).filter(Boolean))], BUMPS = [...new Set(NAMES.map(n => cfg.materials[n].normal).filter(Boolean))], ROUGH = [...new Set(NAMES.map(n => cfg.materials[n].roughness).filter(Boolean))], KIND = { solid: 0, glass: 1, cutout: 2, shade: 3 }, SPECIAL = { road: 1, line: 1, clap: 2 };
const row = f => { const a = Array.from({ length: 64 }, () => new T.Vector4(-1, -1, 1, .04)); NAMES.forEach((n, i) => a[i].set(...f(cfg.materials[n], n))); return U(a); };
const ma = row(m => [m.texture ? PICS.indexOf(m.texture) : -1, m.normal ? BUMPS.indexOf(m.normal) : -1, m.rough, m.f0]), mb = row((m, n) => [m.mirror, m.metal, KIND[m.kind], m.roughness ? 10 + ROUGH.indexOf(m.roughness) : SPECIAL[n] || 0]), mc = row(m => [...m.emission, m.lamp ? 0 : 1]);
async function stack(list, size) {
  const t = new T.DataArrayTexture(null, size, size, list.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = low ? 2 : 8; t.generateMipmaps = true; t.source.dataReady = false; t.needsUpdate = true; R.initTexture(t);
  await Promise.all(list.map(async (n, i) => { const raw = await download(base + cfg.files.textures + n, tell), b = await createImageBitmap(new Blob([raw], { type: n.endsWith('png') ? 'image/png' : 'image/jpeg' }), { resizeWidth: size, resizeHeight: size, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    R.state.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(t).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, size, size, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); }));
  R.state.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(t).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); R.state.unbindTexture(); return t;
}

// ------------------------------------------------------------------ what is drawn: every piece is one shape, drawn once for every place where it lies
const half = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }, rt = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { ...half, ...o }), V3 = a => new T.Vector3(...a), L = cfg.light;
const u = { vp: U(new T.Matrix4()), cam: U(new T.Vector3()), time: U(0), ma, mb, mc, pics: U(null), bumps: U(null), roughs: U(null), tints: U(Array.from({ length: 8 }, (_, i) => V3(cfg.tints[i] || [1, 1, 1]))), mirror: U(null), res: U(new T.Vector2()), plane: U(new T.Vector4(0, 0, 1, 0)), mirrorOn: U(0), clipOn: U(0), power: U(1), far: U(1), sk0: U(V3(L.sky_top)), sk1: U(V3(L.sky_low)), sunD: U(V3(L.sun).normalize()), amb: U(new T.Vector3()), fill: U(new T.Vector3()), skyK: U(1), skA: U(1), fogk: U(.004), halk: U(1), lp: U(Array.from({ length: 24 }, () => new T.Vector4())), lc: U(Array.from({ length: 24 }, () => new T.Vector4())), ld: U(Array.from({ length: 24 }, () => new T.Vector3())), nl: U(0), X: U(new T.Vector3()), Y: U(new T.Vector3()), Z: U(new T.Vector3()) };
const raw = (vs, fs, o = {}, x = {}) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: { ...u, ...x }, side: T.DoubleSide, ...o });
const solidM = raw(TOWNV, TOWNF), paneM = raw(TOWNV, TOWNF, { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor }), S = { solid: new T.Scene(), clear: new T.Scene() }; for (const s of Object.values(S)) s.matrixWorldAutoUpdate = false;
/** all primitives of one mesh in one geometry; the number of the material goes into the free fourth byte of the colour */
function join(file, prims) {
  const J = file.json, P = prims.map(p => ({ ...p.attributes, i: p.indices, m: NAMES.indexOf(J.materials[p.material].name) })), g = new T.InstancedBufferGeometry(), A = { position: 'POSITION', normal: 'NORMAL', uv: 'TEXCOORD_0', color: 'COLOR_0', light: '_LIGHT', light2: '_LIGHT2' };
  for (const [name, key] of Object.entries(A)) { const Q = P.map(p => file.read(p[key])), n = Q.reduce((s, q) => s + q.array.length, 0), a = new Q[0].array.constructor(n); let o = 0; Q.forEach((q, k) => { a.set(q.array, o); if (name === 'color') for (let j = o + 3; j < o + q.array.length; j += 4) a[j] = P[k].m; o += q.array.length; }); g.setAttribute(name, new T.BufferAttribute(a, Q[0].size, Q[0].normalized)); }
  const I = P.map(p => file.read(p.i).array), ix = new Uint32Array(I.reduce((s, i) => s + i.length, 0)); let o = 0, b = 0; I.forEach((q, k) => { for (let j = 0; j < q.length; j++) ix[o + j] = q[j] + b; o += q.length; b += J.accessors[P[k].POSITION].count; }); g.setIndex(new T.BufferAttribute(ix, 1)); return g;
}
const MAXN = 16; class Shape {                                                       // one geometry (solid and glass) and the places where it is drawn now
  constructor(file, name, glass = true, most = MAXN) {
    this.most = most; this.n = 0; this.at = [0, 1, 2].map(() => new T.InstancedBufferAttribute(new Float32Array(most * 4), 4)); this.cold = new T.InstancedBufferAttribute(new Float32Array(most), 1); this.g = []; const J = file.json;
    for (const c of [false, true]) { const l = file.mesh(name).primitives.filter(p => (['glass', 'shade'].includes(cfg.materials[J.materials[p.material].name].kind)) === c); if (!l.length || (c && !glass)) continue; const g = join(file, l); this.at.forEach((a, i) => { a.setUsage(T.DynamicDrawUsage); g.setAttribute('a' + i, a); }); this.cold.setUsage(T.DynamicDrawUsage); g.setAttribute('a3x', this.cold); g.instanceCount = 0; const m = new T.Mesh(g, c ? paneM : solidM); m.frustumCulled = false; m.matrixAutoUpdate = m.matrixWorldAutoUpdate = false; m.visible = false; (c ? S.clear : S.solid).add(m); this.g.push(m); }
    this.triangles = this.g.reduce((s, m) => s + m.geometry.index.count / 3, 0);
  }
  clear() { this.n = 0; }
  put(m, cold) { if (this.n >= this.most) return; for (let r = 0; r < 3; r++) this.at[r].array.set(m[r], this.n * 4); this.cold.array[this.n++] = cold; }
  done() { for (const m of this.g) { m.geometry.instanceCount = this.n; m.visible = this.n > 0; } if (this.n) { for (const a of this.at) a.needsUpdate = true; this.cold.needsUpdate = true; } }
}
const near = {}, far = {}, extra = {}; let pics, bumps;
{ const [a, b, r, f, t] = await Promise.all([stack(PICS, low ? 512 : 1024), stack(BUMPS, low ? 256 : 1024), stack(ROUGH, low ? 256 : 512), download(base + cfg.files.far, tell), download(base + cfg.files.things, tell)]); u.pics.value = a; u.bumps.value = b; u.roughs.value = r; const q = parse(f), z = parse(t); for (const n of q.names) far[n] = new Shape(q, n, false); for (const n of z.names) extra[n] = new Shape(z, n, true, n.startsWith('sign') ? MAXN : 96); }
const nearFiles = Object.entries(cfg.files.pieces).map(async ([n, f]) => { near[n] = new Shape(parse(await download(base + f, tell)), n); }); if (!low) await Promise.all(nearFiles);

// ------------------------------------------------------------------ passes
const quad = new T.Mesh(new T.BufferGeometry()), flat = new T.Scene(), eye = new T.PerspectiveCamera(); quad.geometry.setAttribute('position', new T.BufferAttribute(new Float32Array(9), 3)); quad.geometry.setDrawRange(0, 3); quad.frustumCulled = false; flat.add(quad); eye.matrixWorldAutoUpdate = false;
const FQ = { depthTest: false, depthWrite: false }, skyM = raw(QUADV, SKYF, FQ), haloM = raw(QUADV, HALOF, FQ, { src: U(null) }), addM = raw(QUADV, ADDF, { ...FQ, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor }, { src: U(null) }), downM = raw(QUADV, DOWNF, FQ, { src: U(null), px: U(new T.Vector2()), first: U(0) }), upM = raw(QUADV, UPF, FQ, { src: U(null), add: U(null), px: U(new T.Vector2()), k: U(.55) }), postM = raw(QUADV, POSTF, FQ, { src: U(null), bl: U(null), expo: U(1), frame: U(0), grain: U(.03) }), full = (m, t) => { quad.material = m; R.setRenderTarget(t); R.render(flat, eye); };
let W = 0, H = 0, main, halo, glassy, down = [], up = [];
function resize() {
  const d = Math.min(devicePixelRatio, low ? 1 : 1.5), w = Math.max(2, Math.round(innerWidth * d)), h = Math.max(2, Math.round(innerHeight * d)); if (w === W && h === H) return; W = w; H = h; R.setPixelRatio(1); R.setSize(w, h, false); R.domElement.style.width = '100%'; R.domElement.style.height = '100%'; for (const t of [main, halo, glassy, ...down, ...up]) t?.dispose();
  main = rt(w, h, { depthBuffer: true, samples: low ? 0 : 4 }); halo = rt(w >> 1, h >> 1); glassy = rt(w >> 1, h >> 1, { depthBuffer: true, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); const S_ = i => [Math.max(2, w >> i + 1), Math.max(2, h >> i + 1)]; down = [0, 1, 2, 3, 4, 5].map(i => rt(...S_(i))); up = [0, 1, 2, 3, 4].map(i => rt(...S_(i)));
}
const NEAR = .05, FAR = 420, VW = new T.Matrix4(), PJ = new T.Matrix4(); let planes = [];
function look(c, tx, ty) { const { p, x, y, z } = c; VW.set(x[0], x[1], x[2], -dot(x, p), y[0], y[1], y[2], -dot(y, p), -z[0], -z[1], -z[2], dot(z, p), 0, 0, 0, 1); PJ.set(1 / tx, 0, 0, 0, 0, 1 / ty, 0, 0, 0, 0, -(FAR + NEAR) / (FAR - NEAR), -2 * FAR * NEAR / (FAR - NEAR), 0, 0, -1, 0); u.vp.value.multiplyMatrices(PJ, VW); u.cam.value.set(...p); u.X.value.set(...x).multiplyScalar(tx); u.Y.value.set(...y).multiplyScalar(ty); u.Z.value.set(...z); planes = [[add(z.map(v => v * tx), x, 1), 0], [add(z.map(v => v * tx), x, -1), 0], [add(z.map(v => v * ty), y, 1), 0], [add(z.map(v => v * ty), y, -1), 0]].map(([n]) => [n, dot(n, p)]); }

// ------------------------------------------------------------------ the town now
const START = cfg.start, st = { t: 0, f: 0, want: 0, by: false, hint: 0, still: null, dark: 1, wantDark: 1, zoom: 0, seen: new Set() }, w = { place: 'left', x: 0, y: 0, dir: [0, 1], pitch: 0, h: 0, v: [0, 0], walked: 0 };
let now = null; function town() { const a = F.angles(st.f); if (st.tilt) a.a1 = Math.max(a.a1, st.tilt); const s = F.sheets(a), leg = F.PLACES[w.place].leg; now = { a, s, leg, m: F.matrixOf(w.place, a, s), list: F.pieces(a, leg, s), signs: F.signs(a, s) }; now.out = F.exits(w.place, a, s); }
const lampsOf = cfg.lamps, BOX = cfg.boxes, corners = b => [0, 1, 2, 3, 4, 5, 6, 7].map(i => [b[i & 1 ? 3 : 0], b[i & 2 ? 4 : 1], b[i & 4 ? 5 : 2]]);
// ---- what stands in the streets: parked things, the red car, and somebody with an umbrella whose back is always turned to you
const D2 = Math.PI / 180, RZ = a => { const c = Math.cos(a * D2), s = Math.sin(a * D2); return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0]]; }, FARCAR = 34, CARD = cfg.red_car.drive, red = { s: CARD.start, t: 0, v: CARD.speed, m: null, light: 0 }, men = cfg.people.map(q => ({ ...q, m: null }));
const placeAt = (q, turn = q.turn) => F.mul(F.mul(F.matrixOf(q.place, now.a, now.s), F.move(...q.at)), RZ(turn));
/** the way of the red car: down the street, right at the crossing, up the standing street, over the sky. s in metres */
function drive(dt) {
  if (now.leg > 1) { red.m = null; return; } const r = 3.2, y1 = CARD.corner - r, end = y1 + 3.6 + 88, me = F.apply(now.m, [w.x, w.y, 0]); if (red.m) { const a = F.turn(red.m, [0, -1, 0]), d = add(me, [0, 1, 2].map(i => red.m[i][3]), -1), f = dot(d, a), side = Math.sqrt(Math.max(0, dot(d, d) - f * f)); red.v += clamp((f > 0 && f < 11 && side < 1.7 ? 0 : CARD.speed) - red.v, -9 * dt, 3 * dt); }
  if (red.s < end) red.s += red.v * dt; else { red.t += dt; if (red.t > CARD.every) { red.t = 0; red.s = CARD.start; red.v = CARD.speed; } red.m = null; return; }
  const { left, right, roof } = now.s, s = red.s; let m; if (s < y1) m = F.mul(F.mul(left, F.move(CARD.x, s)), RZ(180)); else if (s < y1 + 3.6) { const k = (s - y1) / 3.6; m = F.mul(F.mul(left, F.move(CARD.x * (1 - k * k), y1 + r * Math.sin(k * Math.PI / 2))), RZ(180 - 90 * k)); } else { const q = s - y1 - 3.6; m = F.mul(F.mul(q < 48 ? right : roof, F.move(q < 48 ? q : q - 48, CARD.corner)), RZ(90)); } red.m = m; red.light = clamp((s - CARD.start) / 14, 0, 1) * clamp((end - s) / 14, 0, 1);
}
function people(dt = 1) { const v = view(); for (const q of men) { const far_ = F.PLACES[q.place].leg - now.leg; if (far_ < -1 || far_ > 2) { q.m = null; continue; } const m = q.m = placeAt(q), d = [0, 1, 2].map(i => v.p[i] - m[i][3]), l = len(d); if (l > 60) continue; const b = F.back(F.matrixOf(q.place, now.a, now.s), d); if (Math.hypot(b[0], b[1]) < .5) continue; const e = ((Math.atan2(b[1], b[0]) / D2 - 90 - q.turn) % 360 + 540) % 360 - 180, seen = dot(d, v.z) < -.55 * l; q.turn += seen ? clamp(e, -75 * dt, 75 * dt) : e; } }      // the front is -y: nobody ever sees the face
const still = () => now.leg > 1 ? placeAt(cfg.red_car.stand) : null;
function props(p, mirrored) {
  let shown = 0; const seen = (m, r) => { const q = [m[0][3], m[1][3], m[2][3]]; return planes.some(([n, d]) => dot(n, q) < d - r) ? 1e9 : Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]); };
  const put = (what, m, tint = 0) => { const car = what.startsWith('car'), d = seen(m, car ? 3.2 : 1.7); if (d > (car ? 120 : 60)) return; const full = !car || (d < FARCAR && !mirrored), s = extra[(full ? 'prop_' : 'far_') + what]; s.put(m, -1 - tint); shown += s.triangles; if (!mirrored && d < 60) extra['shade_' + what].put(m, 0); };
  for (const [name, m] of now.list) for (const q of cfg.parked[name] || []) put(q.what, F.mul(m, q.matrix), q.tint); for (const m of [red.m, still()]) if (m) put('car_red', m); for (const q of men) if (q.m) put('umbrella', q.m); return shown;
}
/** its lamps: two in front, two dull red ones at the back */
function carLamps(p, z, O) { for (const [m, on] of [[red.m, red.light], [still(), .5]]) if (m && on > .02) for (const x of [-.6, .6]) for (const y of [-1.98, 1.98]) { const q = F.apply(m, [x, y, .6]), d = Math.hypot(...add(q, p, -1)); if (d < 95) O.push([d * .4, q, y < 0 ? [0, 0, 0, 2, 52 * on, 44 * on, 31 * on] : [0, 0, 0, 0, .9 * on, .02 * on, .01 * on], m, 0, norm(F.turn(m, [0, y < 0 ? -1 : 1, -.06]))]); } }
/** fills the shapes with the places that are in view; mirrored: only the light versions */
function fill(p, mirrored) {
  for (const t of [near, far, extra]) for (const s of Object.values(t)) s.clear(); let shown = 0;
  for (const [name, m, cold] of now.list) { const C = corners(BOX[name]).map(c => F.apply(m, c)); if (planes.some(([n, d]) => C.every(c => dot(n, c) < d))) continue; const lo = [0, 1, 2].map(i => Math.min(...C.map(c => c[i]))), hi = [0, 1, 2].map(i => Math.max(...C.map(c => c[i]))), away = Math.hypot(...[0, 1, 2].map(i => Math.max(lo[i] - p[i], 0, p[i] - hi[i]))); const s = !mirrored && away < 26 && near[name] ? near[name] : far[name]; s.put(m, cold); shown += s.triangles; }
  for (const [k, m] of now.signs) { const s = extra['sign_' + k]; if (s && Math.hypot(m[0][3] - p[0], m[1][3] - p[1], m[2][3] - p[2]) < 90) s.put(m, -1); }
  shown += props(p, mirrored); for (const t of [near, far, extra]) for (const s of Object.values(t)) s.done(); return shown;
}
function lamps(p, z) {
  const O = []; for (const [name, m, cold] of now.list) for (const l of lampsOf[name] || []) { const q = F.apply(m, l), d = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]); if (d > 95) continue; const e = add(q, p, -1); O.push([d * (dot(e, z) < -6 ? 3 : 1) / (l[3] ? .45 : 1), q, l, m, cold]); }
  carLamps(p, z, O); O.sort((a, b) => a[0] - b[0]); const n = u.nl.value = Math.min(24, O.length); for (let i = 0; i < n; i++) { const [, q, l, m, c, aim] = O[i], d = Math.hypot(...add(q, p, -1)), k = st.dark * clamp((95 - d) / 25, 0, 1); u.lp.value[i].set(...q, (l[3] ? 34 : 13) ** 2); u.lc.value[i].set(l[4] * k * (c ? .5 : 1), l[5] * k * (c ? 1.32 : 1), l[6] * k * (c ? 4 : 1), l[3]); u.ld.value[i].set(...(aim || F.turn(m, [0, 0, -1]))); }
}

// ------------------------------------------------------------------ walking on the sheet
const RAD = .27, EYE = 1.62, NEARBY = 2.6;
const spots = () => F.onPlace(w.place, [w.x, w.y], now.list, now.s);
/** keeps the body out of the walls; every wall is a rectangle on its own piece */
function push() {
  let floor = 0;
  for (const q of spots()) { const W_ = walls[q.name]; if (!W_) continue; let { x, y } = q, moved = false; const x0 = x, y0 = y;
    for (let n = 0; n < 2; n++) for (const [a, b, c, d] of W_.walls) { if (x < a - RAD || x > c + RAD || y < b - RAD || y > d + RAD) continue; const nx = clamp(x, a, c), ny = clamp(y, b, d); let ex = x - nx, ey = y - ny, l = Math.hypot(ex, ey); if (l >= RAD) continue; if (l > 1e-5) { x += ex / l * (RAD - l); y += ey / l * (RAD - l); } else { const k = [x - a, c - x, y - b, d - y], m = Math.min(...k), i = k.indexOf(m); if (i === 0) x = a - RAD; else if (i === 1) x = c + RAD; else if (i === 2) y = b - RAD; else y = d + RAD; } moved = true; }
    for (const [a, b, c, d, h] of W_.floors) if (x > a && x < c && y > b && y < d) floor = Math.max(floor, h);
    if (moved) { const o = F.onPlace(w.place, [w.x + .01, w.y], now.list, now.s).find(k => k.name === q.name && Math.hypot(k.x - x0, k.y - y0) < .1), v = F.onPlace(w.place, [w.x, w.y + .01], now.list, now.s).find(k => k.name === q.name && Math.hypot(k.x - x0, k.y - y0) < .1); if (o && v) { const ux = [(o.x - x0) * 100, (o.y - y0) * 100], uy = [(v.x - x0) * 100, (v.y - y0) * 100], dx = x - x0, dy = y - y0; w.x += dx * ux[0] + dy * ux[1]; w.y += dx * uy[0] + dy * uy[1]; } } }
  for (const [a, b, c, d] of F.behind(w.place, now.a)) { if (w.x < a - RAD || w.x > c + RAD || w.y < b - RAD || w.y > d + RAD) continue; const k = [w.x - a + RAD, c - w.x + RAD, w.y - b + RAD, d - w.y + RAD], m = Math.min(...k), i = k.indexOf(m); if (m > 1.5) continue; if (i === 0) w.x -= m; else if (i === 1) w.x += m; else if (i === 2) w.y -= m; else w.y += m; }
  return floor;
}
/** over an edge: the point and the way one looks are carried to the next sheet */
function cross_() {
  const B = F.PLACES[w.place].box, p = [w.x, w.y];
  for (const e of now.out) { const o = p[1 - e.side]; if ((p[e.side] - e.at) * e.out <= 0 || o < e.range[0] || o > e.range[1]) continue; const q = e.carry(p), r = e.carry([p[0] + w.dir[0], p[1] + w.dir[1]]), v = e.carry([p[0] + w.v[0], p[1] + w.v[1]]); w.place = e.to; w.dir = [r[0] - q[0], r[1] - q[1]]; w.v = [v[0] - q[0], v[1] - q[1]]; w.x = q[0]; w.y = q[1]; now.m = F.matrixOf(w.place, now.a, now.s); now.out = F.exits(w.place, now.a, now.s); now.leg = F.PLACES[w.place].leg; now.list = F.pieces(now.a, now.leg, now.s); arrive(); return; }
  w.x = clamp(w.x, B[0], B[2]); w.y = clamp(w.y, B[1], B[3]);
}
/** eye and view: near a crease the body leans over, half on this side, half on the other */
function view() {
  const m = now.m, foot = F.apply(m, [w.x, w.y, 0]); let n = norm(F.turn(m, [0, 0, 1])), f = norm(F.turn(m, [w.dir[0], w.dir[1], 0])), r = norm(cross(f, n));
  const p = [w.x, w.y]; for (const e of now.out) { const o = p[1 - e.side]; const off = Math.max(e.range[0] - o, o - e.range[1], 0); if (off > 1.6) continue; const d = Math.max(0, (e.at - p[e.side]) * e.out); if (d >= NEARBY) continue; const n2 = norm(F.turn(F.matrixOf(e.to, now.a, now.s), [0, 0, 1])), ax = cross(norm(F.turn(m, [0, 0, 1])), n2), l = len(ax), an = Math.atan2(l, dot(norm(F.turn(m, [0, 0, 1])), n2)); if (l < 1e-4) continue; const k = an * .5 * (1 - Math.sin(d / NEARBY * Math.PI / 2)) * (1 - smooth(0, 1.6, off)), a = ax.map(v => v / l); n = spin(n, a, k); f = spin(f, a, k); r = spin(r, a, k); }
  const c = Math.cos(w.pitch), s = Math.sin(w.pitch); return { p: add(foot, n, w.h + EYE + (w.bob || 0)), x: r, y: norm(add(n.map(v => v * c), f, -s)), z: norm(add(f.map(v => v * c), n, s)), fov: 76 };
}

// ------------------------------------------------------------------ what happens
let sound = null, walking = false, last = 0, frame = 0, stride = 0, note = 0; const keys = new Set(), show = (s, sec = 4) => { $('place').textContent = s; $('place').classList.add('on'); clearTimeout(note); note = setTimeout(() => $('place').classList.remove('on'), sec * 1000); };
function reset(f = 0) { Object.assign(st, { f, want: f, by: false, dark: 1, wantDark: 1, zoom: 0 }); st.seen.clear(); Object.assign(w, { place: START.place, x: START.at[0], y: START.at[1], dir: norm([...START.dir, 0]).slice(0, 2), pitch: START.pitch * Math.PI / 180, v: [0, 0] }); town(); }
function fold(d) { const leg = now.leg; if (leg > 1) { show('Too deep. The folds behind you hold.'); return; } const to = clamp(Math.round(st.want + d), 0, 4); if (to === st.want) { show(d > 0 ? 'The folds at 5th, 6th and 7th St were here before you' : 'An ordinary street'); return; } st.want = to; st.by = true; sound?.fold(d); show(d > 0 ? `${F.STREETS[to - 1]}: folded` : `${F.STREETS[to]}: open`); }
function unfoldAll() { if (st.f < .5) { show('Nothing is folded'); return; } st.zoom = .001; st.wantDark = 1; sound?.open(); }
function arrive() { const k = w.place; if (k === 'leg4' || st.seen.has(k)) return; st.seen.add(k); const s = { right: 'This is the street now', roof: 'The town hangs under you', leg1: '4th St', leg2: '5th St. Somebody lives on the crease', leg3: '6th St', over1: 'You walk on the ceiling' }[k]; if (s) show(s); }
function dig(k) { reset(k > 1 ? 4 : 0); const v = cfg.starts[k]; if (!v) return; Object.assign(w, { place: v.place, x: v.at[0], y: v.at[1], dir: norm([...v.dir, 0]).slice(0, 2), pitch: 0 }); st.by = true; town(); }
addEventListener('keydown', e => { if (e.repeat) return; keys.add(e.code); const c = e.code; if (c === 'KeyF') fold(1); else if (c === 'KeyG') fold(-1); else if (c === 'KeyU') unfoldAll(); else if (c === 'KeyR') reset(); else if (c === 'KeyM') sound?.toggle(); else if (c === 'KeyL') { st.wantDark = st.wantDark > .5 ? 0 : 1; sound?.click(); } else if (/^Digit[1-7]$/.test(c)) dig(+c[5]); if (/^(Space|Arrow)/.test(c)) e.preventDefault(); });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
const canvas = R.domElement, lock = () => canvas.requestPointerLock?.()?.catch?.(() => {}); $('enter').onclick = () => { sound ||= new Sound(base + cfg.files.sound); sound.c.resume(); walking = true; document.body.classList.add('walking'); lock(); show('1st St. The dashed line is where it folds.  F: fold', 6); }; canvas.onclick = () => walking && lock();
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement) { walking = false; document.body.classList.remove('walking'); keys.clear(); } }); const head = (dx, dy) => { const m = now.m, n = F.turn(m, [0, 0, 1]), q = F.back(m, spin(F.turn(m, [w.dir[0], w.dir[1], 0]), norm(n), -dx)), l = Math.hypot(q[0], q[1]) || 1; w.dir = [q[0] / l, q[1] / l]; w.pitch = clamp(w.pitch - dy, -1.45, 1.45); }; addEventListener('mousemove', e => { if (document.pointerLockElement) head(e.movementX * .0021, e.movementY * .0021); });

function step(dt, want) {
  st.t += dt; u.time.value = st.t; const rate = st.zoom ? .55 : .115;
  if (st.zoom) { st.zoom += dt; if (st.zoom > 1.1 && st.zoom - dt <= 1.1) { const f = st.f; reset(f); st.zoom = 1.101; st.want = 0; } if (st.zoom > 1.1 && st.f < .01) { st.zoom = 0; st.by = false; show('1st St'); } } else if (!st.by && now.leg === 0 && w.place === 'left') for (const [k, y] of cfg.by_itself) if (w.y > y && st.want < k) { st.want = k; sound?.fold(1); show(`${F.STREETS[k - 1]}`); }
  if (st.f !== st.want) { const d = Math.sign(st.want - st.f) * dt * rate; st.f = Math.abs(st.want - st.f) <= Math.abs(d) ? st.want : st.f + d; } st.dark += (st.wantDark - st.dark) * Math.min(1, dt * 9); u.power.value = st.dark; town(); drive(dt); people(dt);
  if (!want) { want = { x: 0, y: 0, run: false }; if (walking) want = { x: (keys.has('KeyD') || keys.has('ArrowRight')) - (keys.has('KeyA') || keys.has('ArrowLeft')), y: (keys.has('KeyW') || keys.has('ArrowUp')) - (keys.has('KeyS') || keys.has('ArrowDown')), run: keys.has('ShiftLeft') || keys.has('ShiftRight') }; }
  // right on the sheet: seen from above its paper, whichever way the paper lies
  const n = F.turn(now.m, [0, 0, 1]), r3 = F.back(now.m, cross(F.turn(now.m, [w.dir[0], w.dir[1], 0]), n)), l = Math.hypot(want.x, want.y) || 1, sp = want.run ? 5.2 : 2.1, gx = (w.dir[0] * want.y + r3[0] * want.x) / l * sp, gy = (w.dir[1] * want.y + r3[1] * want.x) / l * sp, k = Math.min(1, dt * 10); w.v[0] += (gx - w.v[0]) * k; w.v[1] += (gy - w.v[1]) * k;
  const go = Math.hypot(...w.v) * dt, parts = Math.max(1, Math.ceil(go / .1)); let floor = 0; for (let i = 0; i < parts; i++) { w.x += w.v[0] * dt / parts; w.y += w.v[1] * dt / parts; floor = push(); cross_(); } w.h += (floor - w.h) * Math.min(1, dt * 12);
  w.walked += go; if (go > 0) { stride += go; if (stride > (want.run ? 1.5 : .74)) { stride = 0; sound?.step(now.leg > 3 ? 1 : 0); } } w.bob = .012 * Math.sin(w.walked * 2 * Math.PI / 1.45) * Math.min(1, Math.hypot(...w.v));
  // the end: a pattern on the wall, seen from close
  if (w.place === 'leg4') { if (w.y > 40 && !st.seen.has('l0')) { st.seen.add('l0'); show('Level 0. The dashed line goes on under the carpet', 5); } if (w.y > 70.5 && Math.abs(w.x) < 3 && !st.seen.has('paper')) { st.seen.add('paper'); show('Look closely at the wallpaper.  U: open every fold', 9); } }
  if (sound) { const c = closed(); sound.set(1 - .9 * c - (now.leg > 2 ? .1 : 0), now.leg === 4 ? 1 : now.leg === 3 ? .4 : 0, st.dark); }
}
const closed = () => clamp((st.f - 2) / 1.7, 0, 1);
function exposure() { const c = smooth(0, 1, closed()), y = w.y, k = { left: 0, right: 0, roof: 0, far: 0, leg1: 1, over1: 1, leg2: 2, over2: 2, leg3: 3, over3: 3, leg4: 4 }[w.place], in_ = (a, b, v) => clamp((v - a) / (b - a), 0, 1); return 1.9 * [() => mix(1.7, 2.9, c), () => mix(2.8, 1.5, in_(128, 134, y)), () => mix(1.5, 2.5, in_(5, 12, y)) - .5 * in_(66, 74, y), () => mix(1.6, 1.9, in_(6, 36, y)), () => mix(2, 1.45, in_(14, 44, y))][k](); }
let expo = 3;
function picture() {
  resize(); frame++; const c = view(), wide = W / H, tx = Math.tan(c.fov * Math.PI / 360) * (wide < 1.2 ? .75 : 1), ty = tx / wide, k = smooth(0, 1, closed()), dark = st.dark; Object.assign(window.town || {}, { c });
  u.skyK.value = 2.2 * (1 - .97 * smooth(0, 1, clamp((st.f - 2.3) / 1.6, 0, 1))); u.skA.value = 1 - k; u.amb.value.set(.020, .019, .021).multiplyScalar(k * dark); u.fill.value.set(.044, .054, .070).multiplyScalar(k * (.1 + .9 * dark)); u.halk.value = 1 - .45 * k; const fy = { 0: .0068, 1: .0085, 2: .011, 3: .010, 4: .0055 }[now.leg] * .55; u.fogk.value += (fy - u.fogk.value) * (frame < 3 || st.still ? 1 : .03); expo += (exposure() - expo) * (frame < 3 || st.still ? 1 : .03);
  lamps(c.p, c.z); const n = norm(F.turn(now.m, [0, 0, 1])), h = dot(n, F.apply(now.m, [0, 0, 0])); u.plane.value.set(...n, h); u.res.value.set(W, H);
  // the wet road: the town once more, from under it, at half the size
  const flip = v => add(v, n, -2 * dot(v, n)), m = { p: add(c.p, n, -2 * (dot(c.p, n) - h)), x: flip(c.x), y: flip(c.y), z: flip(c.z) }; look(m, tx, ty); fill(c.p, true); u.mirrorOn.value = 0; u.clipOn.value = 1; u.res.value.set(W >> 1, H >> 1); full(skyM, glassy); R.clearDepth(); R.render(S.solid, eye); u.clipOn.value = 0; const gt = glassy.texture; R.setRenderTarget(null);
  look(c, tx, ty); const shown = fill(c.p, false); u.res.value.set(W, H); u.mirror.value = gt; u.mirrorOn.value = 1; full(skyM, main); R.clearDepth(); R.render(S.solid, eye); R.render(S.clear, eye); u.mirror.value = null;
  haloM.uniforms.src.value = main.texture; full(haloM, halo); addM.uniforms.src.value = halo.texture; full(addM, main);
  let src = main.texture; down.forEach((t, i) => { const q = downM.uniforms; q.src.value = src; q.px.value.set(1 / (i ? down[i - 1].width : W), 1 / (i ? down[i - 1].height : H)); q.first.value = i ? 0 : 1; full(downM, t); src = t.texture; }); for (let i = 4; i >= 0; i--) { const q = upM.uniforms, a = i === 4 ? down[5] : up[i + 1]; q.src.value = a.texture; q.add.value = down[i].texture; q.px.value.set(1 / a.width, 1 / a.height); full(upM, up[i]); }
  const q = postM.uniforms, z = st.zoom ? (st.zoom < 1.1 ? 1 - smooth(.3, 1.05, st.zoom) : smooth(1.1, 1.7, st.zoom)) : 1; q.src.value = main.texture; q.bl.value = up[0].texture; q.expo.value = expo * z; q.frame.value = frame % 61; full(postM, null); window.town.shown = shown;
}
const vw = cfg.views[query.get('view')]; window.town = { u, st, w, cfg, F, R, S, near, far, extra, step, picture, reset, fold, unfoldAll, dig, head, view, get now() { return now; }, fps: 0 };
reset(+(query.get('folds') || 0)); if (vw) { st.f = st.want = vw.folds; st.by = true; st.tilt = vw.tilt || 0; Object.assign(w, { place: vw.place, x: vw.at[0], y: vw.at[1], dir: norm([...vw.dir, 0]).slice(0, 2), pitch: vw.pitch * Math.PI / 180 }); st.still = vw; w.h = vw.h || 0; town(); red.s = vw.red ?? CARD.start; drive(.01); people(); document.body.classList.add('walking'); }
$('load').hidden = true; $('enter').hidden = false; $('enter').focus();
const stop = +query.get('frames') || Infinity; let count = 0, since = performance.now();
R.setAnimationLoop(t => { const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (document.hidden || frame >= stop) return; if (!st.still) step(dt); picture(); count++; if (frame >= stop) window.town.done = true; if (t - since > 1000) { window.town.fps = Math.round(count * 1000 / (t - since)); count = 0; since = t; } });
