// unpacks one zone of the house: gzip, byte planes, differences -> one corner after another, 36 bytes each
const ROWS = [['p', 3, 2, 0], ['m', 1, 1, 6], ['n', 3, 1, 8], ['u', 2, 2, 12], ['c', 4, 1, 16], ['w', 1, 4, 20], ['wr', 3, 1, 24], ['s', 1, 4, 28], ['sr', 3, 1, 32]], B = 36;
onmessage = async e => {
  const {id, url, v, i, parts} = e.data;
  try {
    const r = await fetch(url); if (!r.ok) throw Error(`${url} ${r.status}`); const src = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), out = new Uint8Array(v * B), dv = new DataView(out.buffer); let o = 0;
    for (const [, w, s, at] of ROWS) for (let k = 0; k < w; k++) { let a = 0; if (s === 1) for (let j = 0, q = at + k; j < v; j++, q += B) out[q] = a = a + src[o + j] & 255; else if (s === 2) for (let j = 0, q = at + k * 2; j < v; j++, q += B) { a = a + (src[o + j] | src[o + v + j] << 8) & 65535; dv.setUint16(q, a, true); } else for (let j = 0, q = at; j < v; j++, q += B) { a = a + (src[o + j] | src[o + v + j] << 8 | src[o + 2 * v + j] << 16 | src[o + 3 * v + j] << 24) | 0; dv.setInt32(q, a, true); } o += v * s; }
    const idx = new Uint32Array(i); let a = 0; for (let j = 0; j < i; j++) { a = a + (src[o + j] | src[o + i + j] << 8 | src[o + 2 * i + j] << 16 | src[o + 3 * i + j] << 24) | 0; idx[j] = a; } o += i * 4; for (const p of parts) for (let j = p.i[0], n = j + p.i[1]; j < n; j++) idx[j] += p.v[0];
    const rest = src.slice(o).buffer; postMessage({id, out, idx, rest}, [out.buffer, idx.buffer, rest]);
  } catch (err) { postMessage({id, err: String(err)}); }
};
