// A small reader for the pieces: accessors as typed arrays (also normals in four bytes), nodes by name. MIT, totokim222111
const KIND = { 5120: Int8Array, 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
export function parse(buf) {
  const d = new DataView(buf); if (d.getUint32(0, true) !== 0x46546c67) throw Error('not a GLB file'); const n = d.getUint32(12, true), json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin = 28 + n;
  const read = i => { const a = json.accessors[i], v = json.bufferViews[a.bufferView], K = KIND[a.componentType], s = v.byteStride ? v.byteStride / K.BYTES_PER_ELEMENT : SIZE[a.type]; return { array: new K(buf, bin + (v.byteOffset || 0) + (a.byteOffset || 0), a.count * s), size: s, count: a.count, normalized: !!a.normalized }; };
  return { json, read, mesh: name => json.meshes[json.nodes.find(q => q.name === name).mesh], names: json.nodes.map(q => q.name) };
}
