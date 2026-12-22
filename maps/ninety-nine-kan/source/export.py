"""python export.py [part of a file name ...] : film/pack and textures/ -> the GLB files of the map and props/. glTF 2.0 without required extensions, metres, y up."""
import json, pathlib, struct, subprocess, sys, tempfile, numpy as np
import light, house, pack
from kit import *
from parts import *
R = pathlib.Path(__file__).resolve().parent; MAP = R.parent; TX = MAP / 'textures'; SURF = json.loads((TX / 'surfaces.json').read_text())['surfaces']
FILES = dict(court_and_rooms=['court', 'gate', 'inner', 'rooms', 'hall'], gallery_and_small_rooms=['gallery', 'bowls', 'small'], under_floor_and_giant_room=['flue', 'giant'], well_and_last_rooms=['well', 'last'], throne=['throne'])
# how far the eye opens in each zone (the film does the same while it walks), and the light of the sky
OPEN = dict(court=2.2, gate=2.2, inner=2.7, rooms=0., hall=2.9, gallery=.7, bowls=.1, small=0., flue=3.2, giant=.8, well=2.6, last=.6, throne=3.1, line=.1); K_ = {z: round(2 ** e, 3) for z, e in OPEN.items()}
SKY = dict(well=(.0042, .0066, .0135), last=(.012, .021, .046)); WARM = np.array([1, .99, .95]); PAPER = np.array([1., .72, .40]); LAMP = np.array([5., 3.1, 1.35]); PIC = ('shelf1', 'shelf2', 'five', 'flowers', 'inkhills', 'chest', 'quilts', 'beam', 'coffer', 'dragons', 'plaque', 'throne', 'smear', 'smear2')
CONST = dict(brass=(.86, .60, .25), iron=(.42, .40, .38), ember=(1., .55, .2), flame=(1., .8, .45)); LEVEL = np.array([0, .12, .3, .55, .8, 1.])
class Glb:
    def __init__(s): s.b = bytearray(); s.J = dict(asset=dict(version='2.0', generator='source/export.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[]); s.mat = {}; s.tex = {}; s.lit = False
    def view(s, d, target=None): s.b += b'\0' * (-len(s.b) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(d), **(dict(target=target) if target else {}))); s.b += d; return len(s.J['bufferViews']) - 1
    def acc(s, a, typ, ct, target, norm=False, box=False): a = np.ascontiguousarray(a); s.J['accessors'].append(dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a) if typ != 'SCALAR' else a.size, type=typ, **(dict(normalized=True) if norm else {}), **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if box else {}))); return len(s.J['accessors']) - 1
    def picture(s, f):
        if f not in s.tex: s.J['images'].append(dict(name=f.split('.')[0], mimeType='image/png' if f.endswith('png') else 'image/jpeg', bufferView=s.view((TX / f).read_bytes()))); s.J['textures'].append(dict(sampler=0, source=len(s.J['images']) - 1)); s.tex[f] = len(s.J['textures']) - 1
        return dict(index=s.tex[f])
    def material(s, m, tint, level):
        key = (m, tuple(np.round(tint, 3)), round(float(level), 3))
        if key in s.mat: return s.mat[key]
        file, w, h, ro, re = SURF[m]; f = np.minimum(np.array(tint) * (1.2 if file == 'window_paper' else 1), 1.); f = np.array(CONST[m]) if m in CONST else f; f = np.array([.12, .07, .05]) if m == 'ember' and level < .3 else f; q = dict(name=m if not any(k[0] == m for k in s.mat) else f"{m}_{sum(k[0] == m for k in s.mat) + 1}", pbrMetallicRoughness=dict(baseColorFactor=[*np.round(f, 4).tolist(), 1], metallicFactor=1. if m in ('brass', 'iron') else 0., roughnessFactor=round(float(ro), 3)))
        p = q['pbrMetallicRoughness']
        if m in PIC: p['baseColorTexture'] = s.picture(file + ('.png' if m in ('throne', 'smear', 'smear2') else '.jpg')); q.update(alphaMode='MASK', alphaCutoff=.45) if m in ('throne', 'smear', 'smear2') else None
        else: p['baseColorTexture'] = s.picture(file + '_color.jpg'); q['normalTexture'] = dict(**s.picture(file + '_normal.jpg'), scale=round(float(re), 3)); (p.__setitem__('metallicRoughnessTexture', s.picture(file + '_orm.jpg')) if m not in ('brass', 'iron') else None)
        if m in ('throne', 'smear', 'smear2'): q['doubleSided'] = True
        if level > 0:
            e, k = dict(paper=(PAPER * np.array(tint) ** 1, 1), lamp=(LAMP / 5, 4), ember=(np.array([1., .45, .12]), 4), flame=(np.array([1., .5, .15]), 20))[m]; k = k * level if k > 1 else 1; e = e * (level if k == 1 else 1); g = max(1., e.max()); q['emissiveFactor'] = np.round(e / g, 4).tolist()
            if m in ('paper', 'lamp'): q['emissiveTexture'] = s.picture('window_paper_color.jpg')
            if k * g > 1.001: q['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=round(float(k * g), 2))); s.J['extensionsUsed'] = ['KHR_materials_emissive_strength']
        s.J['materials'].append(q); s.mat[key] = len(s.J['materials']) - 1; return s.mat[key]
    def mesh(s, name, prims):
        o = []
        for q in prims:
            t = len(q['p']); a = dict(POSITION=s.acc(np.stack([q['p'][:, 0], q['p'][:, 2], -q['p'][:, 1]], -1).astype('<f4'), 'VEC3', 5126, 34962, box=True), NORMAL=s.acc(np.stack([q['n'][:, 0], q['n'][:, 2], -q['n'][:, 1]], -1).astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=s.acc(q['u'].astype('<f4'), 'VEC2', 5126, 34962))
            if q['c'] is not None: a['COLOR_0'] = s.acc(np.c_[np.round(np.clip(q['c'], 0, 1) * 65535), np.full(t, 65535)].astype('<u2'), 'VEC4', 5123, 34962, True)
            o.append(dict(attributes=a, indices=s.acc(q['i'].astype('<u4' if t > 65535 else '<u2').ravel(), 'SCALAR', 5125 if t > 65535 else 5123, 34963), material=s.material(q['m'], q['tint'], q['level'])))
        s.J['meshes'].append(dict(name=name, primitives=o)); return len(s.J['meshes']) - 1
    def node(s, name, **k): s.J['nodes'].append(dict(name=name, **k)); return len(s.J['nodes']) - 1
    def save(s, f): s.b += b'\0' * (-len(s.b) % 4); s.J['buffers'] = [dict(byteLength=len(s.b))]; s.J = {k: v for k, v in s.J.items() if v != []}; j = json.dumps(s.J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); return f.stat().st_size
def split(q, zone, lit=True):
    """one piece -> a primitive for every surface and tint. q: p n u c (tint + strength) m i, and E, the light in the film"""
    T = q['i'].reshape(-1, 3).astype(np.int64); P, N = q['p'], q['n']; g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); l = np.linalg.norm(g, axis=1); T, g = T[l > 1e-12], g[l > 1e-12]; back = (g * N[T].sum(1)).sum(1) < 0; T[back] = T[back][:, ::-1]; out = []; turned = back.sum(); M = q['m'][T[:, 0]]
    for m in np.unique(M):
        nm = MATS[m]; t = T[M == m]; tint = np.maximum(q['c'][t][:, :, :3].mean(1), .004); lev = q['c'][t][:, :, 3].max(1) if nm in ('paper', 'lamp', 'ember', 'flame') else np.zeros(len(t)); lev = LEVEL[np.abs(lev[:, None] - LEVEL).argmin(1)]; todo = np.ones(len(t), bool)
        while todo.any():
            first = np.where(todo)[0]; L = lev[first[0]]; same = todo & (lev == L); c = np.median(tint[same], 0); c = tint[same][np.abs(np.log(tint[same] / c)).max(1).argmin()]; pick = same & (np.abs(np.log(tint / c)).max(1) < .32); todo &= ~pick; v, i = np.unique(t[pick], return_inverse=True); i = i.reshape(-1, 3); f = np.minimum(c, 1.); file, w, h, ro, re = SURF[nm]; u = q['u'][v] / (w, h) if w else q['u'][v]; u = u - np.floor(u.min(0)) if w else u; C = None
            if lit:
                E = q['E'][v] / np.pi; tv = q['c'][v]; r = tv[:, :3] / f
                if nm == 'paper': E = E * np.array([.80, .76, .66]) * r + PAPER * WARM * r * tv[:, 3:]
                elif nm == 'lamp': E = E * .7 + LAMP * WARM * tv[:, 3:] * .8
                elif nm == 'ember': E = E + np.array([7., 3.7, 1.1]) * tv[:, 3:] * 6
                elif nm == 'flame': E = np.array([34., 17., 5.]) * tv[:, 3:] * 6
                else: E = E * r
                C = 1 - np.exp(-1.5 * (min(K_[zone], 1.2) if nm == 'paper' else K_[zone]) * E)
            out.append(dict(p=P[v], n=N[v], u=u, c=C, m=nm, tint=np.minimum(c, 1.), level=float(L), i=i))
    return out, int(turned)
def simplify(prims, err):
    """err: allowed distance in metres per primitive"""
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); b = [np.uint32(len(prims)).tobytes()]
        for q, e in zip(prims, err): w = SURF[q['m']][1]; m = (w or 1.); A = np.c_[q['n'], q['u'] * m, np.sqrt(np.clip(q['c'], 0, 1)) if q['c'] is not None else np.zeros((len(q['p']), 3))].astype(np.float32); b += [np.array([len(q['p']), q['i'].size, 8], np.uint32).tobytes(), np.float32(e).tobytes(), (np.array([.025] * 3 + [.25 if w else 2.] * 2 + [.09] * 3, np.float32) * e / .0025).tobytes(), q['p'].astype(np.float32).tobytes(), A.tobytes(), q['i'].astype(np.uint32).tobytes()]
        (d / 'a').write_bytes(b''.join(b)); r = subprocess.run(['node', str(R / 'simplify.mjs'), str(d / 'a'), str(d / 'b')], capture_output=True, text=True)
        if r.returncode: print('  not simplified (npm install meshoptimizer):', r.stderr.strip().splitlines()[-1:] or ''); return prims
        print(r.stdout.rstrip()); z = np.fromfile(d / 'b', np.uint32); o = len(prims); res = []
        for k, q in enumerate(prims):
            i = z[o:o + z[k]].astype(np.int64); o += int(z[k])
            if len(i): v, i = np.unique(i, return_inverse=True); res.append(dict(q, p=q['p'][v], n=q['n'][v], u=q['u'][v], c=None if q['c'] is None else q['c'][v], i=i.reshape(-1, 3)))
        return res
def house_files(only):
    J, O = light.read(); (MAP / 'film/light_scale.json').write_text(json.dumps(K_)); parts = {p['name']: p for p in J['parts']}
    for f, zones in FILES.items():
        if only and not any(o in f for o in only): continue
        G = Glb(); L, E, own, turned = [], [], [], 0
        for p in J['parts']:
            if p['zone'] not in zones: continue
            q = O[p['name']]; q['E'] = q['w'] * WARM + q['s'] * np.array(SKY.get(p['zone'], (.030, .050, .105))); q['p'] = q['p'] - np.array(p.get('pivot', (0, 0, 0))); a, t = split(q, p['zone']); turned += t; L += a; own += [p['name']] * len(a); E += [.02 if p['zone'] == 'giant' else .007 if p['zone'] in ('court', 'inner', 'gate') else .003] * len(a)
        for q, n in zip(L, own): q['own'] = n
        print(f, len(L), 'primitives', turned, 'triangles turned round'); L = simplify(L, E)
        for z in zones:
            ch = []
            for p in J['parts']:
                if p['zone'] == z: pr = [q for q in L if q['own'] == p['name']]; k = dict(translation=[round(float(v), 5) for v in (p['pivot'][0], p['pivot'][2], -p['pivot'][1])]) if 'pivot' in p else {}; ch.append(G.node(p['name'], mesh=G.mesh(p['name'], pr), extras=dict(zone=z, **(dict(kan=p['kan']) if 0 < p['kan'] <= 100 else {})), **k)) if pr else None
            G.J['scenes'][0]['nodes'].append(G.node(z, children=ch))
        n = G.save(MAP / f'{f}.glb'); print('  ', round(n / 1e6, 1), 'MB', len(G.J['materials']), 'materials', sum(len(q['p']) for q in L), 'corners', len(G.b) // 1000, 'kB'); 
def props(only):
    def make(name, build, lit=None, err=.0004):
        if only and not any(o in 'props/' + name for o in only): return
        m = Mesh(); build(m); P, N, U, C, Mt, I = m.arrays(); q = dict(p=P, n=pack.whole(P, N, I), u=U, c=C, m=Mt, i=I.ravel()) if lit is None else lit; L, t = split(q, 'line', lit is not None); L = simplify(L, [err] * len(L)); G = Glb(); G.J['scenes'][0]['nodes'].append(G.node(name, mesh=G.mesh(name, L))); print('props', name, G.save(MAP / 'props' / f'{name}.glb') // 1000, 'kB', sum(len(x['i']) for x in L), 'triangles')
    (MAP / 'props').mkdir(exist_ok=True); S = (0, -1); w = 2.34
    make('bowl_of_porridge', lambda m: bowl(m, 0, 0, 0, .92, 7, spoon=40), err=.0002); make('bowl_empty', lambda m: bowl(m, 0, 0, 0, 0, 7, spoon=40), err=.0002); make('tray_table', lambda m: soban(m, 0, 0, 0)); make('paper_floor_lamp', lambda m: lantern(m, 0, 0, 0)); make('candle_stand', lambda m: candle(m, 0, 0, 0, 1., 1.35), err=.0002)
    for n, t, k, h, wd, ft, fd in (('screen_peony', 'flowers', 6, 1.42, 2.3, .12, .07), ('screen_ink_hills', 'inkhills', 6, 1.42, 2.3, .12, .07), ('screen_painted_shelves', 'shelf1', 4, 1.62, w, .20, .05), ('screen_five_peaks', 'five', 6, 3.05, 4.9, .22, .10)): make(n, lambda m: folding(m, (-wd / 2, 0), (wd / 2, 0), 0, S, t, n=k, h=h, foot=ft, fold=fd))
    make('blanket_chest', lambda m: chest(m, 0, 0, 0, S)); make('brazier', lambda m: brazier(m, 0, 0, 0)); make('jar_with_snow', lambda m: jar(m, 0, 0, 0, .75, (.21, .115, .072), n=24)); make('paper_door_leaf', lambda m: leaf(m, 0, .62, 0, 1.93, 0, -1, 'tti', 1., None, WOOD, .30, ring=1))
    if not only or any(o in 'props/room_module' for o in only): J, O = light.read(); q = O['line']; q['E'] = q['resp'].sum(1) * WARM; make('room_module', lambda m: None, q, .002)
if __name__ == '__main__': only = sys.argv[1:]; house_files(only); props(only)
