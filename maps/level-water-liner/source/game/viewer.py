"""python game/viewer.py <folder>    the renderer of the film (web/*.js), made fit for walking: it reads the glTF map and lets the picture settle instead of shooting it"""
import pathlib, re, sys
RT = pathlib.Path(__file__).resolve().parent.parent; to = pathlib.Path(sys.argv[1]); to.mkdir(parents=True, exist_ok=True)
def ed(s, R):
    for a, b in R: assert s.count(a) == 1, (s.count(a), a[:120]); s = s.replace(a, b)
    return s
def cut(s, a, b, new=''): i = s.index(a); j = s.index(b, i); return s[:i] + new + s[j:]
f = (RT / 'web/film.js').read_text(encoding='utf8')
f = ed(f, [("// The camera of the level ship (three.js).", "// The renderer of Level Water. Made from the film's own by source/game/viewer.py."), ("import * as T from './lib/three.module.js';", "import * as T from 'three-film';\nimport {glb, things, stacks, air as airOf} from './load.js';"),
    ("RES = new URLSearchParams(location.search).get('h') | 0 || 1080", "ASK = new URLSearchParams(location.search), RES = ASK.get('h') | 0 || {low: 576, high: 1080}[ASK.get('q')] || 810"), ("eA: cube(256), eB: cube(256)", "eA: cube(192), eB: cube(8), h0: rt(W, H), h1: rt(W, H)"), ("tor: dep(1536, 1536, thin)", "tor: dep(1024, 1024, thin)")])
f = re.sub(r"const get = async u => .*?\n", "", f, count=1)
f = cut(f, "async function load() {", "  GL = G.GL = {", r'''async function load(MAP, I, seen) {
  const part = [0, 0, 0, 0], whole = I.bytes, tell = k => (n, all) => { part[k] = n; if (all) whole[k] = all; seen?.(part.reduce((a, b) => a + b) / whole.reduce((a, b) => a + b) * .9); }, [ship, dry, hull, men, vols] = await Promise.all([...['ship', 'dry_ship', 'hull', 'passengers'].map((k, i) => glb(MAP + I.files[k], tell(i))), airOf(MAP, I.light.volumes)]), n = 1024, layers = I.layers, [ca, na] = await stacks([ship, dry, hull, men], MAP, layers, n);
  const stack = (b, srgb) => { const t = new T.DataArrayTexture(b, n, n, layers.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 8; t.generateMipmaps = true; t.needsUpdate = true; return t; };
  const air = new T.Data3DTexture(vols.data, ...vols.size); air.format = T.RGBAFormat; air.type = T.HalfFloatType; air.minFilter = air.magFilter = T.LinearFilter; air.needsUpdate = true; PK = {vol: vols.vol, air: vols.size, mats: I.surfaces.first, mats2: I.surfaces.second}; const ma = [PK.mats, PK.mats2].flatMap(L => Array.from({length: 40}, (_, i) => { const m = L[i] || L[0]; return [v4(m.layer, m.tile, m.rough, m.metal), v4(...m.col, m.bump)]; }));
''')
f = ed(f, [('stack(cb, 1)', 'stack(ca, 1)'), ('stack(nb)', 'stack(na)')])
f = cut(f, "  const nv = PK.nv, at = (C, o, k, n, gpu)", "  for (const id of [0, 1]) {", r'''  const N = {lounger: 14, table: 1, ring: 4, chand: 5, hatch: 11, man: 12, lady: 12}, O = [...things(ship, 1, I), ...things(dry, 2, I), ...things(hull, 0, I), ...things(men, 0, I)]; for (const o of O) { const {g, ...q} = o; for (let i = 0; i < (N[o.move] || 1); i++) add({...q, id: i}, g.A, g.ix, [0, g.count]); } G.stands = Object.assign({}, ...O.map(o => o.stands || {}));
''')
f = ed(f, [("  if (extend) await extend(film);\n", "  if (extend) await extend(film); seen?.(1);\n"), ("if (o.only === 2 && set !== 1) { o.on = false; continue; }", "if (o.only === 2 && set !== 1 || o.only === 1 && set === 1) { o.on = false; continue; }")])
# the cube the mirrors look into: one side a picture
f = ed(f, [("function probe(to, p) {", "const ONE = {n: 0, set: -1};\nfunction probe(to, p) { const all = ONE.set !== G.state.set || !ONE.n; ONE.set = G.state.set;"), ("FACES.forEach(([f, u], i) => {", "const some = all ? [0, 1, 2, 3, 4, 5] : [ONE.n % 6]; ONE.n++; some.forEach(i => { const [f, u] = FACES[i];"), ("for (let i = 0; i < 6; i++) { R.setRenderTarget(c, i)", "for (let j = 0; j < 6; j++) { R.setRenderTarget(c, j)")])
f = cut(f, "const ET = .25; let eT = [NaN, NaN];\n", "const inB = c", "")
f = cut(f, "function meterOf(t)", "export const film = {", r'''// ---- walking: one sample for every picture, laid over the ones before.  Who stands still gets the picture of the film
X.P.settle = `precision highp float; precision highp sampler2D; in vec2 u; out vec4 O; uniform sampler2D c, h, z; uniform mat4 inv, now, old; uniform float k, still; vec3 m(vec3 v){ return v / (1. + max(v.r, max(v.g, v.b))); } vec3 w(vec3 v){ return v / max(1. - max(v.r, max(v.g, v.b)), 1e-4); }
void main(){ vec3 a = m(min(texture(c, u).rgb, vec3(240.))); if (still > .5) { O = vec4(mix(texture(h, u).rgb, w(a), k), 1.); return; } vec2 e = 1. / vec2(textureSize(c, 0)); float d = 0.; for (int i = 0; i < 9; i++) d = max(d, textureLod(z, u + vec2(i % 3 - 1, i / 3 - 1) * e, 0.).r); vec4 p = inv * vec4(u * 2. - 1., max(d, 1e-7), 1.); p /= p.w; vec4 q = now * p, r = old * p; vec2 v = u + (r.xy / r.w - q.xy / q.w) * .5; vec3 lo = a, hi = a, s = a, s2 = a * a; for (int i = 0; i < 9; i++) if (i != 4) { vec3 t = m(min(textureLod(c, u + vec2(i % 3 - 1, i / 3 - 1) * e, 0.).rgb, vec3(240.))); lo = min(lo, t); hi = max(hi, t); s += t; s2 += t * t; } s /= 9.; vec3 g = sqrt(max(s2 / 9. - s * s, 0.)) * 1.35; lo = max(lo, s - g); hi = min(hi, s + g); bool out_ = r.w <= 0. || v.x < 0. || v.y < 0. || v.x > 1. || v.y > 1.; vec3 b = out_ ? a : clamp(m(texture(h, v).rgb), lo, hi); O = vec4(w(mix(b, a, out_ ? 1. : k)), 1.); }`;
const LV = {n: 0, i: 0, ev: 0, fo: 8, old: M4(), now: M4(), busy: false, side: 0};
/** o: {p, f, u, fov (degrees), s: state, still}; returns what was on show */
function live(o, dt, t) {
  const still = !!o.still, a0 = still ? Math.max(0, Math.min(1, (LV.n - 6) / 10)) : 0; free = {...o, fov: (o.fov || 74) * Math.PI / 180, focus: LV.fo, ap: .0022 * a0}; const s = stateAt(t), q = poseAt(t); GL.uT.value = t; R.info.reset(); apply(s, q); GL.uCam.value.set(...q.p); shadows(0); probe(B.eA, q.p); GL.tEnvA.value = GL.tEnvB.value = B.eA.texture; GL.uEnvK.value = 0;
  const D = B.f, i = LV.i++; if (still) { LV.n++; if (LV.n === 16) LV.n = 17; } else LV.n = 0; const j = (still ? LV.n : i % 16) + 1, r = Math.sqrt(hal(j, 5)), a = hal(j, 7) * 6.2831853; shot(t, D, (hal(j, 2) - .5) * 1.1, (hal(j, 3) - .5) * 1.1, r * Math.cos(a), r * Math.sin(a), i, 9); LV.now.fromArray(matsOf(poseAt(t), W, H, 0, 0, 0, 0).PV); const to = B['h' + LV.side], from = B['h' + (LV.side ^= 1)];
  pass('settle', to, {c: D.c.texture, h: from.texture, z: D.g.depthTexture, inv: GL.uInv.value, now: LV.now, old: LV.old, k: LV.i < 2 ? 1 : still ? (LV.n === 17 ? .5 : Math.max(1 / Math.max(1, LV.n - (LV.n > 16 ? 16 : 0)), 1 / 48)) : .12, still: still || LV.i < 2 ? 1 : 0}); LV.old.copy(LV.now);
  if (!LV.busy && i % 6 === 0) { LV.busy = true; const px = new Float32Array(4); pass('meter', B.m, {t: to.texture, tz: D.g.depthTexture, inv: GL.uInv.value, cam: GL.uCam.value}); R.readRenderTargetPixelsAsync(B.m, 0, 0, 1, 1, px).then(() => { LV.busy = false; LV.want = [want(px[0]), px[1]]; }).catch(() => LV.busy = false); }
  if (LV.want) { const g = 1 - Math.exp(-dt * 1.6); LV.ev = LV.ev ? LV.ev * Math.pow(LV.want[0] / LV.ev, g) : LV.want[0]; if (!still) LV.fo = Math.min(40, Math.max(.7, LV.want[1])); }
  let src = to; for (let n = 1; n <= 4; n++) { const b = B['b' + n], c = B['c' + n]; pass('down', b, {t: src.texture, px: new T.Vector2(1 / src.width, 1 / src.height), th: 0}); pass('blur', c, {t: b.texture, d: new T.Vector2(1 / b.width, 0)}); pass('blur', b, {t: c.texture, d: new T.Vector2(0, 1 / b.height)}); src = b; }
  pass('grade', null, {t: to.texture, b1: B.b1.texture, b2: B.b2.texture, b3: B.b3.texture, b4: B.b4.texture, ev: LV.ev || 1, fr: i % 4096, fade: o.fade ?? 1, gain: Math.max(0, (LV.ev || 1) - 2.) / 6}); return {s, q, samples: LV.n};
}
''')
f = cut(f, "export const film = {", "\n};", "export const film = {T, W, H, B, G, OBJ, LV, live, view, mul, m34, extend, S, X, U, V3, v4, M4, raw, add, get R() { return R; }, get PK() { return PK; }, get GL() { return GL; },\n  async init(canvas, MAP, I, seen) { setup(canvas); await load(MAP, I, seen); film.ready = true; }")
f = f.replace("let R, PK, GL, ST = null, TR, OT, NF, EV = null, FO = null, free = null;", "let R, PK, GL, ST = null, TR, OT, NF, FO = null, free = null;")
(to / 'engine.js').write_text(f, encoding='utf8', newline='\n')
for n in ('sea.js', 'shaders.js'):
    s = (RT / 'web' / n).read_text(encoding='utf8').replace("'./lib/three.module.js'", "'three-film'"); (to / n).write_text(s, encoding='utf8', newline='\n')
for n in ('load.js', 'main.js'): (to / n).write_text((RT / 'game/view' / n).read_text(encoding='utf8'), encoding='utf8', newline='\n')
print('viewer', [(p.name, p.stat().st_size) for p in sorted(to.iterdir())])
