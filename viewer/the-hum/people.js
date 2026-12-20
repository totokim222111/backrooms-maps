// bodies made from photographs: the walker with bones, my hand, my leg, and the one that has no sound
export async function load(E) {
  const [J, B] = await Promise.all([E.get(E.dir.pack + 'people.json').then(r => r.json()), E.get(E.dir.pack + 'people.bin').then(r => r.arrayBuffer())]), f = (t, a) => new t(B, a[0], a[1]);
  await Promise.all(['fig', 'hand', 'leg'].flatMap(n => ['real', 'paint'].map(k => E.image(`${n}_${k}`, `${E.dir.tex}${n}_${k}.${E.ext}`, {wrap: false}))));
  for (const n in J) { const m = J[n]; E.figure(n, {p: f(Float32Array, m.p), n: f(Int8Array, m.n), c: f(Uint8Array, m.c), uv: m.uv && f(Float32Array, m.uv), b: m.b && f(Uint8Array, m.b), bw: m.bw && f(Uint8Array, m.bw), f: f(Uint32Array, m.f)}, m.uv ? n : null); if (m.bones) E.bones(n + '_bones', f(Float32Array, m.bones), m.nb); }
}
