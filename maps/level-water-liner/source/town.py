"""puts every piece in its place. python town.py -> data/geo.npz + data/geo.json + data/lights.json"""
import json, time, numpy as np, atrium as A, corr, props as Q, stern as ST; from kit import *; from dim import *
FACE = dict(man=np.pi / 2, lady=np.pi / 2); OUT = []; LIGHT = {}; g = np.random.default_rng(77)
def add(name, m, look='std', zone='hall', move=None, em=-1, only=None, chunk=0):
    """em: which lamp group feeds this glowing thing. only: 1 or 2, the ship it belongs to"""
    m = join(m) if isinstance(m, (list, tuple)) else m
    if chunk:
        c = m['P'][m['F']][:, :, 1].mean(1); k = np.clip(((c - m['P'][:, 1].min()) / chunk).astype(int), 0, 99)
        for i in np.unique(k): f = m['F'][k == i]; u, inv = np.unique(f, return_inverse=True); add(f'{name}{i}', {**{q: m[q][u] for q in 'PNUMC'}, 'F': inv.reshape(-1, 3)}, look, zone, move, em, only)
        return
    OUT.append((name, look, zone, move, em, only, m))
def build():
    # ---- the hall
    bas = A.basin(); pl, plg, PL = A.poollamps(); w, wl, WL = A.walls(); en, _ = A.ends(); cl, nd, cc = A.clino(); gd, leaf = A.greatdoor(); lad = Q.ladder(); X = POOL['x']
    fix = [turn(lad, (s * X, y, 0), np.pi if s > 0 else 0.) for s in (-1, 1) for y in (26.5, 74.5)]; fix = [turn(lad, (s * (X - 0.), y, 0), 0. if s > 0 else np.pi) for s in (-1, 1) for y in (26.5, 74.5)] + [Q.board()]
    for i, (x, y) in enumerate([(s * 14.1, y) for s in (-1, 1) for y in (13., 39., 65., 84.)] + [(-3.2, LY - 1.2), (3.2, LY - 1.2)]): fix.append(turn(Q.palm(i), (x, y, DECK if i < 8 else 4.0), g.uniform(0, 6)))
    by = Q.buoy(); fix += [turn(by, (s * (COLX - .50) , y, 1.75), np.pi / 2) for s in (-1, 1) for y in COLY[1::2]]
    add('hall', A.floors() + bas + pl + A.balconies() + A.columns() + w + en + cl + gd + A.stairs() + fix, chunk=13.); add('vault', A.roof()[1:], chunk=13.); add('glass', A.roof()[0], look='roofglass')
    z = [float(floorz(y)) for y in PORT]; pg = [turn(lathe([(PR + .0, -.36), (.004, -.36)], 'glassdark', 72), (0, y, q)) for y, q in zip(PORT, z)]; add('portglass', pg, look='pane')
    add('lampwall', wl, look='emit', em=0); add('lamppool', plg, look='emit', em=1)
    add('needle', nd, move='needle'); add('leafL', leaf[0], move='leafL'); add('leafR', leaf[1], move='leafR')
    b, cr, em = Q.chandelier()
    add('chand', b, zone='dyn', move='chand'); add('chandglass', cr, look='crystal', zone='dyn', move='chand'); add('chandlamp', em, look='emit', zone='dyn', move='chand', em=2)
    LIGHT['wall'] = [(*p[:2], p[2] + .1, 0) for p in WL if p[2] % 1 > -1 and abs(p[0]) > 21.9]; LIGHT['wall'] = [((abs(x) - .14) * np.sign(x), y, zz + .02, 0) for x, y, zz, _ in LIGHT['wall']]; LIGHT['down'] = [(p[0], p[1], p[2] - .07) for p in WL if abs(p[0]) < 21.9]; LIGHT['pool'] = [(x - s * .09, y, zz, -s) for x, y, zz, s in PL]
    # ---- the corridors and the open cabin
    R = corr.build(); lp = []
    for n in ('corS', 'corX', 'corP'): m, l, p = R[n]; add(n, m, zone='cor', chunk=0 if n == 'corX' else 14.); add(n + 'lamp', l, look='emit', zone='cor', em=0) if 0 else None; lp += [(n, *q) for q in p]
    lens = {n: R[n][1] for n in ('corS', 'corX', 'corP')}; [add(n + 'lamp', lamp(m, (1., .80, .50), 1.), look='emit', zone='cor', em=0) for n, m in lens.items()]
    add('corends', [R['ends'], R['jambS'], R['jambP']], zone='cor'); cb, cs, cp = corr.cabin(); add('cabin', cb, zone='cor'); add('cabinlamp', cs, look='emit', zone='cor', em=0); add('outwall', corr.outwall(), zone='own', move='outwall', look='std'); LIGHT['cor'] = [(x, y, zz - .13) for _, x, y, zz in lp]; LIGHT['cabin'] = [cp]
    L = corr.leaf(); rg = lathe([(corr.HR, .0), (.004, .0)], 'glassdark', 40); add('door', turn(L, (0, 0, 0)), zone='dyn', move='door'); add('doorglass', turn(rg, (0, -.026, 1.52), rx=np.pi / 2), look='pane', zone='dyn', move='door'); add('hatches', L, zone='dyn', move='hatch'); add('hatchglass', turn(rg, (0, -.026, 1.52), rx=np.pi / 2), look='pane', zone='dyn', move='hatch'); w0 = CAB; add('cabglass', turn(lathe([(.335, 0), (.004, 0)], 'glassdark', 40), (w0['x1'] + .06, 46.9, 5.55), 0, 0, -np.pi / 2), look='pane', zone='cor')
    # ---- the things that move
    add('lounger', Q.lounger(), zone='dyn', move='lounger'); add('table', Q.table(), zone='dyn', move='table'); add('coupe', Q.coupe(), look='crystal', zone='dyn', move='coupe'); add('wine', Q.wine(), look='wine', zone='dyn', move='wine'); add('winebody', Q.winebody(), look='wine', zone='dyn', move='coupe'); add('piano', Q.piano(), zone='dyn', move='piano'); add('ring', Q.buoy(), zone='dyn', move='ring')
    for who, tall in (('man', 1.84), ('lady', 1.76)): add(who, turn(Q.person(who, tall)[0], (0, 0, 0), FACE[who]), zone='dyn', move=who)
    # ---- the second ship only
    t, tl, TP = ST.troffers(); add('troffer', t, only=2); add('trofflamp', tl, look='emit', em=5, only=2); LIGHT['troff'] = TP
    lo, ll, gl = ST.lounge(); te, tl = ST.terrace(); add('lounge', lo, zone='stern', only=2); add('loungelamp', ll, look='emit', zone='stern', em=0, only=2); add('lounglass', gl, look='pane', zone='stern', only=2); add('terrace', te, zone='stern', only=2); add('terracelamp', tl, look='emit', zone='stern', em=0, only=2)
    LIGHT['lounge'] = [(x, y, 7.92) for y in np.arange(LY + .3 + 3.2, 122, 3.2) for x in (-8, -4, 0, 4, 8)]; LIGHT['terrace'] = [(x, 123.5, 7.84) for x in (-9, -3, 3, 9)]
    ex, el = ST.exterior(); add('ext', ex, zone='ext'); add('extlamp', el, look='emit', zone='ext', em=0)
if __name__ == '__main__':
    t = time.time(); build(); J = []; L = []; nv = nf = 0
    for n, look, zone, move, em, only, m in OUT:
        assert np.isfinite(m['P']).all() and np.isfinite(m['N']).all(), n; assert m['F'].max() < len(m['P']); a = m['P'][m['F']]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ok = np.linalg.norm(fn, axis=1) > 1e-10; F = m['F'][ok]; s = (fn[ok] * m['N'][F].mean(1)).sum(1)
        if (s < 0).mean() > .02: print(f'  {n}/{look}: {(s < 0).mean():.1%} of the faces look the wrong way')
        F = np.where((s < 0)[:, None], F[:, ::-1], F); J.append(dict(name=n, look=look, zone=zone, move=move, em=em, only=only, v=[nv, len(m['P'])], i=[nf * 3, len(F) * 3], lo=m['P'].min(0).round(3).tolist(), hi=m['P'].max(0).round(3).tolist())); L.append({**m, 'F': F}); nv += len(m['P']); nf += len(F)
    M = join(L); np.savez('data/geo.npz', **M); json.dump(dict(objects=J, mats=MATS), open('data/geo.json', 'w')); json.dump({k: np.array(v, float).round(4).tolist() for k, v in LIGHT.items()}, open('data/lights.json', 'w')); print(f'{len(J)} pieces, {nv/1e6:.2f} M points, {nf/1e6:.2f} M triangles, {time.time()-t:.0f} s', {k: len(v) for k, v in LIGHT.items()})
