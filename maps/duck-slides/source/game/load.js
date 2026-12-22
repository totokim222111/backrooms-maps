// The map's glTF files -> what the renderer of the film wants: positions with z up, light per vertex, the surfaces in two stacks.
import * as T from 'three-film';
import {glb, film, gltf} from '../cold-shelf/load.js';
export {glb, film, gltf};
const NAMES = 'tile tileuv gel plaster steel plastic duck raft emit wallpaper pile ceil concrete black sign grate deck pane gelin decal'.split(' '), LAMP = {lamp_panel: 0, lamp_pool: 1, lamp_warm: 3};
const i16 = new Int16Array(2), octa = (x, y, z) => { const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= s; y /= s; if (z < 0) { const a = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1), b = (1 - Math.abs(x)) * (y >= 0 ? 1 : -1); x = a; y = b; } i16[0] = Math.round(x * 32767); i16[1] = Math.round(y * 32767); return i16; };
const e9 = (r, g, b, e) => { const m = Math.max(r, g, b); if (!m) return 0; const f = 2 ** (e - 128) / 255, x = m * f, p = Math.max(-15, Math.min(16, Math.floor(Math.log2(x)) + 1)), d = f / 2 ** (p - 9), q = v => Math.min(511, Math.round(v * d)); return (q(r) | q(g) << 9 | q(b) << 18 | (p + 15) << 27) >>> 0; };
/** primitives of one look, joined, in the axes of the film. groups: which lamps _LIGHT0.. stand for */
function join(G, prims, groups) {
  const J = G.J, L = prims.map(p => ({a: p.attributes, m: J.materials[p.material].extras, n: J.accessors[p.attributes.POSITION].count, i: G.acc(p.indices)})), n = L.reduce((s, q) => s + q.n, 0), m = L.reduce((s, q) => s + q.i.length, 0), p = new Float32Array(n * 3), nn = new Int16Array(n * 2), u = new Float32Array(n * 2), c = new Uint8Array(n * 4), mm = new Uint8Array(n * 4), l = new Uint32Array(n * 4), ix = new Uint32Array(m), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; let v = 0, w = 0;
  for (const q of L) {
    const id = NAMES.indexOf(q.m.surface), gel = q.m.look === 'gel', P = G.acc(q.a.POSITION), N = G.acc(q.a.NORMAL), U = q.a.TEXCOORD_0 === undefined ? null : G.acc(q.a.TEXCOORD_0), K = G.acc(q.a.COLOR_0), D = q.a._WET === undefined ? null : G.acc(q.a._WET), E = [0, 1, 2, 3].map(g => q.a['_LIGHT' + g] === undefined ? null : [groups[g], G.acc(q.a['_LIGHT' + g])]).filter(Boolean), us = q.m.surface === 'tileuv' ? q.m.size * 8 : 1;
    for (let i = 0; i < q.n; i++) {
      const k = v + i, x = P[i * 3], y = -P[i * 3 + 2], z = P[i * 3 + 1]; p[k * 3] = x; p[k * 3 + 1] = y; p[k * 3 + 2] = z; if (x < lo[0]) lo[0] = x; if (y < lo[1]) lo[1] = y; if (z < lo[2]) lo[2] = z; if (x > hi[0]) hi[0] = x; if (y > hi[1]) hi[1] = y; if (z > hi[2]) hi[2] = z; nn.set(octa(N[i * 3], -N[i * 3 + 2], N[i * 3 + 1]), k * 2); if (U) { u[k * 2] = U[i * 2] * us; u[k * 2 + 1] = gel ? U[i * 2 + 1] : -U[i * 2 + 1] * us; }
      c[k * 4] = K[i * 4]; c[k * 4 + 1] = K[i * 4 + 1]; c[k * 4 + 2] = K[i * 4 + 2]; c[k * 4 + 3] = q.m.look === 'emit' ? 255 : q.m.look === 'duck' ? (K[i * 4] > 120 && K[i * 4 + 1] < 100 ? 255 : 0) : D ? D[i * 4] : 0; if (q.m.look === 'duck') c[k * 4] = c[k * 4 + 1] = c[k * 4 + 2] = 255;                    // the renderer paints the duck itself; it only asks where the bill is
      mm[k * 4] = id; mm[k * 4 + 1] = D ? D[i * 4 + 1] : 0; mm[k * 4 + 2] = D ? D[i * 4 + 2] : 64; for (const [g, X] of E) l[k * 4 + g] = e9(X[i * 4], X[i * 4 + 1], X[i * 4 + 2], X[i * 4 + 3]);
    }
    for (let i = 0; i < q.i.length; i++) ix[w + i] = q.i[i] + v; v += q.n; w += q.i.length;
  }
  const A = (a, k, norm, int) => { const b = new T.BufferAttribute(a, k, !!norm); if (int) b.gpuType = T.IntType; return b; }; return {A: {p: A(p, 3), n: A(nn, 2, 1), u: A(u, 2), c: A(c, 4, 1), m: A(mm, 4, 0, 1), l: A(l, 4, 0, 1)}, ix: new T.BufferAttribute(ix, 1), lo, hi, count: m};
}
/** every thing of a file, split by the way it is drawn */
export function things(G, groups) { const J = G.J, o = []; for (const n of J.nodes) { if (n.mesh === undefined) continue; const M = J.meshes[n.mesh], by = {}, x = M.extras || {}; for (const p of M.primitives) (by[J.materials[p.material].extras.look] ||= []).push(p); for (const look in by) { const g = join(G, by[look], groups); o.push({name: M.name, look, link: x.link, move: x.move || null, em: x.em ?? LAMP[J.materials[by[look][0].material].name.replace('emit', '')] ?? 0, k: x.k || 8, dyn: 0, lo: g.lo, hi: g.hi, i: [0, g.count], g}); } } return o; }
export function surfaces(Gs, layers) { const o = NAMES.map(() => ({layer: 4, tile: 1, col: [1, 1, 1], rough: .3, metal: 0, bump: 0})); for (const G of Gs) for (const m of G.J.materials) { const e = m.extras; o[NAMES.indexOf(e.surface)] = {layer: Math.max(0, layers.indexOf(e.layer)), tile: e.size, col: e.color, rough: e.rough, metal: e.metal, bump: e.bump}; } return o; }
/** the grids of light in the air, back into one block with four groups */
async function air(base, vols, groups) {
  const X = Math.max(...vols.map(v => v.size[0])), Y = Math.max(...vols.map(v => v.size[2])), order = [0, 1, 4, 5, 3, 2, 6]; let Z = 0; const V = vols.map(v => { const [nx, nh, nd] = v.size, q = {nx, ny: nd, nz: nh, z: Z, o: [v.origin[0], -(v.origin[2] + (nd - 1) * v.step), v.origin[1]], s: v.step}; Z += nh * 28; return q; }), O = new Uint16Array(X * Y * Z * 4);
  await Promise.all(vols.map(async (v, i) => { const {nx, ny, nz, z} = V[i], r = await fetch(base + v.file); if (!r.ok) throw Error(`${v.file} ${r.status}`); const D = new Uint16Array(await r.arrayBuffer()); groups.forEach((g, a) => { for (let s = 0; s < 7; s++) for (let h = 0; h < nz; h++) for (let y = 0; y < Y; y++) { const yy = Math.min(y, ny - 1); for (let x = 0; x < X; x++) { const k = ((((a * 7 + s) * ny + ny - 1 - yy) * nz + h) * nx + Math.min(x, nx - 1)) * 3, t = (((z + (g * 7 + order[s]) * nz + h) * Y + y) * X + x) * 4; O[t] = D[k]; O[t + 1] = D[k + 1]; O[t + 2] = D[k + 2]; } } }); }));
  return {data: O, size: [X, Y, Z], vol: V.map(q => ({o: q.o, s: q.s, n: [q.nx, q.ny, q.nz], z: q.z}))};
}
const AX = {'0,1,0': 0, '0,-1,0': 1, '1,0,0': 2, '-1,0,0': 3, '0,0,-1': 4, '0,0,1': 5};
/** one hall, ready for the renderer. shared: the duck and the ring */
export async function hall(base, cfg, h, shared, seen) {
  const [G, A] = await Promise.all([glb(base + h.file, seen), air(base, h.light.volumes, h.light.groups)]), D = h.duck, up = film(D.up), look = h.look, objects = [...things(G, h.light.groups), {...shared.duck, name: 'duck', look: 'duck', move: 'duck', dyn: 1, duck: [D.length, .4 + .6 * Math.min(1, D.length / 20), Math.min(.7, D.length / 200 + .05), 0]}, ...shared.ring.map(o => ({...o, name: 'raft', move: 'raft', dyn: 1}))];
  const pools = h.pools.map(q => { const a = film(q.min), b = film(q.max); return {lo: a.map((v, i) => Math.min(v, b[i])), hi: a.map((v, i) => Math.max(v, b[i])), up: AX[q.up.map(v => Math.round(v)).join(',')]}; });
  return {id: h.id, objects, mats: surfaces([G, shared.duckG, shared.ringG], cfg.layers), par: {size: h.scale, pools, water: look.water, fog: look.fog, mist: look.mist, sun: look.sun, key: look.key, tone: look.tone, age: look.age, hole: look.hole}, vol: A.vol, air: A.size, airData: A.data, up};
}
const pixels = async (url, n) => { const r = await fetch(url); if (!r.ok) throw Error(`${url} ${r.status}`); const b = await createImageBitmap(await r.blob(), {premultiplyAlpha: 'none', colorSpaceConversion: 'none'}), c = new OffscreenCanvas(n, n), x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(b, 0, 0, n, n); return x.getImageData(0, 0, n, n).data; };
/** the surfaces as two stacks: colour + roughness, relief + height + hollows */
export async function stacks(base, layers, n) { const A = new Uint8Array(n * n * 4 * layers.length), B = new Uint8Array(A.length); await Promise.all(layers.map(async (l, i) => { const [c, m, o] = await Promise.all(['color', 'normal', 'orm'].map(k => pixels(`${base}textures/${l}_${k}.jpg`, n))), s = i * n * n * 4; for (let q = 0; q < n * n * 4; q += 4) { A[s + q] = c[q]; A[s + q + 1] = c[q + 1]; A[s + q + 2] = c[q + 2]; A[s + q + 3] = o[q + 1]; B[s + q] = m[q]; B[s + q + 1] = m[q + 1]; B[s + q + 2] = 128; B[s + q + 3] = o[q]; } })); return [A, B]; }
