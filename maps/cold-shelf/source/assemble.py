"""python assemble.py    all shapes -> data/geo.npz + data/geo.json"""
import json, time, numpy as np, town, kitchen; from kit import *
t = time.time(); O = town.build(); kitchen.build(); J = []; L = []; nv = nf = 0
for n, o in O.items():
    for look, m in o['looks'].items():
        assert np.isfinite(m['P']).all() and np.isfinite(m['N']).all(), n; assert m['F'].max() < len(m['P'])
        a = m['P'][m['F']]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ok = np.linalg.norm(fn, axis=1) > 1e-9; F = m['F'][ok]; s = (fn[ok] * m['N'][F].mean(1)).sum(1)
        if (s < 0).mean() > .02 and look != 'feather': print(f'  {n}/{look}: {(s < 0).mean():.1%} of the faces look the wrong way')
        if o['zone'] == 'out': c = m['P'][F].mean(1); k = ~((abs(c[:, 0]) < 47) & (abs(c[:, 2]) < 99) & (c[:, 1] > 2)); F, s = F[k], s[k]                        # the inside is deeper than the outside: nothing of the kitchen may stand in it
        F = np.where((s < 0)[:, None] & (look != 'feather'), F[:, ::-1], F)
        J.append(dict(name=n, look=look, zone=o['zone'], move=o['move'], v=[nv, len(m['P'])], i=[nf * 3, len(F) * 3], lo=m['P'].min(0).round(3).tolist(), hi=m['P'].max(0).round(3).tolist())); L.append({**m, 'F': F}); nv += len(m['P']); nf += len(F)
A = join(L); np.savez('data/geo.npz', **A); json.dump(dict(objects=J, mats=MATS, lamps=[list(map(float, p)) for p in town.LAMPS], hall=kitchen.CLAMPS), open('data/geo.json', 'w')); print(f'{len(J)} pieces, {nv/1e6:.2f} M points, {nf/1e6:.2f} M triangles, {time.time()-t:.0f} s')
for z in ('in', 'out', 'door'): print(z, sum(j['v'][1] for j in J if j['zone'] == z))
