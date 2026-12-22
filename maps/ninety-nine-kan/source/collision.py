"""python collision.py : boxes a player bumps into and stands on -> ninety_nine_kan_collision.glb and film/collision.json. x east, y north, z up here; the glTF file is y up.
The walls, posts and things are caught while house.py builds them; what is built in a turned or scaled frame is written down below."""
import json, pathlib, struct, numpy as np
import house, parts
from kit import Mesh
from plan import *
R = pathlib.Path(__file__).resolve().parent; MAP = R.parent; B = []                    # name, group, (x0,y0,z0,x1,y1,z1), slope or None
def box(name, x0, y0, z0, x1, y1, z1, group='', slope=None): B.append([name, group, [round(float(v), 4) for v in (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))], slope])
T = .06; DIRECT = ('court', 'rooms', 'hall', 'gallery', 'bowls', 'last', 'line'); now = ['']
def wallbox(name, a, b, z0, z1, group='', t=T): d = np.abs(np.subtract(b, a)); box(name, min(a[0], b[0]) - (t if d[0] < .01 else 0), min(a[1], b[1]) - (t if d[1] < .01 else 0), z0, max(a[0], b[0]) + (t if d[0] < .01 else 0), max(a[1], b[1]) + (t if d[1] < .01 else 0), z1, group)
def doorway(name, a, b, z0, z1, ow, top, group='', t=T):
    a, b = np.asarray(a, float), np.asarray(b, float); e = (b - a) / np.linalg.norm(b - a); c = (a + b) / 2
    wallbox(name + '_a', a, c - e * ow / 2, z0, z1, group, t); wallbox(name + '_b', c + e * ow / 2, b, z0, z1, group, t); wallbox(name + '_top', c - e * ow / 2, c + e * ow / 2, z0 + top, z1, group, t)
def catch():
    """run the builders of the house with ears on"""
    keep = {k: getattr(house, k) for k in ('wall', 'post', 'soban', 'lantern', 'chest', 'folding', 'desk', 'brazier', 'jar', 'candle')}; stones = []; st = Mesh.stone
    def size(m, f, *a, **k): n = len(m.P); m.arrays() if False else None; r = f(m, *a, **k); P = np.concatenate(m.P[n:]); return r, P.min(0), P.max(0)
    def wall(m, a, b, z0, inside, kind, **k):
        if now[0] in DIRECT:
            h = k.get('h', H); g = 'line' if now[0] == 'line' else ''; nm = f'{now[0]}_wall'
            if kind == 'open': doorway(nm, a, b, z0, z0 + h, k.get('ow', 1.35), 1.95, g)
            else: wallbox(nm, a, b, z0, z0 + max(h, 2.35), g)
        return keep['wall'](m, a, b, z0, inside, kind, **k)
    def post(m, x, y, z0, z1, r=.10, *a, **k):
        if now[0] in DIRECT and z0 < FL + 1: box(f'{now[0]}_post', x - r, y - r, max(z0, -.1), x + r, y + r, z1, 'line' if now[0] == 'line' else '')
        return keep['post'](m, x, y, z0, z1, r, *a, **k)
    def thing(nm):
        def f(m, *a, **k):
            r, lo, hi = size(m, keep[nm], *a, **k); g = nm
            if now[0] == 'giant': s = GS; o = np.array([FX, G0 + GW / 2, 0]); lo, hi = lo * s + o, hi * s + o
            if now[0] == 'giant' and nm == 'soban': return r                          # a table to walk under, see below
            if nm in ('soban', 'desk'): hi[2] = max(hi[2], lo[2] + .42)
            if nm == 'brazier': hi[2] = lo[2] + .42
            if now[0] == 'line': return r
            box(f'{now[0]}_{nm}', *lo, *hi); return r
        return f
    def stone(s, poly, z0, z1, *a, **k):
        if now[0] == 'flue': p = np.asarray(poly); stones.append([*p.min(0), z0, *p.max(0), float(np.max(z1))])
        return st(s, poly, z0, z1, *a, **k)
    for k in keep: setattr(house, k, dict(wall=wall, post=post).get(k) or thing(k))
    Mesh.stone = stone
    try:
        for z, f in house.ZONES.items(): now[0] = z; house.P_.clear(); f()
    finally: [setattr(house, k, v) for k, v in keep.items()]; Mesh.stone = st
    S = np.array(stones); 
    while len(S): c = (S[:, :2] + S[:, 3:5]) / 2; d = np.abs(c - c[0]).max(1) < .25; q = S[d]; box('flue_pier', *q[:, :3].min(0) - [0, 0, .1], *q[:, 3:].max(0)); S = S[~d]
def main():
    B.clear(); catch(); v = lambda n: KAN[n]
    # outside
    box('snow', -14, -16, -.5, 24, 15.3, .07); box('gate_floor', -1.5, -1.35, -.5, 1.5, 1.35, .12); box('gate_sill', -1.5, -.08, 0, 1.5, .08, .26); box('gate_head', -1.5, -.1, 2.75, 1.5, .1, 3.55)
    for s in (-1, 1): box('gate_leaf', s * .97, .06, 0, s * 1.40, 1.34, 2.74); box('range', s * 1.40, -1.5, 0, s * 12.5, 1.5, 3.2); box('border', s * 13, -16, 0, s * 13.3, 1.5, 5); box('border', s * 12.5, -1.5, 0, s * 13.3, 1.5, 5)
    box('border', -13.3, -15.3, 0, 13.3, -15, 5); box('border', 12.4, 1.3, 0, 24, 1.5, 5); box('yard_wall', -8.4, 1, 0, -8.02, 12.2, 2.1); box('yard_wall', 23.52, 1, 0, 23.9, 15.2, 2.1)
    box('border', -8.3, 10.6, 0, -6.76, 12.7, 5); box('border', 22.96, 10.6, 0, 23.8, 12.7, 5); box('foundation', -6.9, 10.72, -.1, 23.2, 11.35, .12); box('stone', -.75, 10.25, -.1, .75, 10.95, .32); box('veranda', -6.75, 11.02, 0, 22.95, 12.6, FL); box('veranda_roof', -7.6, 9.8, FL + 2.5, 23.9, 12.6, FL + 2.6)
    box('tree', 6.72, 5.22, 0, 7.12, 5.58, 3); box('house_wall', -6.75, 12.6, 0, 20.25, 15.38, FL + 2.6)                  # closed rooms of the main house
    # the court of the jars
    box('snow', -7.2, 15.3, -.5, 20.3, 26, .08); box('jar_stand', -.9, 17, -.1, 11.6, 22.5, .33); box('yard_wall', -7.2, 14, 0, -6.82, 33, 2.4); box('border', -7, 23.8, 0, -1.9, 24, 5); box('border', 7.3, 23.8, 0, 20.2, 24, 5)
    box('hall_stone', -1.9, 22.55, -.1, 7.3, 23.5, .30); box('hall_stone', -1.9, 23.2, -.1, 7.3, 31.5, .35); box('border', -2.1, 23.45, 0, -1.4, 31.5, 5); box('border', 6.8, 23.45, 0, 7.4, 26, 5)
    # rooms, hall, painted shelves, ten bowls
    def room(nm, x0, y0, x1, y1, h=H): box(nm + '_floor', x0, y0, 0, x1, y1, FL); box(nm + '_ceiling', x0, y0, FL + h, x1, y1, FL + h + .1)
    room('rooms_east', 20.25, 12.6, 22.95, 28.8); room('rooms_north', 6.75, 26.1, 20.25, 28.8); room('hall', -1.35, 23.3, 6.75, 31.5, 3.3); room('gallery', -1.35, 31.5, 1.35, 58.5); room('bowls', 1.35, 55.8, 31.05, 58.5)
    for i in range(3): x = -1.35 + (i + .5) * K; box(f'lift{i}', x - (K - .3) / 2, 23.27, FL, x + (K - .3) / 2, 23.35, FL + 2.34, f'lift{i}')
    box('hall_front', -1.35, 23.33, FL + 2.35, 6.75, 23.47, FL + 3.1)
    # smaller and smaller: walls in the frame of every room
    wallbox('small_wall', (31.05, 55.8), (31.05, 58.5), 0, FL + H); wallbox('small_wall', (28.35, 55.8), (31.05, 55.8), 0, FL + H); prev = K
    for n in range(51, 59):
        r = v(n); s = r['s']; g = r['w'] / 2; y0, y1 = r['y'] - g, r['y'] + g; e = Y0 - .10 if n == 58 else y1
        box('small_floor', FX - prev / 2, y0, 0, FX + prev / 2, e, FL); box('small_ceiling', FX - g, y0, FL + H * s, FX + g, y1, FL + H); doorway('small_wall', (FX - prev / 2, y0), (FX + prev / 2, y0), FL, FL + H * prev / K, 1.35 * s, 1.95 * s, t=T * s); prev = r['w']
        for sx in (-1, 1): wallbox('small_wall', (FX + sx * g, y0), (FX + sx * g, y1), 0, FL + H * s, t=T * s)
    s = v(58)['s']; hw = .62 * s; g = v(58)['w'] / 2
    # under the floor. The slope is a little steeper than the one you see, so that a body of 0.55 m fits
    for sx in (-1, 1): box('flue_mouth', FX + sx * hw, Y0 - .05 * s - .01, -.3, FX + sx * 3.3, Y0 + .55, FL + H)
    box('flue_mouth_top', FX - hw, Y0 - .05, FL + .56, FX + hw, Y0 + .75, FL + H); box('flue_ramp', FX - hw, Y0 - .10, -.3, FX + hw, Y0 + .50, FL, slope=[FL, .02]); box('flue_floor', FX - 3.2, Y0 + .3, -.3, FX + 3.2, G0 - .7, .02); box('flue_ceiling', FX - 3.2, Y0 + .75, .70, FX + 3.2, G0 - .7, 1.)
    for sx in (-1, 1): box('flue_wall', FX + sx * 3.14, Y0 + .4, -.3, FX + sx * 3.4, G0, .8)
    # one kan for something else
    h = H * GS; X = GW / 2; box('giant_floor', FX - X, G0 - .72, -.3, FX + X, G1 + .7, 0); box('giant_ceiling', FX - X, G0, h, FX + X, G1, h + .5)
    for sx in (-1, 1): box('giant_wall_s', FX + sx * .45, G0 - .7, 0, FX + sx * X, G0 + .7, h); box('giant_wall_n', FX + sx * .45, G1 - .7, 0, FX + sx * X, G1 + .1, h); box('giant_sill_n', FX + sx * .45, G1 + .1, 0, FX + sx * X, G1 + .7, 1.4)
    box('giant_hole_s', FX - .45, G0 - .7, .62, FX + .45, G0 + .7, h); box('giant_hole_n', FX - .45, G1 - .7, .62, FX + .45, G1 + .1, h); box('giant_hole_n', FX - .45, G1 + .1, .62, FX + .45, G1 + .7, 1.4)
    for sx in (-1, 1): box('giant_wall', FX + sx * (X - .7), G0, 0, FX + sx * (X + .7), G1, h)
    for sx in (-1, 1): [box('giant_post', FX + sx * X - 1.4, y - 1.4, 0, FX + sx * X + 1.4, y + 1.4, h) for y in (G0, G1)]
    box('giant_cushion', FX + (-1.02 - .3) * GS, G0 + X + (.10 - .3) * GS, 0, FX + (-1.02 + .3) * GS, G0 + X + .4 * GS, .95); cx, cy = FX - .52 * GS, G0 + X + .10 * GS
    for i in range(4): t = np.pi / 4 + i * np.pi / 2; x, y = cx + 2.75 * np.cos(t), cy + 2.75 * np.sin(t); box('giant_table_leg', x - .36, y - .36, 0, x + .36, y + .36, 3.6)
    for i in range(28): t = (i + np.array([0, 1])) / 28 * 2 * np.pi; x, y = cx + 2.17 * np.cos(t), cy + 2.17 * np.sin(t); box('giant_table_ring', x.min() - .10, y.min() - .10, .5, x.max() + .10, y.max() + .10, .75)
    box('giant_table_top', cx - 2.9, cy - 2.9, 3.6, cx + 2.9, cy + 2.9, 4.1)
    # the well
    a, b = WA - .05, WA + WV; box('well_snow', FX - WA, WC - WA + .35, -.3, FX + WA, WC + WA, .08); box('well_snow', FX - WA, WC - WA, -.3, FX - .9, WC, .08); box('well_snow', FX + .9, WC - WA, -.3, FX + WA, WC, .08); box('well_stone', FX - .7, WC + WA - .95, -.1, FX + .7, WC + WA - .2, .33); box('well_floor_n', FX - b, WC + a, 0, FX + b, WC + b, FL)
    for sx in (-1, 1): box('well_floor', FX + sx * a, WC - b, 0, FX + sx * b, WC + b, FL); box('well_floor_s', FX + sx * .5, WC - b - .1, 0, FX + sx * a, WC - a, FL); box('well_wall', FX + sx * b - .06, WC - b, 0, FX + sx * b + .06, WC + b, FL + WH)
    box('crawl_floor', FX - .5, G1 + .5, -.3, FX + .5, WC - WA, 0); box('crawl_floor', FX - .9, WC - WA, -.3, FX + .9, WC - WA + .4, 0); box('crawl_top', FX - .5, WS - .1, .60, FX + .5, WC - a, FL); box('well_wall_s', FX - b, WS - .1, FL, FX + b, WS + .06, FL + WH); doorway('well_wall_n', (FX - b, WE), (FX + b, WE), FL, FL + WH, 1.25, 2.0)
    for i in range(4):
        for x, y in ((-WA + i * K, -WA), (-WA + i * K, WA), (-WA, -WA + i * K), (WA, -WA + i * K)): box('well_post', FX + x - .1, WC + y - .1, 0, FX + x + .1, WC + y + .1, FL + WH)
    for (x0, y0, x1, y1) in ((-b, -b, b, -a), (-b, a, b, b), (-b, -b, -a, b), (a, -b, b, b)): box('well_gallery', FX + x0, WC + y0, FL + WH - .2, FX + x1, WC + y1, FL + WH)
    # the last rooms and the hundredth
    room('last', FX - K / 2, WE, FX + K / 2, T0); doorway('last_wall_n', (FX - K / 2, T0), (FX + K / 2, T0), FL, FL + H, 1.5, 1.95); box('royal', FX - .75, T0 - .01, FL, FX + .75, T0 + .05, FL + 1.95, 'royal')
    z = FL; x0, x1, y1 = FX - TW / 2, FX + TW / 2, T0 + TD; box('throne_floor', x0, T0, 0, x1, y1, z); box('throne_ceiling', x0, T0, z + 9.6, x1, y1, z + 9.8); doorway('throne_wall_s', (x0, T0), (x1, T0), z, z + 9.6, 1.5, 1.95, t=.09); wallbox('throne_wall', (x0, y1), (x1, y1), z, z + 9.6); [wallbox('throne_wall', (x, T0), (x, y1), z, z + 9.6, t=.1) for x in (x0, x1)]
    for x in (FX - 9.6, FX - 3.9, FX + 3.9, FX + 9.6):
        for y in (3.6, 8.9, 14.2, 19.5): box('throne_column', x - .42, T0 + y - .42, z, x + .42, T0 + y + .42, z + 7.2)
    yc = T0 + 19.6
    for w, d, h1 in ((7.4, 5.6, .34), (6.6, 4.9, .66), (5.9, 4.3, .96)): box('dais', FX - w / 2, yc - d / 2, z, FX + w / 2, yc + d / 2, z + h1)
    for k in range(4): box('dais_step', FX - .95, yc - 2.8 - .32 * (4 - k), z, FX + .95, yc - 2.0, z + .24 * (k + 1))
    zd = z + .96; yt = yc + .62; box('throne', FX - .86, yt - .62, zd, FX + .86, yt + .06, zd + 1.8); [box('canopy_post', FX + s * 2.7 - .1, y - .1, zd, FX + s * 2.7 + .1, y + .1, zd + 4) for s in (-1, 1) for y in (yc - 1.95, yc + 1.95)]
    # one room of the endless line; the origin is the middle of its floor
    g = K / 2; box('line_floor', -g, -g, -.6, g, g, 0, 'line'); box('line_ceiling', -g, -g, H, g, g, H + .1, 'line')
    write()
def write():
    """boxes that share a name and a group become one node; every box keeps its own eight corners in the order below"""
    N = {}; seen = {}
    for nm, g, b, s in B: N.setdefault((g, nm), []).append((b, s))
    F = np.array([[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4], [2, 6, 3], [3, 6, 7], [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]]); blob = b''; J = dict(asset=dict(version='2.0', generator='source/collision.py'), scene=0, scenes=[dict(name='collision', nodes=[])], nodes=[], meshes=[], buffers=[], bufferViews=[], accessors=[], materials=[dict(name='collision', pbrMetallicRoughness=dict(baseColorFactor=[.6, .6, .6, 1], metallicFactor=0, roughnessFactor=1))]); groups = {}
    for (g, nm), L in N.items():
        P, I = [], []
        for k, (b, s) in enumerate(L):
            c = np.array([[b[3 * (i & 1)], b[1 + 3 * (i >> 1 & 1)], b[2 + 3 * (i >> 2 & 1)]] for i in range(8)])
            if s: c[[4, 5], 2] = s[0]; c[[6, 7], 2] = s[1]
            P.append(c); I.append(F + 8 * k)
        P = np.concatenate(P); P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], -1).astype('<f4'); I = np.concatenate(I).astype('<u4' if len(P) > 65535 else '<u2'); o = len(blob); blob += P.tobytes(); o2 = len(blob); blob += I.tobytes(); blob += b'\0' * (-len(blob) % 4); n = len(J['meshes']); a = len(J['accessors'])
        J['bufferViews'] += [dict(buffer=0, byteOffset=o, byteLength=P.nbytes, target=34962), dict(buffer=0, byteOffset=o2, byteLength=I.nbytes, target=34963)]; J['accessors'] += [dict(bufferView=2 * n, componentType=5126, count=len(P), type='VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=2 * n + 1, componentType=5125 if I.itemsize == 4 else 5123, count=I.size, type='SCALAR')]
        J['meshes'].append(dict(name=nm, primitives=[dict(attributes=dict(POSITION=a), indices=a + 1, material=0)])); J['nodes'].append(dict(name=nm, mesh=n)); groups.setdefault(g, []).append(n)
    for g, L in groups.items():
        J['nodes'].append(dict(name=g or 'house', children=L, **(dict(translation=[FX, FL, -(T0 - K / 2)], extras=dict(note='room 0 of the endless line. Leave this node out while the house stands')) if g == 'line' else {}))); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f = MAP / 'ninety_nine_kan_collision.glb'; f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    (MAP / 'film/collision.json').write_text(json.dumps(dict(note='x east, y north, z up, metres. box: x0 y0 z0 x1 y1 z1. slope: height at y0 and at y1. group lift0-2 and royal: only while that door is shut. group line: one room of the endless line around its own origin', boxes=[[nm, g, b, *([s] if s else [])] for nm, g, b, s in B]), separators=(',', ':'))); print(len(B), 'boxes', len(N), 'nodes', f.stat().st_size, 'bytes')
if __name__ == '__main__': main()
