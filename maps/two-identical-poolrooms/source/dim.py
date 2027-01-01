"""dim.py: measures. Metres, z up. Every room is drawn upright; what pulls in it is a direction of its own (PULL), so water and lamps may lean while the walls stand straight.
Room frame: x to the right, y towards the outer door, z up; the corridor lies at y < 0. A pair is two copies of one room, PITCH apart along x."""
import numpy as np
HW, RL, RH, WT, PITCH, CD, CH = 4.2, 9.0, 3.6, .4, 9.2, 3.0, 3.1              # half width, length, height of a room; wall; distance of the twins; depth and height of the corridor
X0C, X1C, DYC, DHW, DHH, DTH = -6.4, 15.6, -1.9, .72, 2.3, .35                 # ends of the corridor; its doors: middle, half width, height, half thickness
PLANE = 9.45                                                                   # where the outside begins
CELLS = ['A1', 'B1', 'A2', 'B2', 'A3', 'B3', 'A4', 'B4', 'C1', 'C2', 'C3', 'C4', 'hall', 'grid', 'shaft', 'slope', 'well', 'void', 'star', 'pods', 'drum', 'none']
N = len(CELLS); ID = {n: i for i, n in enumerate(CELLS)}
BASE = {**{p: np.array((0., 60. * p, 0.)) for p in range(4)}, 'hall': np.array((-1000., 0, 0)), 'grid': np.array((1000., 0, 0)), 'shaft': np.array((1000., 1000., 0)), 'slope': np.array((0, 1100., 0)), 'well': np.array((0, -1000., 0)), 'void': np.array((0, 0, 1000.)), 'star': np.array((0, 0, 3000.)), 'pods': np.array((0, 0, -1000.)), 'drum': np.array((0, 0, -1000.)), 'none': np.array((0, 0, 5000.))}
def org(c):
    """where the frame of a cell stands"""
    c = CELLS[c] if not isinstance(c, str) else c
    return BASE[int(c[1]) - 1] + (np.array((PITCH, 0, 0)) if c[0] == 'B' else 0) if c[0] in 'ABC' and len(c) == 2 else BASE[c]
def cell_at(p):
    """room or corridor in which a place lies"""
    k = int(np.clip(np.round((p[1] - 2.) / 60.), 0, 3)); y = p[1] - 60. * k; return 8 + k if y < -.2 else 2 * k + int(p[0] > PITCH / 2)
# pools: x0 x1 y0 y1 depth
POOL = {1: (-1.2, 3.5, 1.5, 7.2, 1.25), 2: (-1.4, HW, 0., RL, 1.3), 3: (-1.4, 3.5, 1.4, 7.4, 1.2), 4: (-1.2, 3.5, 1.2, 7.8, 1.1)}
A30 = np.radians(30.); LAMPS = {1: [(x, y) for x in (-.1, 2.4) for y in (2.4, 6.2)], 2: [(x, y) for x in (-.3, 2.3) for y in (1.9, 4.6, 7.3)], 3: [(x, y) for x in (-2.7, 1.0) for y in (2.2, 6.4)], 4: [(-2.8, 1.6)]}
CORD = {1: 1.05, 2: 1.0, 3: 1.0, 4: .9}; SCALE = (-3.42, 6.7, 2.78)             # where the balance hangs
def pull(tilt):
    """direction of the pull in the room for a lean of so many radians towards +x"""
    return np.array((np.sin(tilt), 0., -np.cos(tilt)))
def lean(tilt):
    """frame of what hangs: its -z lies along the pull"""
    c, s = np.cos(tilt), np.sin(tilt); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
def area(poly):
    x, z = poly[:, 0], poly[:, 1]; return .5 * abs(np.dot(x, np.roll(z, -1)) - np.dot(z, np.roll(x, -1)))
def under(poly, n, d):
    """part of a convex outline with n.p <= d"""
    o = []; h = poly @ n - d
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; ha, hb = h[i], h[(i + 1) % len(poly)]
        if ha <= 0: o.append(a)
        if ha * hb < 0: o.append(a + (b - a) * ha / (ha - hb))
    return np.array(o) if len(o) > 2 else np.zeros((0, 2))
def fill(p, tilt, A):
    """plane n.p = d (room frame) under which the cross section x z of room p holds the area A"""
    x0, x1, _, _, dp = POOL[p]; parts = [np.array([(x0, -dp), (x1, -dp), (x1, 0), (x0, 0)], float), np.array([(-HW, 0), (HW, 0), (HW, RH), (-HW, RH)], float)]; n = -pull(tilt)[[0, 2]]; lo, hi = -6., 6.
    for _ in range(48):
        m = (lo + hi) / 2; a = sum(area(u) for u in (under(q, n, m) for q in parts) if len(u)); lo, hi = (m, hi) if a < A else (lo, m)
    return -pull(tilt), (lo + hi) / 2
WATER2 = 7.1                                                                   # m2 of water in the cross section of the leaning room: just full when it lies flat
if __name__ == '__main__':
    for t in (0, 10, 20, 30, 40, -20): n, d = fill(2, np.radians(t), WATER2); print(t, np.round(n, 3), round(d, 3), 'height at the right wall', round((d - n[0] * HW) / n[2], 2), 'left', round((d + n[0] * HW) / n[2], 2), 'edge on the floor x =', round(d / n[0], 2) if n[0] else '-')
