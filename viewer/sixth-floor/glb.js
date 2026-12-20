// A small reader for the map's GLB files: accessors as typed arrays, nodes with their world matrices, pictures as bitmaps.
const KIND = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
export async function download(url, tell = () => {}) {
  const r = await fetch(url); if (!r.ok) throw Error(`${url} ${r.status}`); if (!r.body) return r.arrayBuffer();
  const parts = [], reader = r.body.getReader(); let n = 0; for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); n += value.length; tell(value.length); }
  const o = new Uint8Array(n); let i = 0; for (const p of parts) { o.set(p, i); i += p.length; } return o.buffer;
}
export const multiply = (a, b) => { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const ONE = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
function local(n) {
  if (n.matrix) return n.matrix; const [x, y, z, w] = n.rotation || [0, 0, 0, 1], [a, b, c] = n.scale || [1, 1, 1], t = n.translation || [0, 0, 0];
  return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0, 2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0, ...t, 1];
}
export function parse(buf) {
  const d = new DataView(buf); if (d.getUint32(0, true) !== 0x46546c67) throw Error('not a GLB file');
  const n = d.getUint32(12, true), json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin = 28 + n;
  const read = i => { const a = json.accessors[i], K = KIND[a.componentType]; return new K(buf, bin + (json.bufferViews[a.bufferView].byteOffset || 0) + (a.byteOffset || 0), a.count * SIZE[a.type]); };
  const bitmap = i => { const m = json.images[i], v = json.bufferViews[m.bufferView]; return createImageBitmap(new Blob([new Uint8Array(buf, bin + (v.byteOffset || 0), v.byteLength)], { type: m.mimeType }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); };
  const nodes = [], walk = (i, up, parent) => { const q = json.nodes[i], m = multiply(up, local(q)), o = { ...q, matrix: m, parent }; nodes.push(o); for (const c of q.children || []) walk(c, m, o); };
  for (const i of json.scenes[0].nodes) walk(i, ONE, null);
  return { json, read, bitmap, nodes };
}
