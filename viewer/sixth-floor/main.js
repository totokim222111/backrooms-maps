// Walk through The Sixth Floor: a city on the inside of a cube. Reads the same files a game would: the GLB, the collision GLB, the light grids, gravity.js and scene.json.
// The picture is made with the film's shaders. A few samples per pixel and frame, blended over time.
import * as T from 'three-film';
import { GEOV, GEOF, SHADOWF, WATERF, PANEF, POOLV, POOLF, Q, P } from './shaders.js';
import { download, parse } from './glb.js';
import { Ground, Walker, add, sub, dot, cross, norm, len, turn } from './body.js';

const query = new URLSearchParams(location.search), $ = id => document.getElementById(id), low = query.get('q') === 'low';
const name = (query.get('map') || 'sixth-floor').replace(/[^\w-]/g, ''), base = new URL(`../../maps/${name}/`, import.meta.url).href, cfg = await (await fetch(base + 'scene.json')).json(), G = await import(base + cfg.gravity.module);
document.title = cfg.title; $('name').textContent = cfg.title; document.body.classList.add('cube');
const SUN = cfg.light.sun.towards, NEAR = .05, U = v => ({ value: v }), v4 = a => new T.Vector4(...a);

// ------------------------------------------------------------------ renderer
const R = new T.WebGLRenderer({ antialias: false, powerPreference: 'high-performance', reversedDepthBuffer: true }), gl = R.getContext(); R.autoClear = false; R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; document.body.prepend(R.domElement);
if (!R.state.buffers.depth.getReversed()) throw Error('This map needs the WebGL extension EXT_clip_control (current Chrome, Edge or Safari).');
const cam = new T.PerspectiveCamera(); cam.matrixWorldAutoUpdate = false; const scene = () => { const s = new T.Scene(); s.matrixWorldAutoUpdate = false; return s; }, S = { main: scene(), env: scene(), shadow: scene(), pane: scene(), pool: scene() };
const raw = (vs, fs, uniforms, o = {}) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms, ...o }), CLEAR = { transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor };
function mesh(sc, geo, mat, order = 2) { const m = new T.Mesh(geo, mat); m.frustumCulled = false; m.matrixAutoUpdate = m.matrixWorldAutoUpdate = false; m.renderOrder = order; geo.boundingSphere ??= new T.Sphere(new T.Vector3(), 1e3); sc.add(m); return m; }
const rt = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, ...o });
const deep = (w, h, o = {}) => { const d = new T.DepthTexture(w, h, T.FloatType); d.minFilter = d.magFilter = T.NearestFilter; return rt(w, h, { depthBuffer: true, depthTexture: d, ...o }); };

// ------------------------------------------------------------------ files
const total = 72e6; let got = 0; const tell = n => { got += n; $('bar').style.transform = `scaleX(${Math.min(1, got / total)})`; };
const [mapBuf, hitBuf, ...volBuf] = await Promise.all([download(base + cfg.files.map, tell), download(base + cfg.files.collision, tell), ...cfg.light.volumes.map(v => download(base + v.file, tell))]);
const map = parse(mapBuf), J = map.json;

// pictures: three stacks, one layer per material. the film's order: grass is layer 4 and leaves are layer 7 in the shaders
const LAYERS = ['render', 'concrete', 'asphalt', 'paving', 'grass', 'bark', 'rooftile', 'leaf', 'wallpaper', 'carpet', 'ctile', 'drywall', 'wood', 'ply', 'steel', 'terrazzo', 'walnut', 'velour', 'plain', 'ribbed', 'roof', 'cloth'], SIZE = low ? 512 : 1024;
async function stack(kind, flat, srgb) {
  const t = new T.DataArrayTexture(null, SIZE, SIZE, LAYERS.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = low ? 2 : 8; t.generateMipmaps = true; t.source.dataReady = false; t.needsUpdate = true; R.initTexture(t);
  const cv = new OffscreenCanvas(SIZE, SIZE).getContext('2d'), put = (i, src) => { R.state.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(t).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, SIZE, SIZE, 1, gl.RGBA, gl.UNSIGNED_BYTE, src); };
  cv.fillStyle = flat; cv.fillRect(0, 0, SIZE, SIZE); const one = cv.canvas.transferToImageBitmap();
  for (const [i, n] of LAYERS.entries()) { const k = J.images.findIndex(m => m.name === `${n}_${kind}`); let b = k < 0 ? one : await map.bitmap(k); if (b.width !== SIZE) b = await createImageBitmap(b, { resizeWidth: SIZE, resizeHeight: SIZE, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); put(i, b); if (b !== one) b.close(); }
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY); R.state.unbindTexture(); return t;                        // not R.resetState(): that would forget the reversed depth buffer
}
const tex = []; for (const a of [['color', '#f7f7f7', true], ['normal', '#8080ff', false], ['orm', '#ff8000', false]]) tex.push(await stack(...a));

// baked light
const volumes = cfg.light.volumes.map((v, i) => { const [x, y, z] = v.size, t = new T.Data3DTexture(new Uint16Array(volBuf[i]), x, y, z * 7); t.format = T.RGBAFormat; t.type = T.HalfFloatType; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; });

// the sun's own view: everything it reaches comes through the big window
const ortho = (r, u, d, x0, x1, y0, y1, d0, d1) => [r[0] / (x1 - x0), u[0] / (y1 - y0), d[0] / (d1 - d0), 0, r[1] / (x1 - x0), u[1] / (y1 - y0), d[1] / (d1 - d0), 0, r[2] / (x1 - x0), u[2] / (y1 - y0), d[2] / (d1 - d0), 0, -x0 / (x1 - x0), -y0 / (y1 - y0), -d0 / (d1 - d0), 1], CLIP = [2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 1, 0, -1, -1, 0, 1];
const mul = (a, b) => { const o = new Float64Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
const sun = (() => { const w = cfg.light.window, r = norm(cross([0, 1, 0], SUN)), u = cross(SUN, r), c = []; for (const x of [w.x[0] - 2, w.x[1] + 2]) for (const y of [w.y[0] - 2, w.y[1] + 2]) for (const z of [w.z + 1, w.z - 6]) c.push([x, y, z]); const a = c.map(p => dot(p, r)), b = c.map(p => dot(p, u)), x0 = Math.min(...a), y0 = Math.min(...b), s = Math.max(Math.max(...a) - x0, Math.max(...b) - y0); return { m: ortho(r, u, SUN, x0, x0 + s, y0, y0 + s, -330, 230), s, d: 560 }; })(), SW = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), low ? 4096 : 6144), shadow = deep(SW, SW, { type: T.UnsignedByteType, format: T.RedFormat });

const ES = 128, cube = () => new T.WebGLCubeRenderTarget(ES, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, depthBuffer: false }), E = { now: cube(), next: cube(), none: cube(), g: deep(ES, ES, { count: 3 }), p: rt(ES, ES), face: 0, at: [0, 0, 0], goal: [0, 0, 0] };
for (let i = 0; i < 6; i++) { R.setRenderTarget(E.none, i); R.setClearColor(new T.Color(.55, .47, .36), 1); R.clear(); } R.setClearColor(0, 0);
const MAT = [], list = n => Array.from({ length: 40 }, n);
const u = { uMVP: U(new T.Matrix4()), uCam: U(new T.Vector3()), uSunD: U(new T.Vector3(...SUN)), uSunE: U(new T.Vector3(...cfg.light.sun.irradiance)), uSeed: U(0), uT: U(0), uClip: U(v4([0, 0, 0, 1])), uRes: U(new T.Vector2(1, 1)), uSM: U(new T.Matrix4().fromArray(sun.m)), tSh: U(shadow.depthTexture), uSMN: U(new T.Matrix4()), tShN: U(shadow.depthTexture), uNearOn: U(0), uSk: U(v4([sun.s, sun.s, sun.d, 0])),
  tV0: U(volumes[0]), tV1: U(volumes[1]), tV2: U(volumes[2]), uVo: U(cfg.light.volumes.map(v => v4([...v.origin, v.step]))), uVn: U(cfg.light.volumes.map(v => v4([...v.size, 1]))), uVM: U(cfg.light.volumes.map(v => new T.Matrix4().fromArray(v.world_to_grid))), tEnv: U(E.now.texture), uEnvP: U(new T.Vector3()), uLampOn: U(1),
  tC: U(tex[0]), tN: U(tex[1]), tR: U(tex[2]), uMa: U(list(() => new T.Vector4())), uMk: U(list(() => 0)), tMir: U(null), uMirP: U(v4([0, 1, 0, 1])), uMirOn: U(0), tZ: U(null), uInv: U(new T.Matrix4()), uSig: U(.0007), uPx: U(1000), uSteps: U(10), uAO: U(1) };
const KINDS = ['surface', 'window', 'leaf', 'lamp', 'tube', 'shade', 'dark_glass', 'painting', 'clear_glass', 'water', 'car_paint'], GROUP = { 2: 'leaf', 8: 'pane', 9: 'water' };
const material = J.materials.map(m => {                                                  // glTF material -> row of the shader's table
  const e = m.extras, key = e.material.replace('lamp_red', 'lamp').replace('glass_lit', 'glass'); let i = MAT.indexOf(key); const p = m.pbrMetallicRoughness;
  if (i < 0) { i = MAT.push(key) - 1; const k = KINDS.indexOf(e.kind), plain = !e.layer, rough = { carpaint: .5, rubber: 1.5, brass: .55 }[key] || 1; u.uMa.value[i].set(LAYERS.indexOf(e.layer || 'plain'), plain ? rough : p.roughnessFactor ?? 1, p.metallicFactor ?? 1, m.normalTexture?.scale ?? (plain ? .6 : 1)); u.uMk.value[i] = k; }
  return { id: i, kind: KINDS.indexOf(e.kind), tint: e.tinted ? 255 : 0, glow: ['lamp', 'shade'].includes(e.kind) ? m.emissiveFactor : null };
});
const M = { solid: raw(GEOV, GEOF(false), u), leaf: raw(GEOV, GEOF(true), u, { side: T.DoubleSide }), water: raw(GEOV, WATERF, u), pane: raw(GEOV, PANEF, u, { side: T.DoubleSide, ...CLEAR, blendDst: T.SrcAlphaFactor }), s: raw(GEOV, SHADOWF(false), u, { side: T.DoubleSide, colorWrite: false }), sl: raw(GEOV, SHADOWF(true), u, { side: T.DoubleSide, colorWrite: false }) };

// ------------------------------------------------------------------ geometry: every kind of thing becomes one drawn mesh per group, its copies are instances
function merge(ids) {
  const g = {}; for (const id of ids) for (const p of J.meshes[id].primitives) { const m = material[p.material]; (g[GROUP[m.kind] || 'solid'] ||= []).push([p, m]); } const out = {};
  for (const [k, L] of Object.entries(g)) {
    let n = 0, ni = 0; for (const [p] of L) { n += J.accessors[p.attributes.POSITION].count; ni += J.accessors[p.indices].count; } const aP = new Float32Array(n * 3), aN = new Int8Array(n * 4), aU = new Float32Array(n * 2), aC = new Uint8Array(n * 4), aM = new Uint8Array(n * 4), index = new Uint32Array(ni); let o = 0, oi = 0;
    for (const [p, m] of L) {
      const a = p.attributes, pos = map.read(a.POSITION), nor = map.read(a.NORMAL), uv = map.read(a.TEXCOORD_0), room = a._ROOM != null, col = room ? map.read(a._ROOM) : a.COLOR_0 != null ? map.read(a.COLOR_0) : null, c = pos.length / 3; aP.set(pos, o * 3); aU.set(uv, o * 2);
      for (let i = 0; i < c; i++) { for (let j = 0; j < 3; j++) { aN[(o + i) * 4 + j] = Math.round(nor[i * 3 + j] * 127); aC[(o + i) * 4 + j] = m.glow ? m.glow[j] * 127.5 : col ? col[i * 4 + j] * (room ? 1 : .5) : 127; } aC[(o + i) * 4 + 3] = m.tint; aM[(o + i) * 4] = m.id; }
      const ix = map.read(p.indices); for (let i = 0; i < ix.length; i++) index[oi + i] = ix[i] + o; o += c; oi += ix.length;
    }
    out[k] = { aP: new T.BufferAttribute(aP, 3), aN: new T.BufferAttribute(aN, 4, true), aU: new T.BufferAttribute(aU, 2), aC: new T.BufferAttribute(aC, 4, true), aM: Object.assign(new T.BufferAttribute(aM, 4), { gpuType: T.IntType }), index: new T.BufferAttribute(index, 1) };
  } return out;
}
const rows = (m, tint = [1, 1, 1], lit = .6) => [m[0], m[4], m[8], m[12], m[1], m[5], m[9], m[13], m[2], m[6], m[10], m[14], ...tint, lit], A = {}, moving = new Set(['lift_cab', 'lift_door', 'tram', ...new Set(map.nodes.filter(n => n.parent?.name === 'lost_things').map(n => n.extras.asset + '~'))]);
for (const n of map.nodes) if (n.mesh != null) {
  const m = J.meshes[n.mesh], fixed = n.parent?.name === 'place', lost = n.parent?.name === 'lost_things', key = fixed ? 'place' : m.extras.asset + (lost ? '~' : ''), a = A[key] ||= { ids: new Set(), lod: m.extras.lod1, inst: [], nodes: [] };
  if (fixed) { a.ids.add(n.mesh); if (!a.inst.length) a.inst.push(rows([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])); } else { if (!a.ids.size) a.ids.add(n.mesh); a.inst.push(rows(n.matrix, n.extras?.tint, n.extras?.lit ?? (moving.has(key) ? .6 : 0))); a.nodes.push(n); }
}
const instanced = (b, ib) => { const g = new T.InstancedBufferGeometry(); for (const k in b) k === 'index' ? g.setIndex(b[k]) : g.setAttribute(k, b[k]); ['iA', 'iB', 'iC', 'iT'].forEach((k, i) => g.setAttribute(k, new T.InterleavedBufferAttribute(ib, 4, i * 4))); g.instanceCount = ib.count; return g; }, live = n => { const x = new T.InstancedInterleavedBuffer(new Float32Array(n * 16), 16); x.setUsage(T.DynamicDrawUsage); return x; };
for (const [key, a] of Object.entries(A)) {
  const n = a.n = a.inst.length, b0 = merge(a.ids), b1 = a.lod != null ? merge([a.lod]) : b0; a.all = new Float32Array(a.inst.flat()); a.fixed = key === 'place'; a.moves = moving.has(key); a.near = live(n); a.far = live(n); a.whole = a.moves ? a.near : new T.InstancedInterleavedBuffer(a.all, 16); a.m0 = []; a.m1 = []; a.near.array.set(a.all);
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const g of Object.values(b0)) for (let i = 0; i < g.aP.array.length; i++) { const v = g.aP.array[i], k = i % 3; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } const c = lo.map((v, i) => (v + hi[i]) / 2), r = len(sub(hi, lo)) / 2; a.ball = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { const q = a.all.subarray(i * 16, i * 16 + 16); for (let k = 0; k < 3; k++) a.ball[i * 4 + k] = q[k * 4] * c[0] + q[k * 4 + 1] * c[1] + q[k * 4 + 2] * c[2] + q[k * 4 + 3]; a.ball[i * 4 + 3] = r * Math.hypot(q[0], q[4], q[8]); }
  for (const g of ['solid', 'leaf', 'water', 'pane']) { const s = g === 'pane' ? S.pane : S.main, o = g === 'leaf' ? 3 : 2; if (b0[g]) { a.m0.push(mesh(s, instanced(b0[g], a.near), M[g], o)); if (g === 'solid' || g === 'leaf') if (!a.moves) mesh(S.shadow, instanced(b0[g], a.whole), g === 'leaf' ? M.sl : M.s); } if (b1[g] && b1 !== b0) a.m1.push(mesh(s, instanced(b1[g], a.far), M[g], o)); if (b1[g] && g !== 'pane') { const q = mesh(S.env, instanced(b1[g], a.whole), M[g], o); if (a.moves) a.m0.push(q); } }
}
{ const box = new T.BoxGeometry(2, 2, 2); for (const [n, k] of [['lamp', 1], ['lamp_old', 0]]) { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', box.attributes.position); g.setIndex(box.index); ['iA', 'iB', 'iC'].forEach((q, i) => g.setAttribute(q, new T.InterleavedBufferAttribute(A[n].whole, 4, i * 4))); g.instanceCount = A[n].n; mesh(S.pool, g, raw(POOLV, POOLF, { uMVP: u.uMVP, uRes: u.uRes, tZ: u.tZ, uInv: u.uInv, tN2: U(null), uK: U(k) }, { side: T.BackSide, ...CLEAR, blendDst: T.OneFactor })); } }

// ------------------------------------------------------------------ full screen passes
const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const qs = scene(), quad = new T.Mesh(tri), qm = {}; quad.frustumCulled = false; qs.add(quad);
function pass(k, to, un, face = 0) { const m = qm[k] ||= raw(Q, P[k], Object.fromEntries(Object.keys(un).map(i => [i, U(null)])), { depthTest: false, depthWrite: false, blending: T.NoBlending }); for (const i in un) m.uniforms[i].value = un[i]; quad.material = m; R.setRenderTarget(to, face); R.render(qs, cam); }
let B = null, W = 0, H = 0, scale = Number(query.get('scale')) || (low ? .6 : .85), fixedScale = query.has('scale');
function resize() {
  const d = Math.min(devicePixelRatio, 1.5), cw = Math.round(innerWidth * d), ch = Math.round(innerHeight * d), w = Math.max(320, Math.round(cw * scale)), h = Math.max(180, Math.round(ch * scale)); if (w === W && h === H && R.domElement.width === cw && R.domElement.height === ch) return; R.setPixelRatio(d); R.setSize(innerWidth, innerHeight); if (w === W && h === H) return; W = w; H = h; if (B) Object.values(B).forEach(t => t.dispose?.());
  const m = [w >> 1, h >> 1]; B = { g: deep(w, h, { count: 3 }), p: rt(w, h), c: rt(w, h), h0: rt(w, h), h1: rt(w, h), m: rt(1, 1, { type: T.FloatType }), gm: deep(...m, { count: 3 }), pm: rt(...m), mir: rt(...m) }; for (const [i, d] of [[1, 4], [2, 12], [3, 36], [4, 90]]) for (const k of 'bc') B[k + i] = rt(Math.max(2, w / d | 0), Math.max(2, h / d | 0)); u.tMir.value = B.mir.texture; fresh = 0;
}
const view = (p, f, up) => { const r = norm(cross(f, up)), v = cross(r, f); return new Float64Array([r[0], v[0], -f[0], 0, r[1], v[1], -f[1], 0, r[2], v[2], -f[2], 0, -dot(r, p), -dot(v, p), dot(f, p), 1]); }, proj = (tx, ty, sx = 0, sy = 0) => new Float64Array([1 / tx, 0, 0, 0, 0, 1 / ty, 0, 0, -sx, -sy, 0, -1, 0, 0, NEAR, 0]);
function draw3(s, to, PV, C, flip = false) { u.uMVP.value.fromArray(PV); u.uCam.value.set(...C); R.setRenderTarget(to); for (const m of s.children) m.matrixWorld.elements[0] = flip ? -1 : 1; R.setClearColor(0, 0); R.clear(true, true, false); R.render(s, cam); }
const AIR = ['uCam', 'uSunD', 'uSunE', 'uSeed', 'uT', 'uSM', 'tSh', 'tShN', 'uSMN', 'uNearOn', 'tV0', 'tV1', 'tV2', 'uVo', 'uVn', 'uVM', 'tEnv', 'uEnvP', 'uLampOn', 'uSk', 'uInv', 'uRes', 'uSig', 'uPx', 'uSteps', 'uAO', 'uClip', 'tZ'];
function shade(PV, g, pool, to, w, h, steps, ao, face = 0) { u.uInv.value.fromArray(PV).invert(); u.uRes.value.set(w, h); u.tZ.value = g.depthTexture; for (const m of S.pool.children) m.material.uniforms.tN2.value = g.textures[2]; R.setRenderTarget(pool); R.setClearColor(0, 0); R.clear(true, false, false); R.render(S.pool, cam); u.uSteps.value = steps; u.uAO.value = ao; pass('air', to, { ...Object.fromEntries(AIR.map(k => [k, u[k].value])), t0: g.textures[0], t1: g.textures[1], t2: g.textures[2], tP: pool.texture }, face); }
function fill(ib, ms, n) { ib.clearUpdateRanges(); if (n) ib.addUpdateRange(0, n * 16); ib.needsUpdate = true; for (const m of ms) { m.geometry.instanceCount = n; m.visible = n > 0; } }
function cull(PV, C, px, reach) {                                                         // which copies can be seen, and how finely
  const F = [[0, 1], [0, -1], [1, 1], [1, -1]].map(([a, s]) => { const q = [0, 1, 2, 3].map(k => PV[k * 4 + 3] + s * PV[k * 4 + a]), l = Math.hypot(q[0], q[1], q[2]); return q.map(v => v / l); });
  for (const o of Object.values(A)) {
    if (o.moves || o.fixed) continue; let a = 0, b = 0; const d0 = o.near.array, d1 = o.far.array;
    for (let i = 0; i < o.n; i++) { const x = o.ball[i * 4], y = o.ball[i * 4 + 1], z = o.ball[i * 4 + 2], r = o.ball[i * 4 + 3]; let seen = true; for (const p of F) if (p[0] * x + p[1] * y + p[2] * z + p[3] < -r) { seen = false; break; } if (!seen) continue; const d = Math.hypot(x - C[0], y - C[1], z - C[2]) - r; if (r * px / Math.max(d, 1) < 1.5) continue; const q = o.all.subarray(i * 16, i * 16 + 16); if (d < reach || !o.m1.length) d0.set(q, a++ * 16); else d1.set(q, b++ * 16); }
    fill(o.near, o.m0, a); fill(o.far, o.m1, b);
  }
}
const spin = (ax, a, p) => { const [x, y, z] = ax, c = Math.cos(a), s = Math.sin(a), k = 1 - c; return [c + x * x * k, y * x * k + z * s, z * x * k - y * s, 0, x * y * k - z * s, c + y * y * k, z * y * k + x * s, 0, x * z * k + y * s, y * z * k - x * s, c + z * z * k, 0, ...p, 1]; };
let tramAt = 0;
function movers(t) {                                                                     // the tram goes round and round, lost things turn in the middle
  const s = tramAt = 160 + t * 9, a = G.ring(s - 5, 8), b = G.ring(s + 5, 8), x = norm(sub(b.point, a.point)), y = norm(cross([0, 0, 1], x)), p = a.point.map((v, i) => (v + b.point[i]) / 2); A.tram.near.array.set(rows([...x, 0, ...y, 0, 0, 0, 1, 0, ...p, 1], [1, 1, 1], .9)); A.tram.pose = { x, y, p }; fill(A.tram.near, A.tram.m0, 1);
  for (const [k, o] of Object.entries(A)) if (k.endsWith('~')) { o.nodes.forEach((n, i) => { const e = n.extras, q = n.translation.map((v, j) => v + .5 * Math.sin(t * .11 * (1 + j * .3) + e.phase * (j + 1))); o.near.array.set(rows(spin(e.axis, e.phase + e.turns_per_minute * t / 9.5, q)), i * 16); }); fill(o.near, o.m0, o.n); }
}
const FACES = [[[1, 0, 0], [0, -1, 0]], [[-1, 0, 0], [0, -1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, -1]], [[0, 0, 1], [0, -1, 0]], [[0, 0, -1], [0, -1, 0]]];
function probe(p, n = 1) {                                                             // what polished things reflect: one side of a cube per frame
  for (let k = 0; k < n; k++) {
    if (E.face === 0) E.goal = p; const c = E.goal, [f, v] = FACES[E.face], PV = mul(proj(1, 1), (r => new Float64Array([r[0], v[0], -f[0], 0, r[1], v[1], -f[1], 0, r[2], v[2], -f[2], 0, -dot(r, c), -dot(v, c), dot(f, c), 1]))(cross(f, v))); u.tEnv.value = E.none.texture; u.uEnvP.value.set(...c); u.uMirOn.value = 0; u.uPx.value = ES / 2; u.uRes.value.set(ES, ES); draw3(S.env, E.g, PV, c); shade(PV, E.g, E.p, E.next, ES, ES, 6, 0, E.face);
    if (++E.face === 6) { E.face = 0; [E.now, E.next] = [E.next, E.now]; E.at = c; }
  } u.tEnv.value = E.now.texture; u.uEnvP.value.set(...E.at);
}

// ------------------------------------------------------------------ one frame
let fresh = 0, frame = 0, old = null, ev = .8, busy = false, time = 0; const px1 = new Float32Array(4), hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }, want = m => Math.min(6, Math.max(.1, Math.pow(.16 / Math.max(m, 1e-4), .78) * 1.15));
const eye = { p: [0, 0, 0], f: [0, 0, -1], u: [0, 1, 0], fov: 68 }; let shade1 = 1;
function draw(dt) {
  resize(); frame++; const { p, f, u: up } = eye, ty = Math.tan(eye.fov * Math.PI / 360), tx = ty * W / H, V = view(p, f, up), PV0 = mul(proj(tx, ty), V), j = frame % 16 + 1, PV = mul(proj(tx, ty, (hal(j, 2) - .5) * 2 / W, (hal(j, 3) - .5) * 2 / H), V), px = H / 2 / ty; u.uSeed.value = frame % 4096; u.uT.value = time; u.uClip.value.set(0, 0, 0, 1);
  if (!shade.done) { R.setRenderTarget(shadow); R.setClearColor(0, 0); R.clear(true, true, false); u.uMVP.value.fromArray(mul(CLIP, sun.m)); R.render(S.shadow, cam); shade.done = true; } movers(time); probe(p, fresh === 0 && frame < 3 ? 6 : 1); u.uPx.value = px; u.uMirOn.value = 0;
  // the water nearby is a mirror: the same view from below it, at half size
  const g = G.gravityAt(p, 0), n = g.map(v => -v), flat = Math.max(...g.map(Math.abs)) > .9999, h = G.heightAt(p), floor = flat ? G.floorAt(p) : 0, close = floor === 6 ? 60 : floor === 5 ? (Math.hypot(p[0] + 6, p[1] - 1) < 45 ? 60 : 0) : floor && floor !== 4 && Math.abs(p[2] + 6) < 34 ? 30 : 0;
  if (!low && close > h && !G.insideHall(p, cfg.gravity.hall)) {
    const off = -(G.HALF - cfg.water.height), d = dot(p, n) - off, m = new Float64Array(16); for (let i = 0; i < 3; i++) { for (let k = 0; k < 3; k++) m[k * 4 + i] = (i === k ? 1 : 0) - 2 * n[i] * n[k]; m[12 + i] = 2 * off * n[i]; } m[15] = 1; const C = add(p, n, -2 * d), PM = mul(PV0, m), w = B.mir.width, e = B.mir.height;
    cull(PM, C, px / 2, 14); u.uClip.value.set(...n, -off - .02); u.uRes.value.set(w, e); u.uPx.value = px / 2; draw3(S.main, B.gm, PM, C, true); shade(PM, B.gm, B.pm, B.mir, w, e, 6, 0); u.uClip.value.set(0, 0, 0, 1); u.uMirP.value.set(...n, floor === 6 ? 1 : .8); u.uSk.value.w = off; u.uMirOn.value = 1; u.uPx.value = px;
  }
  cull(PV0, p, px, low ? 18 : 38); u.uRes.value.set(W, H); draw3(S.main, B.g, PV, p); shade(PV, B.g, B.p, B.c, W, H, low ? 6 : 10, low ? 0 : 1); u.uMVP.value.fromArray(PV); R.setRenderTarget(B.c); R.render(S.pane, cam);
  const [a, b] = frame % 2 ? [B.h0, B.h1] : [B.h1, B.h0]; pass('taa', b, { t: B.c.texture, h: a.texture, z: B.g.depthTexture, inv: new T.Matrix4().fromArray(PV).invert(), old: old || new T.Matrix4().fromArray(PV0), cam: u.uCam.value, px: new T.Vector2(1 / W, 1 / H), ev, keep: fresh ? 1 : 0 }); old = new T.Matrix4().fromArray(PV0); fresh++;
  if (window.hold || frame < 12) { pass('meter', B.m, { t: b.texture }); R.readRenderTargetPixels(B.m, 0, 0, 1, 1, px1); goal = want(px1[0]); if (frame < 12) ev = goal; } else if (!busy && frame % 4 === 0) { busy = true; pass('meter', B.m, { t: b.texture }); R.readRenderTargetPixelsAsync(B.m, 0, 0, 1, 1, px1).then(() => { busy = false; goal = want(px1[0]); }, () => { busy = false; }); } ev *= Math.pow(goal / ev, 1 - Math.exp(-dt * (goal < ev ? 2.2 : 1.1)));
  let src = b; for (let i = 1; i <= 4; i++) { const c = B['b' + i], d = B['c' + i]; pass('down', c, { t: src.texture, px: new T.Vector2(1 / src.width, 1 / src.height), th: i === 1 ? .9 / ev : 0 }); pass('blur', d, { t: c.texture, d: new T.Vector2(1 / c.width, 0) }); pass('blur', c, { t: d.texture, d: new T.Vector2(0, 1 / c.height) }); src = c; }
  pass('grade', null, { t: b.texture, b1: B.b1.texture, b2: B.b2.texture, b3: B.b3.texture, b4: B.b4.texture, ev, fr: 64 + frame % 997, fade: shade1, gain: Math.max(0, ev - 2) / 4 });
}
let goal = .8;

// ------------------------------------------------------------------ walking
const hit = parse(hitBuf), tris = [], tag = []; for (const n of hit.nodes) if (n.mesh != null) { const q = hit.json.meshes[n.mesh].primitives[0], v = hit.read(q.attributes.POSITION), ix = hit.read(q.indices), m = n.matrix; for (const i of ix) { const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2]; tris.push(m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]); } for (let i = 0; i < ix.length; i += 3) tag.push(n.name.startsWith('water') ? 1 : 0); }
const ground = new Ground(new Float32Array(tris), tag), me = new Walker(ground), hall = cfg.gravity.hall; let held = null, ride = null, dark = 0;
const down = p => { if (G.insideHall(p, hall)) return held ??= G.hallDown(G.gravityAt(p), hall); held = null; return G.gravityAt(p); };
function start(i = 0, at = cfg.spawn[i]) { held = null; ride = null; me.fly = false; me.place(at.position, at.up, at.forward); fresh = 0; }
/** the lift without a cab: from here through the middle to another floor */
function go(i) { const to = cfg.spawn[i], from = { p: me.eye, f: me.forward, u: me.up, k: me.pitch }, end = add(to.position, to.up, 1.62), far = len(sub(end, from.p)); if (far < 2) return; ride = { t: 0, d: Math.min(7, 2.4 + far / 45), from, to, end, mid: add(from.p, end).map(v => v * .5 * .35) }; held = null; }
function riding(dt) {
  const r = ride; r.t = Math.min(1, r.t + dt / r.d); const t = r.t, s = t * t * t * (t * (6 * t - 15) + 10), a = 1 - s; eye.p = [0, 1, 2].map(i => a * a * r.from.p[i] + 2 * a * s * r.mid[i] + s * s * r.end[i]); const c = Math.max(-1, Math.min(1, dot(r.from.u, r.to.up))), w = Math.acos(c); let k = cross(r.from.u, r.to.up); k = len(k) > 1e-3 ? norm(k) : norm(cross(r.from.f, r.from.u)); const up = turn(r.from.u, k, w * s), f0 = turn(r.from.f, k, w * s), f1 = r.to.forward, side = cross(r.to.up, turn(r.from.f, k, w)), b = Math.atan2(dot(f1, side), dot(f1, turn(r.from.f, k, w)));
  me.up = norm(up); me.forward = norm(turn(f0, me.up, b * s)); me.pitch = r.from.k * a; eye.f = me.direction; eye.u = me.up; if (t === 1) { me.place(r.to.position, r.to.up, r.to.forward); ride = null; }
}
const keys = new Set(), on = (...k) => k.some(c => keys.has(c)) ? 1 : 0;
addEventListener('keydown', e => { if (e.repeat) return; keys.add(e.code); const d = e.code.match(/^(?:Digit|Numpad)([1-6])$/); if (d) go(d[1] - 1); if (e.code === 'KeyR') start(); if (e.code === 'KeyF') me.fly = !me.fly; if (e.code === 'KeyG') wall(); if (e.code === 'KeyM' && sound) sound.state === 'running' ? sound.suspend() : sound.resume(); if (e.code === 'Space') e.preventDefault(); }); addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
/** in the concourse: the wall you look at becomes the floor */
function wall() { if (G.insideHall(me.centre, hall) && held) { const d = G.hallDown(me.direction, hall, held); if (dot(d, me.direction) > .15) held = d; } }
function step(dt) {
  if (ride) return riding(dt); const i = { x: on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), z: on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'), run: !!on('ShiftLeft', 'ShiftRight'), jump: !!on('Space') }, n = me.fly ? 1 : Math.max(2, Math.ceil(dt * 180)); for (let k = 0; k < n; k++) me.step(dt / n, down(me.centre), i);
  const t = A.tram.pose; if (t && !me.fly) { const q = sub(me.centre, t.p), a = dot(q, t.x), b = q[2], c = dot(q, t.y); if (Math.abs(a) < 7.6 && Math.abs(b) < 1.5 && c > 0 && c < 3.4) me.centre[2] += (b < 0 ? -1 : 1) * Math.min(1.5 - Math.abs(b), dt * 8); }       // the tram pushes you off the road
  if (me.wet > .5 || me.centre.some(v => Math.abs(v) > 137)) dark = Math.min(1, dark + dt * 3); else dark = Math.max(0, dark - dt * 2); if (dark === 1) { const [p, up] = me.dry, f = me.forward; me.place(add(p, up, .1), up, f); held = G.insideHall(p, hall) ? G.hallDown(up.map(v => -v), hall) : null; fresh = 0; } shade1 = 1 - dark; eye.p = me.eye; eye.f = me.direction; eye.u = me.up;
}
const cv = R.domElement, locked = () => document.pointerLockElement === cv, walking = on => document.body.classList.toggle('walking', on); let drag = false;
// where the mouse may not be locked (a page inside another page) you look around by dragging
async function lock() { try { await cv.requestPointerLock(); drag = false; } catch (e) { if (window.top !== window || /WrongDocument|NotSupported/.test(e.name)) { drag = true; walking(true); } } }
$('enter').addEventListener('click', () => { hum(); lock(); $('enter').blur(); }); cv.addEventListener('click', () => { if (!locked()) lock(); }); document.addEventListener('pointerlockchange', () => walking(locked())); addEventListener('keydown', e => { if (e.code === 'Escape' && drag) walking(false); });
addEventListener('mousemove', e => { if ((locked() || drag && e.buttons & 1) && !ride) { const c = v => Math.max(-200, Math.min(200, v)) * (drag ? -.003 : .0017); me.turnHead(c(e.movementX), c(e.movementY)); } });

// ------------------------------------------------------------------ room tone: the hush of a very large room
let sound = null;
function hum() { if (sound) return; sound = new AudioContext(); const n = sound.sampleRate * 6, b = sound.createBuffer(2, n, sound.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { l = l * .985 + (Math.random() * 2 - 1) * .015; d[i] = l * 6; } const k = 4000; for (let i = 0; i < k; i++) { const a = i / k; d[n - k + i] = d[n - k + i] * Math.sqrt(1 - a) + d[i] * Math.sqrt(a); } } for (const [f, g, lfo] of [[380, .20, .05], [1500, .05, .083]]) { const s = sound.createBufferSource(), q = sound.createBiquadFilter(), v = sound.createGain(), o = sound.createOscillator(), m = sound.createGain(); s.buffer = b; s.loop = true; s.loopStart = 4000 / sound.sampleRate; q.frequency.value = f; v.gain.value = g; o.frequency.value = lfo; m.gain.value = g * .35; o.connect(m).connect(v.gain); s.connect(q).connect(v).connect(sound.destination); s.start(); o.start(); } for (const [f, g] of [[50, .010], [100, .012], [200, .004]]) { const o = sound.createOscillator(), a = sound.createGain(); o.frequency.value = f; a.gain.value = g; o.connect(a).connect(sound.destination); o.start(); } }

// ------------------------------------------------------------------ loop
let last = performance.now(), sum = 0, count = 0, good = 0, roof = 1;
function loop(now) {
  const ms = now - last, dt = Math.min(ms / 1000, 1 / 20); last = now; if (!document.hidden && !window.hold) { time += dt; step(dt); draw(dt); sum += ms; if (++count === 40) { const a = sum / count; window.stats = { fps: 1000 / a, scale, width: W, height: H, calls: R.info.render.calls }; if (!fixedScale) { if (a > 22 && scale > .45) { roof = Math.max(.5, scale - .02); scale = Math.max(.45, scale * Math.max(.75, 18 / a)); good = 0; } else if (a < 17.6 && scale < Math.min(roof, low ? .75 : 1)) { if (++good > 6) { scale = Math.min(1, scale * 1.07); good = 0; } } } sum = count = 0; } } requestAnimationFrame(loop);
}
start(Math.max(0, (Number(query.get('floor')) || 1) - 1));
const viewer = window.viewer = { T, R, cfg, G, me, eye, keys, ground, A, B: () => B, step, go, wall, start, draw, set time(t) { time = t; }, get time() { return time; }, get held() { return held; }, set held(v) { held = v; },
  /** still picture from a named view of scene.json, or from { position, forward, up, fov } */
  still(v, n = 48) { v = cfg.views?.[v] || v; window.hold = true; document.body.classList.add('walking'); eye.p = v.position; eye.f = norm(v.forward); eye.u = v.up; eye.fov = v.fov || 68; if (v.time != null) time = v.time; fresh = 0; frame = 0; E.face = 0; old = null; shade1 = 1; for (let i = 0; i < n + 12; i++) draw(i < 12 ? 2 : .05); } };
if (query.get('view') && cfg.views?.[query.get('view')]) viewer.still(query.get('view'));
$('load').remove(); $('enter').hidden = false; document.body.dataset.ready = '1'; requestAnimationFrame(loop);
