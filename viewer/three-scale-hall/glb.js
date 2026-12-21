// A small reader for the .glb files of this map: geometry as typed arrays, materials with the addresses of their pictures. MIT, totokim222111
const TYPE = {5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array, 5121: Uint8Array}, SIZE = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4};
export function parse(buffer, base) {
  const d = new DataView(buffer), n = d.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, n))), B = 28 + n, arr = i => { const a = J.accessors[i], v = J.bufferViews[a.bufferView]; return {array: new TYPE[a.componentType](buffer, B + (v.byteOffset || 0) + (a.byteOffset || 0), a.count * SIZE[a.type]), size: SIZE[a.type], norm: !!a.normalized, min: a.min, max: a.max}; };
  const pic = t => t ? new URL(J.images[J.textures[t.index].source].uri, base).href : null; return {J, arr, pic, nodes: J.nodes};
}
/** triangles of a collision file, z up, nine numbers each */
export function solid(buffer) { const g = parse(buffer, location.href), p = g.J.meshes[0].primitives[0], P = g.arr(p.attributes.POSITION).array, I = g.arr(p.indices).array, o = new Float32Array(I.length * 3); for (let i = 0; i < I.length; i++) { const k = I[i] * 3; o[i * 3] = P[k]; o[i * 3 + 1] = -P[k + 2]; o[i * 3 + 2] = P[k + 1]; } return o; }
