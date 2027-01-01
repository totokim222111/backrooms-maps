"""dim.py: measures. Metres. Room frame: x downhill (right of the walker), y along the way, z away from the floor. World: Z up, gravity -Z, the way runs along Y.
Room r is turned by TH[r] about the line through the middles of all doors, so the doors make a spiral and every water stays level."""
import numpy as np
ZC, DW, DH, WALL = 1.25, .75, 2.5, .25                                         # height of the turning line over the floor, half width and height of a door, half thickness of a wall
#        name       xU   xD    L    H
ROOMS = [('flat',    6.,  8.,  9.5, 4.0), ('flat',  6.,  8.,  9.0, 4.0), ('flat',  6.,  8.,  9.0, 4.0), ('cols',  9., 13., 12.0, 3.8), ('tunnel', 2.4, 3.4, 13.0, 3.6),
         ('kids',    7., 12., 12.0, 5.2), ('beds', 13., 22., 16.0, 6.4), ('balls', 10., 16., 12.0, 5.0), ('signs', 15., 8., 13.0, 4.6), ('vee', 8.4, 1.25, 12.0, 9.65),
         ('showers', 3.,  9.,  9.0, 3.2), ('gap',   4., 27., 12.0, 5.0), ('hall',  9., 38., 20.0, 11.), ('round', 2.6, 2.6, 13.0, 3.8), ('tower', 5., 31., 14.0, 14.),
         ('flat',    6.,  8.,  9.5, 4.0), ('cols',  5., 14., 12.0, 3.8), ('prints', 3., 15., 12.0, 4.2), ('well',  3.4, 28., 10.5, 3.6)] + [('flat', 6., 8., 9.0, 4.0)] * 6
N = len(ROOMS); TH = np.arange(N) * 5.; NAME = [r[0] for r in ROOMS]; XU, XD, LEN, H = (np.array([r[k] for r in ROOMS]) for k in (1, 2, 3, 4))
Y0 = np.r_[0, np.cumsum(LEN + 2 * WALL)][:-1]; Y1 = Y0 + LEN; C, S = np.cos(np.radians(TH)), np.sin(np.radians(TH))
def W(r):
    """room frame -> world"""
    M = np.eye(4); M[:3, :3] = [[C[r], 0, S[r]], [0, 1, 0], [-S[r], 0, C[r]]]; M[:3, 3] = -ZC * S[r], Y0[r], -ZC * C[r]; return M
def w(r, x, y, z): return np.stack(np.broadcast_arrays(x * C[r] + (np.asarray(z) - ZC) * S[r], np.asarray(y) + Y0[r], -np.asarray(x) * S[r] + (np.asarray(z) - ZC) * C[r]), -1)
def loc(r, p): p = np.asarray(p, float); q = p[..., 1] - Y0[r]; return np.stack([p[..., 0] * C[r] - p[..., 2] * S[r], q, p[..., 0] * S[r] + p[..., 2] * C[r] + ZC], -1)
def room_at(y): return int(np.clip(np.searchsorted(Y0 - WALL, y, 'right') - 1, 0, N - 1))
# pools sunk into the floor: x0 x1 y0 y1 depth
POOL = {'flat': [(1.7, 7.2, 1.2, -1.2, 1.35)], 'cols': [(1.3, 13., 0., 0., .55)], 'tunnel': [(1.0, 2.6, 0., 0., .7)], 'kids': [(2.2, 10.5, 1.4, -1.4, .8)], 'beds': [(9., 21., 1.6, -1.6, 1.7)], 'balls': [(3., 14.5, 1.2, -1.2, 1.2)], 'signs': [(2.4, 7.2, 1.2, -1.2, 1.2)],
        'gap': [(12., 26., 1.2, -1.2, 1.6)], 'hall': [(3.2, 36., 3., -3., 2.2)], 'tower': [(9., 30., 1.6, -1.6, 4.)], 'prints': [(5., 14., 1.2, -1.2, 1.3)], 'well': [(1.9, 27.4, 1.7, -1.7, 2.0)]}
def pools(r): return [(a, b, c, LEN[r] + d if d <= 0 else d, e) for a, b, c, d, e in POOL.get(NAME[r], [])]
# water: area of the cut through the pool, m2 (kept from room to room as far as it goes); poured into the lowest place there is
AREA = {'flat': 6.6, 'cols': 12.5, 'tunnel': 1.25, 'kids': 5.6, 'beds': 17., 'balls': 11., 'signs': 5.0, 'vee': .05, 'showers': .8, 'gap': 14., 'hall': 34., 'round': .20, 'tower': 60., 'prints': 9., 'well': 26.}
AR = {16: 7.0, 15: 5.0}
def level(r):
    d = .02 if XD[r] < 20 else .05; x = np.arange(-XU[r], XD[r], d) + d / 2; pl = pools(r); zs = [np.arange(0, H[r], d) + d / 2]; Q = []
    X, Z = np.meshgrid(x, zs[0]); Q.append(-X * S[r] + (Z - ZC) * C[r])
    if NAME[r] == 'round': k = np.hypot(X, Z - ZC) < 2.05; Q = [Q[0][k]]
    if NAME[r] == 'tunnel': k = (Z < 1.7) | (np.hypot(X - .5, (Z - 1.7)) < 2.9); Q = [Q[0][k]]
    for a, b, _, _, e in pl: X, Z = np.meshgrid(np.arange(a, b, d) + d / 2, np.arange(-e, 0, d) + d / 2); Q.append(-X * S[r] + (Z - ZC) * C[r])
    q = np.sort(np.concatenate([a.ravel() for a in Q])); return float(q[min(int(AR.get(r, AREA[NAME[r]]) / d ** 2), len(q) - 1)])
LEV = np.array([level(r) for r in range(N)])
if __name__ == '__main__':
    for r in range(N): print(r, NAME[r], TH[r], 'y', round(Y0[r], 2), round(Y1[r], 2), 'water', round(LEV[r], 2), 'low corner', np.round(w(r, XD[r], 0, 0)[[0, 2]], 2), 'edge of the water on the floor x =', round((-LEV[r] - ZC * C[r]) / max(S[r], 1e-6), 2))
