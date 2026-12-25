// node reduce.mjs <work folder>    fewer triangles. in.json lists groups of triangles, each with the share it may keep. colours, pictures and the edges of the light count as well as the shape (meshoptimizer, MIT)
import {readFileSync, writeFileSync} from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const W = path.resolve(process.argv[2]), LIB = path.resolve(process.env.MESHOPT || 'node_modules/meshoptimizer');
const {MeshoptSimplifier: S} = await import(pathToFileURL(LIB + '/meshopt_simplifier.mjs').href).catch(() => import(pathToFileURL(LIB + '/meshopt_simplifier.js').href)); await S.ready;
const J = JSON.parse(readFileSync(W + '/in.json')), raw = n => { const b = readFileSync(`${W}/${n}.bin`); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); }, P = new Float32Array(raw('p')), A = new Float32Array(raw('a')), I = new Uint32Array(raw('i')), NA = J.na, out = [], range = []; let at = 0;
for (const o of J.groups) {
  const [i0, ni] = o.i, ix = I.slice(i0, i0 + ni); let lo = Infinity, hi = 0; for (const v of ix) { if (v < lo) lo = v; if (v > hi) hi = v; } for (let k = 0; k < ni; k++) ix[k] -= lo;
  const p = P.subarray(lo * 3, (hi + 1) * 3), a = A.subarray(lo * NA, (hi + 1) * NA), want = Math.max(3, Math.floor(ni / 3 * o.keep) * 3), scale = S.getScale(p, 3), err = Math.min(1, o.err / scale), w = o.raw ? o.w : o.w.map(v => v / scale);
  let r = ix, e = 0; if (want < ni) { [r, e] = S.simplifyWithAttributes(ix, p, 3, a, NA, w, null, want, err, o.flags || []); if (r.length > want * 1.3) { const q = S.simplifyWithAttributes(ix, p, 3, a, NA, w, null, want, err, [...(o.flags || []), 'Permissive']); if (q[0].length < r.length) [r, e] = q; } }
  for (let k = 0; k < r.length; k++) r[k] += lo; out.push(r); range.push([at, r.length, e * scale]); at += r.length;
}
const all = new Uint32Array(at); let q = 0; for (const r of out) { all.set(r, q); q += r.length; } writeFileSync(W + '/o.bin', Buffer.from(all.buffer)); writeFileSync(W + '/o.json', JSON.stringify(range)); console.log('triangles', I.length / 3, '->', at / 3);
