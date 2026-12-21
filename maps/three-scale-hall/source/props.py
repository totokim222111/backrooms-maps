"""python props.py    single things for any game: props/<name>.glb. own origin at the foot, real size, ordinary materials without baked light, pictures shared with the rooms"""
import sys, json, numpy as np; from packs import *; sys.path.insert(0, str(TOOLS / 'shapes'))
import kit, things, more; from export import Gltf, unit, C3, LAY, LAMPS, boxuv, seedshift, table, OUT, HARD
TEX = '../textures/'; J = MATERIALS; KA, FA = table(J)
def material(g, name, bare, thin=False):
    m = J['mats'][MID[name]]; ro = m['rough']; col = FA[MID[name]]
    def make():
        s = dict(metallicFactor=float(m['metal']), roughnessFactor=1. if ro < 0 else float(min(1, ro * 1.1)))
        if name in LAMPS: s.update(baseColorFactor=[.8, .75, .65, 1]); g.ext.add('KHR_materials_emissive_strength'); return dict(pbrMetallicRoughness=s, emissiveFactor=list(LAMPS[name][0]), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=LAMPS[name][1])))
        if name == 'glass': s.update(baseColorFactor=[.86, .92, .88, .22], roughnessFactor=.05, metallicFactor=0.); return dict(pbrMetallicRoughness=s, alphaMode='BLEND', doubleSided=True)
        if bare: s.update(baseColorFactor=[.78, .72, .62, 1.], roughnessFactor=.18, metallicFactor=0.); return dict(pbrMetallicRoughness=s)
        lay = LAY[m['layer']]; s.update(baseColorFactor=[*np.clip(col / max(1., col.max()), 0, 1).round(4).tolist(), 1.], baseColorTexture=g.texture(f'{TEX}{lay}_color.jpg')); M = dict(pbrMetallicRoughness=s, normalTexture=dict(**g.texture(f'{TEX}{lay}_normal.jpg'), scale=float(min(m['bump'], 1.5))))
        if ro < 0: s['metallicRoughnessTexture'] = g.texture(f'{TEX}{lay}_orm.jpg'); M['occlusionTexture'] = g.texture(f'{TEX}{lay}_orm.jpg')
        if thin: M['doubleSided'] = True
        return M
    return g.material(name + ('_plain' if bare else '_sheet' if thin else ''), make)
def save(name, *parts, thin=(), swing=None):
    """swing: (mesh, place) of a part that becomes a node of its own and swings"""
    lo = min(q['P'][:, 2].min() for q in parts); parts = [kit.turn(q, (0, 0, -lo)) for q in parts] if thin or name == 'suitcase' else parts
    g = Gltf(name); pr = shape(g, kit.join(*parts), thin); m = kit.join(*parts); g.node(name, mesh=g.mesh(name, pr))
    if swing:
        i = g.node('pendulum', mesh=g.mesh('pendulum', shape(g, swing[0], ())), translation=(C3 @ swing[1]).tolist()); t = np.linspace(0, 2, 17, dtype='<f4'); a = .13 * np.sin(np.pi * t) / 2; g.j['animations'] = [dict(name='pendulum', samplers=[dict(input=g.acc(t, 'SCALAR', plain=True), output=g.acc(np.c_[np.sin(a), 0 * a, 0 * a, np.cos(a)].astype('<f4'), 'VEC4', plain=True), interpolation='LINEAR')], channels=[dict(sampler=0, target=dict(node=i, path='rotation'))])]
    g.write(OUT / 'props' / f'{name}.glb'); return dict(name=name, triangles=g.tri, size=[round(float(v), 3) for v in np.ptp(m['P'] @ C3.T, axis=0)])
def shape(g, m, thin):
    pr = []; key = m['M'][m['F'][:, 0], 0].astype(int) * 2 + (((m['M'][m['F'][:, 0], 3] == 1) & (m['M'][m['F'][:, 0], 0] == MID['china'])))
    for k in np.unique(key):
        mat = MATS[k // 2]; f = m['F'][key == k].ravel(); P, N, U, C, M = (m[q][f] for q in 'PNUCM'); fn = np.cross(P[1::3] - P[::3], P[2::3] - P[::3])
        q = P.astype(float) + (seedshift(M[:, 2].astype(float), MID[mat]) if mat not in ('china',) else 0); a = np.abs(P.max(0) - P.min(0)).argmax(); mt = J['mats'][MID[mat]]
        if mat in ('wood', 'doorwood'):      # the grain runs along the length of every board
            for w, o in ((1, [2, 1, 0]), (2, [0, 2, 1])): e = M[:, 3] == w; q[e] = q[e][:, o]; e3 = e[::3]; fn[e3] = fn[e3][:, o]
        uv = U * (2., 1.1) if mat == 'china' else boxuv(q.reshape(-1, 3, 3), fn, mt['tile']).reshape(-1, 2); fl = np.linalg.norm(fn, axis=1) > 1e-14; keep = fl.repeat(3); A = np.c_[P, unit(N), uv, C[:, :3] / 255.].astype('<f4')[keep]
        u, inv = np.unique(np.round(A, 6), axis=0, return_inverse=True); inv = inv.reshape(-1).astype('<u2' if len(u) < 65536 else '<u4'); ex = 1. if mat in LAMPS or mat == 'glass' or k & 1 else max(1., FA[MID[mat]].max()); col = np.clip(u[:, 8:11] * ex, 0, 1)
        at = dict(POSITION=g.acc((u[:, :3] @ C3.T).astype('<f4'), 'VEC3'), NORMAL=g.acc(unit(u[:, 3:6] @ C3.T).astype('<f4'), 'VEC3'), TEXCOORD_0=g.acc(u[:, 6:8].astype('<f4'), 'VEC2'))
        if mat not in LAMPS and mat != 'glass': at['COLOR_0'] = g.acc(np.c_[np.round(col * 65535), np.full(len(u), 65535)].astype('<u2'), 'VEC4', norm=True)
        g.tri += len(inv) // 3; g.ver += len(u); pr.append(dict(attributes=at, indices=g.acc(inv, 'SCALAR', idx=True), material=material(g, mat, bool(k & 1), mat in thin)))
    return pr
if __name__ == '__main__':
    R = lambda n: np.random.default_rng(n); L = [save('tea_cup', kit.turn(things.teacup(1., 3), (0, 0, .0)), ), save('teapot', things.teapot(1., 5))]
    gl, so = things.jar(.045, .13, 1., R(4), lid='brass', fill=(.55, (.62, .30, .10))); L.append(save('jar', gl, so))
    for i, (w, h, t, c) in enumerate(((.16, .24, .034, (.34, .055, .040)), (.13, .20, .026, (.095, .13, .070)), (.18, .27, .046, (.42, .22, .10)))): L.append(save(f'book_{i + 1}', kit.turn(things.book(w, h, t, c, 20 + i), (0, 0, t / 2))))
    for n, seeds in (('wall_lamp_down', range(20)), ('wall_lamp_up', range(20))):
        for s in seeds:
            if (R(s).random() < .6) == (n == 'wall_lamp_down'): L.append(save(n, *things.walllamp(1., R(s))[:3])); break
    L.append(save('chair', things.chair())); b = things.Bag(); things.door_panel(b, 0., .86, 0., 2.04, 0., 1.9, (1., 1., 1.), 9, panels=3, knob=(.79, 1.02), mat='doorwood'); L.append(save('door', *b.looks().values()))
    L.append(save('table_with_cloth', *things.tablecloth(.46, .74, .34, c=(.96, .96, .90)), thin=('cloth',))); L.append(save('umbrella', *things.umbrella((.92, .60, .10)), thin=('cloth',))); L.append(save('suitcase', things.suitcase()))
    L.append(save('small_key', more.key(1., 24, 8))); L.append(save('large_key', more.key(90., 72, 20, 'gilt'))); sh, st = more.curtain(); L.append(save('red_curtain', sh, st, thin=('velvet',))); ca, ha, bo = more.clock(); L.append(save('tall_clock', ca, ha, swing=(bo, np.array([-.02, 0, 1.52]))))
    L.append(save('candle', *more.candle())); L.append(save('ink_bottle', *more.ink())); L.append(save('open_book', more.book())); L.append(save('umbrella_boat', *more.boat(), thin=('cloth',)))
    json.dump(L, open(OUT / 'props/props.json', 'w'), indent=1); print(L)
