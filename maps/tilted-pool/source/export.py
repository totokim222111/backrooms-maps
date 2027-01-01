"""python tilt.py : the tilted pool -> the files of this map"""
import sys, os, json, pathlib, numpy as np
K = F_ = pathlib.Path(__file__).resolve().parent; OUT = K.parent; WORK = K / 'work'; sys.path[:0] = [str(K)]; os.chdir(F_)
from pack import *; import mats, rooms, things, dim as D, story as S; WORK.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True); L = Look(OUT); M = mats.M
def look():
    top = {}
    for q in M.values():
        if q['tex'] >= 0 and max(q['emis']) == 0: top[q['tex']] = max(top.get(q['tex'], 1.), max(q['c']))
    for f, N, z in (('color', mats.TEX, ''), ('normal', mats.TEX, '_normal'), ('asset', mats.ASSET, '')):
        a = np.load(f'tex/{f}.npy', mmap_mode='r'); [L.picture(n + z, np.asarray(q)[::-1, :, :3], 2048 if f == 'asset' else 1024, 90, not z, top.get(i, 1.) if f == 'color' else 1.) for i, (n, q) in enumerate(zip(N, a))]
    for n, q in M.items(): look_(n, q)
def look_(n, q):
        top = {}
        for a in M.values():
            if a['tex'] >= 0 and max(a['emis']) == 0: top[a['tex']] = max(top.get(a['tex'], 1.), max(a['c']))
        for i, n_ in enumerate(mats.TEX): L.gain[n_] = top.get(i, 1.)
        t = mats.TEX[q['tex']] if q['tex'] >= 0 else mats.ASSET[q['asset']] if q['asset'] >= 0 else None; k = {1: 'glass', 7: 'drop', 8: 'water'}.get(q['kind']); glow = np.array(q['emis'], float) * mats.EMK.get(n, 1.) * (2. if t else 1.)
        L.add(n, q['c'], q['rough'], q['metal'], glow, t, mats.TEX[q['nrm']] + '_normal' if q['nrm'] >= 0 else None, q['s'] if q['s'] > 0 else None, 1., k, q['f0'], deep=[.045, .40, .42] if k == 'water' else None, see=.35 if k == 'water' else None)
def direct(p, n, La):
    """light of flat lamps on places, E / pi, nothing in between"""
    e = np.zeros((len(p), 3))
    for c, a, b, Le in np.asarray(La, float).reshape(-1, 4, 4)[..., :3]:
        k = np.cross(a, b); ar = np.linalg.norm(k); k /= ar
        for u in (-.5, .5):
            for v in (-.5, .5): d = c + a * u + b * v - p; r2 = np.maximum((d * d).sum(1), .02); w = d / np.sqrt(r2)[:, None]; e += Le * (ar * np.maximum((w * n).sum(1), 0) * np.maximum(-(w @ k), 0) / r2 / np.pi)[:, None]
    return e
def mend(r, d, q3, La):
    """the two long walls were drawn with their face outwards and got no light of their own: turned round, lit by the lamps of the room and by what the walls next to them send back"""
    l = q3.sum(0); R = D.W(r)[:3, :3]; x = D.loc(r, d['v'])[:, 0]; nx = d['n'] @ R[:, 0]; bad = ((np.abs(x + D.XU[r]) < .01) & (nx < -.9)) | ((np.abs(x - D.XD[r]) < .01) & (nx > .9)); used = np.zeros(len(x), bool); used[d['i'].ravel()] = True; bad &= used; dk = used & ~bad & (l.sum(1) < (.012 if r < 19 else .12) * np.median(l[used].sum(1))); i = np.flatnonzero(dk); a, b_ = direct(d['v'][i], d['n'][i], La).sum(1), direct(d['v'][i], -d['n'][i], La).sum(1); bad[i[(b_ > a * 3) & (b_ > .02)]] = True
    if r > 18: q = D.loc(r, d['v']); low = used & (q[:, 2] < -.3); c = (d['v'][low].min(0) + d['v'][low].max(0)) / 2; out = ((c - d['v']) * d['n']).sum(1) < 0; bad |= low & dk & out & (np.abs(d['n'] @ R[:, 2]) < .5)
    if not bad.any(): return d, l, 0, 0.
    from scipy.spatial import cKDTree; d = {**d, 'n': d['n'].copy()}; d['n'][bad] *= -1; good = used & ~bad & (l.sum(1) > .01) & (np.abs(d['n'] @ R[:, 2]) < .5) & (D.loc(r, d['v'])[:, 2] > .1); k = np.flatnonzero(good); t = cKDTree(d['v'][k]); w, j = t.query(d['v'][bad], min(24, len(k))); w = 1 / (w ** 2 + .6); b = (q3[0][k][j] * w[..., None]).sum(1) / w.sum(1)[:, None]; l = l.copy(); l[bad] = direct(d['v'][bad], d['n'][bad], La) + b
    test = k[np.linspace(0, len(k) - 1, 300).astype(int)]; a = direct(d['v'][test], d['n'][test], La).mean(); c = float(a / max(q3[2][test].mean(), 1e-6)); l[bad] = (l[bad] - b) / max(c, 1.) + b; return d, l, int(bad.sum()), round(c, 2)
def stairs(r, d, l):
    """the door sills of the round pipe lie 75 cm over its bottom: two steps of tiles at each end, so that one can walk through"""
    if r != 13: return []
    from kit import Mesh; from scipy.spatial import cKDTree; B = Mesh()
    for s_ in (0, 1):
        for k, (a, b, h) in enumerate(((0., .34, -.25), (.34, .68, -.50))): a, b = (a, b) if not s_ else (D.LEN[r] - b, D.LEN[r] - a); B.box((-.62, a, -.80), (.62, b, h), 'ta', step=.3, drop='z-')
    e = B.done(); W = D.W(r); v = e['v'] @ W[:3, :3].T + W[:3, 3]; assert np.allclose(D.loc(r, v), e['v'], atol=1e-3), (D.loc(r, v)[:2], e['v'][:2]); n = e['n'] @ W[:3, :3].T; ok = np.flatnonzero(l.sum(1) > .02); t = cKDTree(np.c_[d['v'][ok], d['n'][ok] * .8]); w, j = t.query(np.c_[v, n * .8], 12); w = 1 / (w ** 2 + .02); e = {**e, 'v': v, 'n': n}; return [weld(p) for p in split(e, mats.NAMES, (l[ok][j] * w[..., None]).sum(1) / w.sum(1)[:, None])]
def main():
    look() if not (OUT / 'textures/signs.jpg').exists() else [look_(n, q) for n, q in M.items()]; q_ = np.load('data/lit.npy').reshape(-1, 4); lit = np.stack([un9(q_[:, k]) for k in range(3)]); nl = 0; Z, V = [], []; TM = {n: split(things.mesh(n).done(), mats.NAMES) for n in things.NAMES_ if n != 'drop'}; only = [int(a) for a in sys.argv[1:]]
    for r in range(D.N):
        M_, La = rooms.build(r); n = len(M_.done()['v']); q3 = lit[:, nl:nl + n]; nl += n + 4
        if only and r not in only: Z.append(None); continue
        lo, hi = M_.v[0].min(0), M_.v[0].max(0); d, l, nb, chk = mend(r, M_.done(), q3, La); md = np.median(l[l.sum(1) > .01], 0) * .16; l = np.maximum(l, md * (r > 18)); print('   wall corners lit anew', nb, 'my light / baked light elsewhere', chk); lev = float(D.LEV[r]); G = Map(L); name = f'room_{r:02d}'; P = [weld(p) for p in split(d, mats.NAMES, l)] + stairs(r, d, l); A = np.concatenate([p['v'] for p in P]); lo, hi = A.min(0), A.max(0)
        from kit import Mesh; W_ = Mesh(); W_.panel((lo[0] - .2, D.Y0[r] - .02, lev), np.array([1, 0, 0]) * (hi[0] - lo[0] + .4), np.array([0, 1, 0]) * (D.LEN[r] + .04), 'water', (1, 1, 1), 2.); G.node(name=name, mesh=G.solid(name, P)); G.node(name=f'water_{r:02d}', mesh=G.solid(f'water_{r:02d}', split(W_.done(), mats.NAMES))); amb = np.median(l[l.sum(1) > .01], 0); t1 = (S.IN[r + 1] - .6 if r + 1 in S.IN else 340.) if r in S.IN else S.END - 1
        # loose things where they come to rest
        nt = 0; ids = {}; keep = []
        if r < 19:
            nm, mt, tint, rm = S.things(t1); nm = [things.NAMES_[k] if not isinstance(k, str) else k for k in nm]
            for k in range(len(nm)):
                if rm[k] != r or nm[k] == 'drop': continue
                m = np.asarray(mt[k], float); p = D.loc(r, m[:3, 3])
                if not (-D.XU[r] - .3 < p[0] < D.XD[r] + .3 and -.2 < p[1] < D.LEN[r] + .2): continue
                ids[nm[k]] = ids.get(nm[k]) if nm[k] in ids else G.solid(nm[k], TM[nm[k]]); i = np.argmin(((d['v'] - m[:3, 3]) ** 2).sum(1) + 1e3 * (l.sum(1) < .02)); G.node(name=f'{nm[k]}_{nt}', mesh=ids[nm[k]], matrix=[round(float(x), 6) for x in turn(m).T.ravel()], extras=dict(light=r3(np.clip(l[i] * .5 + amb * .5, .02, 6)))); nt += 1; keep.append((nm[k], m))
        G.save(OUT / f'{name}.glb'); solid = [(p['v'], p['i']) for p in P if p['mat'] not in ('glass', 'ulamp', 'num', 'sign')]; solid += [(np.concatenate([p['v'] for p in TM[n]]) @ m[:3, :3].T + m[:3, 3], np.concatenate([p['i'] + sum(len(x['v']) for x in TM[n][:j]) for j, p in enumerate(TM[n])])) for n, m in keep if n in ('chair', 'lounger')]; collision(solid, OUT / f'{name}_collision.glb', name, WORK / f'c{r}', .012, .3)
        t_ = np.clip((S.IN[r] + t1) / 2 if r in S.IN else 400., 0, S.END); mid_ = D.w(r, np.clip(.5, -1, 1), D.LEN[r] * .5, 1.5); Z.append(dict(name=f'{r * 5}°', file=f'{name}.glb', collision=f'{name}_collision.glb', box=[r3(np.min([up(lo), up(hi)], 0) - .05), r3(np.max([up(lo), up(hi)], 0) + .05)], inside=[[r3([-99, -99, -(D.Y1[r] + D.WALL)]), r3([99, 99, -(D.Y0[r] - D.WALL)])]], sees=[k for k in range(r - 3, r + 4) if 0 <= k < D.N and k != r], exposure=round(float(S.expo(t_)) if r in S.IN else 1.1, 3), sat=1.06, ambient=r3(amb), fog=dict(colour=r3(np.array((.55, .66, .68)) * np.clip(amb.mean() * 1.2, .05, 1)), density=.005), water=round(lev, 3), ripple=.03, caustic=1., turned=r * 5, lamps=[dict(at=r3(up(c)), colour=r3(e), size=round(float(np.sqrt(4 * np.linalg.norm(a) * np.linalg.norm(b) / np.pi)), 3)) for c, a, b, e in np.asarray(La, float).reshape(-1, 4, 4)[..., :3]], probes=[r3(up(D.w(r, x, D.LEN[r] * y, 1.6))) for x, y in ((.3, .5), (min(D.XD[r] * .5, 8.), .5), (-D.XU[r] * .5, .5))]))
    assert nl == lit.shape[1]
    if only: return
    for r, x, y, lx, ly, lz in ((0, 0, .6, 1.5, 6, -.3), (3, 0, .8, 3, 6, 0), (6, -.4, 1., 2.5, 6, .4), (7, 0, .8, 4, 5, .2), (9, .3, .9, 1.2, 6, 1.), (12, .2, 1.5, 7, 8, -1.), (14, .2, 1., 6, 6, .2), (18, .1, 1., 4, 5, 0), (24, 0, 1., 1.5, 6, .3)):
        V.append(dict(name=f'{r * 5}°', zone=r, at=r3(up(D.w(r, x, y, .05))), look=r3(up(D.w(r, lx, ly, 1.2 + lz) - D.w(r, x, y, 1.6)))))
    T = np.arange(0, S.END, .25); R_ = []
    for t in T: p, x, u, f = S.eye(float(t)); R_.append(r3(up(p)) + r3(up(f), 4) + r3(up(u), 4) + [round(float(np.tan(np.radians(S.fov(t) / 2))), 4)])
    (OUT / 'film_path.json').write_text(json.dumps(dict(step=.25, tan=.75, rows=R_, zones=[int(D.room_at(-q[2])) for q in R_]), separators=(',', ':')))
    J = dict(name='tilted-pool', title='The Tilted Pool', walker='rooms', units='metres, Y up', light=dict(power=POWER, scale=SCALE), law='tilt', rules=dict(step=5, door_height=1.25), look=dict(tone='aces', bloom=.10), far=220, bottom=-60, film_path='film_path.json', sound=dict(tone='pool', step='tile', level=.5), keys=[['Shift, Space', 'run, jump. In the water: swim up'], ['G', 'down is where the floor is, or down is where the water says'], ['1 to 9', '0, 15, 30, 35, 45, 60, 70, 90 and 120 degrees'], ['P', 'go the way the film goes, or get out'], ['F', 'fly (Shift: faster, Space and C: up and down)']], zones=Z, views=V)
    (OUT / 'scene.json').write_text(json.dumps(J, separators=(',', ':'))); print('MB', sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6)
main()
