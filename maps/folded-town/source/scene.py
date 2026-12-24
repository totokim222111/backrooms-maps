"""scene.py: loads every piece of the film onto the graphics card"""
import os, numpy as np, bake, story as St
from mats import mid
def asset(n):
    z = np.load(f'assets/{n}.npz'); F = z['i']; k = len(F); return dict(v=z['v'], n=z['n'], u=z['u'], c=np.ones((len(z['v']), 3), 'f4'), i=F, m=np.full(k, mid('a_' + n), 'i4'), f=np.zeros(k, 'i4'))
def every(step=.5): return sorted({n for t in np.arange(0, St.END, step) for n in St.names(t)})
def load(S, names=None):
    for n in names or every():
        if n in S.dyn: continue
        if n in St.HAVE: S.add(n, asset(n))
        else: l = f'data/{n}.light.npy'; S.add(n, bake.pack_file(n), l if os.path.exists(l) else None)
