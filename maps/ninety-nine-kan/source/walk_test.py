"""python walk_test.py [route.json] : does a player (radius 0.25 m, 1.7 m tall, 0.55 m when crouching) get from the gate to the throne, and never through a wall?
Reads the boxes back from the collision GLB. Rays are then sent through the shapes one sees, along every step."""
import ctypes, json, pathlib, struct, sys, numpy as np
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
except Exception: pass
from plan import *
R = pathlib.Path(__file__).resolve().parent; MAP = R.parent; RAD, UP, LOW = .25, .36, .55
def boxes(skip=('lift0', 'lift1', 'lift2', 'royal', 'line')):
    d = (MAP / 'ninety_nine_kan_collision.glb').read_bytes(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); b = d[28 + n:]; O, S = [], []
    for g in J['nodes']:
        if 'children' not in g or g['name'] in skip: continue
        for c in g['children']:
            a = J['accessors'][J['meshes'][J['nodes'][c]['mesh']]['primitives'][0]['attributes']['POSITION']]; v = np.frombuffer(b, '<f4', a['count'] * 3, J['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1, 8, 3); v = np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1).astype(float)
            for q in v: O.append([*q.min(0), *q.max(0)]); S.append((q[4, 2], q[6, 2]))
    return np.array(O), np.array(S)
class Player:
    def __init__(s, B, p): s.B, s.S = B; s.flat = np.abs(s.S[:, 0] - s.S[:, 1]) < 1e-6; s.x, s.y, s.z = p; s.stuck = 0; s.low = 9.
    def push(s, x, y):
        B = s.B; near = s.flat & (B[:, 5] > s.z + UP) & (B[:, 2] < s.z + LOW) & (B[:, 0] < x + 1) & (B[:, 3] > x - 1) & (B[:, 1] < y + 1) & (B[:, 4] > y - 1); L = B[near]
        for it in range(4):
            if not len(L): break
            cx, cy = np.clip(x, L[:, 0], L[:, 3]), np.clip(y, L[:, 1], L[:, 4]); d = np.hypot(x - cx, y - cy); i = int(np.argmin(d))
            if d[i] >= RAD - 1e-6: break
            if d[i] > 1e-6: x, y = cx[i] + (x - cx[i]) / d[i] * RAD, cy[i] + (y - cy[i]) / d[i] * RAD
            else: q = L[i]; e = [x - q[0], q[3] - x, y - q[1], q[4] - y]; k = int(np.argmin(e)); x, y = (q[0] - RAD, y) if k == 0 else (q[3] + RAD, y) if k == 1 else (x, q[1] - RAD) if k == 2 else (x, q[4] + RAD)
        ok = not len(L) or np.hypot(x - np.clip(x, L[:, 0], L[:, 3]), y - np.clip(y, L[:, 1], L[:, 4])).min() > RAD - .02; return x, y, ok
    def floor(s, x, y, z):
        B = s.B; i = np.where((B[:, 0] < x + .08) & (B[:, 3] > x - .08) & (B[:, 1] < y + .08) & (B[:, 4] > y - .08))[0]; t = np.clip((y - B[i, 1]) / np.maximum(B[i, 4] - B[i, 1], 1e-6), 0, 1); h = s.S[i, 0] * (1 - t) + s.S[i, 1] * t; h = h[h <= z + UP]; return h.max() if len(h) else None
    def move(s, dx, dy):
        n = max(1, int(np.ceil(np.hypot(dx, dy) / .06)))
        for _ in range(n):
            x, y, ok = s.push(s.x + dx / n, s.y + dy / n)
            if not ok: s.stuck += 1; continue                                      # no room there: stay
            f = s.floor(x, y, s.z)
            if f is None: return False
            s.x, s.y, s.z = x, y, f
        B = s.B; c = B[(B[:, 0] < s.x + RAD) & (B[:, 3] > s.x - RAD) & (B[:, 1] < s.y + RAD) & (B[:, 4] > s.y - RAD) & (B[:, 2] >= s.z + LOW - 1e-6), 2]; s.room = c.min() - s.z if len(c) else 9.; s.low = min(s.low, s.room); return True
def sight():
    """the shapes one sees, for the rays"""
    import light; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; from kit import MATS
    J, O = light.read(); no = [MATS.index(k) for k in ('flame', 'smear', 'smear2')]; V, I, n = [], [], 0
    for q in J['parts']:
        if q['zone'] in ('line', 'linefar') or q.get('dyn') or q['name'] == 'wshell': continue
        p = O[q['name']]; i = p['i'].reshape(-1, 3).astype(np.int64); i = i[~np.isin(p['m'][i[:, 0]], no)]; V.append(p['p']); I.append(i + n); n += len(p['p'])
    s = rs.EmbreeScene(); TriangleMesh(s, np.concatenate(V).astype(np.float32), np.concatenate(I).astype(np.int32)); return s
def crossed(s, T):
    """steps T (n, 2, 3) that go through something"""
    d = T[:, 1] - T[:, 0]; L = np.linalg.norm(d, axis=1); k = L > 1e-4; h = s.run(T[k, 0].astype(np.float32), (d[k] / L[k, None]).astype(np.float32), output=1); return T[k][(np.asarray(h['primID']) >= 0) & (np.asarray(h['tfar']) < L[k])]
def main():
    B = boxes(); print(len(B[0]), 'boxes'); s = sight(); bad = 0
    if len(sys.argv) > 1:
        c = np.array(json.load(open(sys.argv[1]))['cam'])[:, :3]; q = [c[0]]
        for p in c:
            if np.hypot(*(p[:2] - q[-1][:2])) > .05: q.append(p)
        w = Player(B, (c[0][0], c[0][1], .07)); w.z = w.floor(w.x, w.y, .3); lag = []; T = []; kan = set()
        for p in q:
            for _ in range(3): o = (w.x, w.y, w.z); d = np.array(p[:2]) - (w.x, w.y); l = np.hypot(*d); d = d * min(1, .12 / max(l, 1e-6)); assert w.move(*d), ('no floor', o); e = min(.45, w.room * .7); T.append([[o[0], o[1], max(o[2], w.z) + e], [w.x, w.y, max(o[2], w.z) + e]])
            lag.append((np.hypot(p[0] - w.x, p[1] - w.y), *p, w.z)); [kan.add(n) for n, k in KAN.items() if abs(w.x - k['x']) < k['w'] / 2 and abs(w.y - k['y']) < k['d'] / 2]
        a = np.array(lag); i = a[:, 0].argmax(); far = a[a[:, 0] > .2]; X = crossed(s, np.array(T)); bad += len(X) + (a[-1, 0] > .1); print('film route', len(q), 'points, end', np.round((w.x, w.y, w.z), 2), 'farthest from the route %.2f m at' % a[i, 0], a[i, 1:].round(2), len(far), 'points over 0.2 m; lowest headroom %.2f m' % w.low, 'stops', w.stuck, '; steps through something one sees:', len(X)); print('  kan stood in:', len(kan), 'missing', sorted(set(KAN) - kan)); [print('   ', r.round(2)) for r in far[::max(1, len(far) // 12)]]; [print('   through', x.round(2).tolist()) for x in X[:12]]
    g = np.random.default_rng(5); T = []; n = 0; out = 0; lo = np.array([-14, -16]); hi = np.array([FX + GW / 2, T0 + TD + .3]); seen = set()
    for n0, k in list(KAN.items()):
        for r in range(3):
            w = Player(B, (k['x'], k['y'], k['z'])); w.x, w.y, ok = w.push(w.x, w.y); f = w.floor(w.x, w.y, w.z)
            if not ok or f is None: print('  no start in', n0); continue
            w.z = f; a = g.uniform(0, 6.28); start = (w.x, w.y, w.z)
            for t in range(700):
                if g.random() < .05: a = g.uniform(0, 6.28)
                o = (w.x, w.y, w.z)
                if not w.move(.12 * np.cos(a), .12 * np.sin(a)): out += 1; print('  no floor', np.round(o, 2)); break
                if np.hypot(w.x - o[0], w.y - o[1]) < .03: a = g.uniform(0, 6.28)
                e = min(.45, w.room * .7); z = max(o[2], w.z) + e; T.append([[o[0], o[1], z], [w.x, w.y, z]]); n += 1
                if not (lo[0] < w.x < hi[0] and lo[1] < w.y < hi[1]) or w.z < -.05: out += 1; print('  outside', np.round((w.x, w.y, w.z), 2)); break
    X = crossed(s, np.array(T)); print('random walks', n, 'steps; left the house', out, '; steps through something one sees', len(X)); K_ = {tuple(np.round(x[0], 0)) for x in X}; [print('   ', x.round(2).tolist()) for x in X[::max(1, len(X) // 25)]]; print('OK' if not (bad + out + len(X)) else 'NOT OK')
if __name__ == '__main__': main()
