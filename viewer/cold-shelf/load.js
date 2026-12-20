// The map's glTF files -> what the renderer of the film wants: positions with z up, light per vertex, pictures in stacks.
import * as T from 'three-film';
const C = {5126: [Float32Array, 4], 5125: [Uint32Array, 4], 5123: [Uint16Array, 2], 5121: [Uint8Array, 1]}, W = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4};
export const film = v => [v[0], -v[2], v[1]], gltf = v => [v[0], v[2], -v[1]];         // y up <-> z up
export async function glb(url, seen) {
  const r = await fetch(url); if (!r.ok) throw Error(`${url} ${r.status}`); const all = Number(r.headers.get('content-length')) || 0, rd = r.body.getReader(), parts = []; let n = 0; for (;;) { const {done, value} = await rd.read(); if (done) break; parts.push(value); n += value.length; seen?.(n, all); }
  const b = new Uint8Array(n); let k = 0; for (const p of parts) { b.set(p, k); k += p.length; } const d = new DataView(b.buffer), jl = d.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(b.subarray(20, 20 + jl))), o = 28 + jl, view = i => { const v = J.bufferViews[i]; return [o + (v.byteOffset || 0), v.byteLength]; };
  const acc = i => { const a = J.accessors[i], [A, s] = C[a.componentType], [q] = view(a.bufferView); return new A(b.buffer.slice(q, q + a.count * W[a.type] * s)); }, image = name => { const i = J.images?.findIndex(x => x.name === name); if (i === undefined || i < 0) return null; const [q, l] = view(J.images[i].bufferView); return new Blob([b.subarray(q, q + l)], {type: J.images[i].mimeType}); };
  return {J, acc, image};
}
const i16 = new Int16Array(2), octa = (x, y, z) => { const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= s; y /= s; if (z < 0) { const a = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1), b = (1 - Math.abs(x)) * (y >= 0 ? 1 : -1); x = a; y = b; } i16[0] = Math.round(x * 32767); i16[1] = Math.round(y * 32767); return i16; };
// RGBE bytes -> the shared-exponent number the shaders read
const e9 = (r, g, b, e) => { const m = Math.max(r, g, b); if (!m) return 0; const f = 2 ** (e - 128) / 255, x = m * f, p = Math.max(-15, Math.min(16, Math.floor(Math.log2(x)) + 1)), d = f / 2 ** (p - 9), q = v => Math.min(511, Math.round(v * d)); return (q(r) | q(g) << 9 | q(b) << 18 | (p + 15) << 27) >>> 0; };
/** primitives of one look, joined, in film axes */
export function join(G, prims, at = [0, 0, 0]) {
  const J = G.J, L = prims.map(p => ({a: p.attributes, look: J.materials[p.material].extras.look, n: J.accessors[p.attributes.POSITION].count, i: G.acc(p.indices)})), n = L.reduce((s, q) => s + q.n, 0), m = L.reduce((s, q) => s + q.i.length, 0), look = J.materials[prims[0].material].extras.look; const p = new Float32Array(n * 3), nn = new Int16Array(n * 2), u = new Float32Array(n * 2), c = new Uint8Array(n * 4), mm = new Uint8Array(n * 4), l = new Uint32Array(n * 4), ix = new Uint32Array(m), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; let v = 0, w = 0;
  for (const q of L) {
    const flip = !['std', 'prop_lettuce', 'room'].includes(q.look);
    const P = G.acc(q.a.POSITION), N = G.acc(q.a.NORMAL), U = G.acc(q.a.TEXCOORD_0), K = G.acc(q.a.COLOR_0 ?? q.a._TINT), D = G.acc(q.a._DETAIL), E = [0, 1, 2, 3].map(g => q.a['_LIGHT' + g] === undefined ? null : G.acc(q.a['_LIGHT' + g]));
    for (let i = 0; i < q.n; i++) { const k = v + i, x = P[i * 3] + at[0], y = -P[i * 3 + 2] - at[2], z = P[i * 3 + 1] + at[1]; p[k * 3] = x; p[k * 3 + 1] = y; p[k * 3 + 2] = z; if (x < lo[0]) lo[0] = x; if (y < lo[1]) lo[1] = y; if (z < lo[2]) lo[2] = z; if (x > hi[0]) hi[0] = x; if (y > hi[1]) hi[1] = y; if (z > hi[2]) hi[2] = z; nn.set(octa(N[i * 3], -N[i * 3 + 2], N[i * 3 + 1]), k * 2); u[k * 2] = U[i * 2]; u[k * 2 + 1] = flip ? 1 - U[i * 2 + 1] : U[i * 2 + 1]; c[k * 4] = K[i * 4]; c[k * 4 + 1] = K[i * 4 + 1]; c[k * 4 + 2] = K[i * 4 + 2]; c[k * 4 + 3] = D[i * 4]; mm[k * 4] = D[i * 4 + 1]; for (let g = 0; g < 4; g++) if (E[g]) l[k * 4 + g] = e9(E[g][i * 4], E[g][i * 4 + 1], E[g][i * 4 + 2], E[g][i * 4 + 3]); }
    for (let i = 0; i < q.i.length; i++) ix[w + i] = q.i[i] + v; v += q.n; w += q.i.length;
  }
  const A = (a, k, norm, int) => { const b = new T.BufferAttribute(a, k, !!norm); if (int) b.gpuType = T.IntType; return b; }; return {A: {p: A(p, 3), n: A(nn, 2, 1), u: A(u, 2), c: A(c, 4, 1), m: A(mm, 4, 0, 1), l: A(l, 4, 0, 1)}, ix: new T.BufferAttribute(ix, 1), look, lo, hi, count: m};
}
const FILM = {walls: 'tunnel', refrigerator: 'fridge', hall_lamps: 'halllamps'};      // names the renderer asks for
/** every thing of a file, split by the way it is drawn */
export function things(G, zone) {
  const J = G.J, o = []; for (const n of J.nodes) { if (n.mesh === undefined) continue; const by = {}; for (const p of J.meshes[n.mesh].primitives) (by[J.materials[p.material].extras.look] ||= []).push(p); const name = FILM[n.name] || n.name, door = name === 'door'; for (const k in by) { const g = join(G, by[k], n.translation || [0, 0, 0]); o.push({name, look: k, zone: zone === 'shelf' ? 'in' : door ? 'door' : 'out', move: door ? 'door' : null, lo: g.lo, hi: g.hi, i: [0, g.count], g}); } } return o;
}
/** collision: nine numbers for a triangle, film axes */
export function solid(G, skip = []) { const o = []; for (const n of G.J.nodes) { if (skip.some(s => n.name.startsWith(s))) continue; const t = n.translation || [0, 0, 0]; for (const p of G.J.meshes[n.mesh].primitives) { const P = G.acc(p.attributes.POSITION), I = G.acc(p.indices); for (const i of I) o.push(P[i * 3] + t[0], -P[i * 3 + 2] - t[2], P[i * 3 + 1] + t[1]); } } return new Float32Array(o); }
const pixels = async (blob, n) => { const b = await createImageBitmap(blob, {premultiplyAlpha: 'none', colorSpaceConversion: 'none'}), c = new OffscreenCanvas(n, n), x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(b, 0, 0, n, n); return x.getImageData(0, 0, n, n).data; };
/** thirteen surfaces as two stacks: colour + roughness, relief + height + hollows */
export async function stacks(Gs, base, layers, n) {
  const A = new Uint8Array(n * n * 4 * layers.length), B = new Uint8Array(A.length), file = async (l, k) => { for (const G of Gs) { const i = G.image(`${l}_${k}`); if (i) return i; } const r = await fetch(`${base}textures/${l}_${k}.jpg`); if (!r.ok) throw Error(`${l}_${k} ${r.status}`); return r.blob(); };
  await Promise.all(layers.map(async (l, i) => { const [c, m, o, h] = await Promise.all(['color', 'normal', 'orm', 'height'].map(async k => pixels(await file(l, k), n))), s = i * n * n * 4; for (let q = 0; q < n * n * 4; q += 4) { A[s + q] = c[q]; A[s + q + 1] = c[q + 1]; A[s + q + 2] = c[q + 2]; A[s + q + 3] = o[q + 1]; B[s + q] = m[q]; B[s + q + 1] = m[q + 1]; B[s + q + 2] = h[q]; B[s + q + 3] = o[q]; } })); return [A, B];
}
/** the grids of light in the air, back into one block */
export async function air(base, vols) {
  const X = Math.max(...vols.map(v => v.size[0])), Y = Math.max(...vols.map(v => v.size[2])), order = [0, 1, 4, 5, 3, 2, 6]; let Z = 0; const V = vols.map(v => { const [nx, nh, nd] = v.size, q = {nx, ny: nd, nz: nh, z: Z, o: [v.origin[0], -(v.origin[2] + (nd - 1) * v.step), v.origin[1]], s: v.step, g: v.groups.length}; Z += nh * 7 * q.g; return q; }), O = new Uint16Array(X * Y * Z * 4);
  await Promise.all(vols.map(async (v, i) => { const {nx, ny, nz, z, g} = V[i], r = await fetch(base + v.file); if (!r.ok) throw Error(`${v.file} ${r.status}`); const D = new Uint16Array(await r.arrayBuffer()); for (let a = 0; a < g; a++) for (let s = 0; s < 7; s++) for (let h = 0; h < nz; h++) for (let y = 0; y < Y; y++) { const yy = Math.min(y, ny - 1); for (let x = 0; x < X; x++) { const k = ((((a * 7 + s) * ny + ny - 1 - yy) * nz + h) * nx + Math.min(x, nx - 1)) * 3, t = (((z + (a * 7 + order[s]) * nz + h) * Y + y) * X + x) * 4; O[t] = D[k]; O[t + 1] = D[k + 1]; O[t + 2] = D[k + 2]; } } })); return {data: O, size: [X, Y, Z], vol: V.map(q => ({o: q.o, s: q.s, n: [q.nx, q.ny, q.nz], z: q.z}))};
}
