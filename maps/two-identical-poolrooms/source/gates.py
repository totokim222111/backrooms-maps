"""gates.py: state of the whole building for one picture: planes of water, light, air, sheets to other places. Everything in the frame of its room; full() turns it into what the shader reads"""
import numpy as np
from dim import *
from parts import rot
NP, NL = 16, 55; TILT = np.eye(4); TILT[:3, :3] = [[np.cos(A30), 0, np.sin(A30)], [0, 1, 0], [-np.sin(A30), 0, np.cos(A30)]]
def tr(v): M = np.eye(4); M[:3, 3] = v; return M
XL, XR = X0C - DTH, X1C + DTH
AIR = {**{c: (.55, .66, .68, .006) for c in ('A1', 'B1', 'C1')}, **{c: (.57, .66, .66, .006) for c in ('A2', 'B2', 'C2')}, **{c: (.30, .50, .70, .006) for c in ('A3', 'B3', 'C3')}, **{c: (.10, .135, .14, .006) for c in ('A4', 'B4', 'C4')}, 'hall': (.62, .74, .78, .0042), 'grid': (.48, .60, .64, .0050), 'shaft': (.46, .58, .62, .0070), 'slope': (.60, .73, .80, .0042), 'well': (.26, .38, .46, .0070), 'void': (0, 0, 0, 0.), 'star': (0, 0, 0, 0.), 'pods': (.20, .30, .37, .0030), 'drum': (.20, .30, .37, .003), 'none': (0, 0, 0, 0)}
OUT = {'A1': 'hall', 'B1': 'shaft', 'A2': 'slope', 'B2': 'grid', 'A3': 'void', 'B3': 'well', 'A4': 'shaft', 'B4': 'star'}
WAY = {'shaft': (0, 0, 1, 20.), 'grid': (-1, 0, 0, 72.), 'well': (0, 0, -1, 15.)}      # how the outside goes by for a room that has gone s metres
LINK = {('C2', 'R'): ('C1', 'L'), ('C1', 'R'): ('C2', 'R'), ('C2', 'L'): ('C3', 'R'), ('C3', 'L'): ('C4', 'R'), ('C4', 'L'): ('C2', 'L'), ('C1', 'L'): ('C2', 'R'), ('C3', 'R'): ('C2', 'L'), ('C4', 'R'): ('C3', 'L')}
def leave(a, ea, b, eb):
    """matrix from the corridor a at its end ea to the corridor b at its end eb"""
    A, B = org(a) + ((XR if ea == 'R' else XL), DYC, 0), org(b) + ((XR if eb == 'R' else XL), DYC, 0); R = np.eye(4) if ea != eb else rot(180.); return tr(B) @ R @ tr(-A)
class State:
    """one moment. way: cell -> (s0, s1) of a running room; door: cell -> how far its outer door is open 0..1; looks: cell -> how many looks for a smeared outside"""
    def __init__(s, clock=0.):
        s.clock = {c: clock for c in CELLS}; s.water = {}; s.door = {}; s.way = {}; s.out = dict(OUT); s.link = dict(LINK); s.blobs = {}; s.ev = []; s.looks = {'A4': 6}; s.tint = {}; s.unrest = {}; s.level = {}; s.shift = {'A4': .55}; s.star = (24., .0042)
        for c in ('A1', 'B1'): s.water[c] = ((0, 0, 1), -.12)
        for c in ('A2', 'B2'): s.water[c] = fill(2, A30, WATER2)
        for c in ('A4', 'B4'): s.water[c] = ((0, 0, 1), -.14)
    def full(s):
        og = np.array([org(c) if c in BASE or len(c) == 2 else 0 * X_ for c in CELLS]); rw = np.zeros((N, 4), 'f4'); rw[:, 1] = 1.; rw[:, 2] = 1.; rw[:, 3] = .8; rw[12:, 3] = .5; wp = np.zeros((N, 4), 'f4'); wp[:] = (0, 0, 1, -1e4); fg = np.array([AIR[c] for c in CELLS], 'f4'); dl = np.zeros((N, 4), 'f4')
        for i, c in enumerate(CELLS):
            if c in s.water: n, d = s.water[c]; n = np.asarray(n, float); wp[i] = (*n, d + n @ og[i])
            rw[i, 1] = s.unrest.get(c, 1. if i < 12 else 1.4); rw[i, 2] = s.level.get(c, 1.); q = s.door.get(c, 0.); dl[i, :3] = q * np.asarray(s.tint.get(c, (1, 1, 1)), float); dl[i, 3] = s.clock[c]
        if 'A3' in s.clock: rw[[4, 5, 6, 7, 10, 11], 3] = 0., 0., .5, .5, 0., .5
        P = np.zeros((6, NP, 4), 'f4')
        for i in range(8):
            c = CELLS[i]; o = s.out[c]; M = tr(BASE[o]) @ (TILT if o == 'slope' else np.eye(4)) @ tr(-(og[i] + (0, PLANE, 0))); P[:3, i] = M[:3]; w = WAY.get(o); P[3, i] = w if w else 0; a, b = s.way.get(c, (0., 0.)); P[4, i] = (a, b, ID[o], s.shift.get(c, 0.)); P[5, i, 0] = s.looks.get(c, 1); P[5, i, 1] = min(1., s.door.get(c, 0.) * 25.)          # a shut door shows nothing of what waits behind it, not even through a slit
        for k in range(4):
            for e, en in enumerate('LR'): t = s.link.get((f'C{k + 1}', en)); i = 8 + 2 * k + e; P[4, i, 2] = ID['none']; P[:3, i] = tr(BASE['none'])[:3]; P[5, i, :2] = 1; (P[:3].__setitem__((slice(None), i), leave(f'C{k + 1}', en, *t)[:3]), P[4].__setitem__((i, 2), ID[t[0]])) if t else None
        bl = np.zeros((28, 4), 'f4')
        for c, b in s.blobs.items(): k = ID[c] - 4; bl[14 * k:14 * k + len(b)] = b
        ev = np.zeros((24, 4), 'f4')
        for i, (c, x, y, t, a) in enumerate(sorted(s.ev, key=lambda q: -q[3])[:24]): ev[i] = (x + 64 * ID[c], y, t, a)
        return dict(og=og, rw=rw, wp=wp, fg=fg, dl=dl, pA=P[0], pB=P[1], pC=P[2], pD=P[3], pE=P[4], pF=P[5], bl=bl, hv=(*s.star, 0, 0), bm=(2.35, .0284, 3.4, .052), ev=ev)
X_ = np.zeros(3)
