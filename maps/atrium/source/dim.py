"""Every measure of the atrium, in metres, z up. Origin: middle of the lobby floor, which is also where the model stands.
The model is this same building at 1:24, so a point p of the building is  MZ + p * K  in the model."""
import numpy as np
K = 1 / 24; MZ = np.array([0., 0., .60])                      # scale of the model and height of its lobby floor above ours
VX, VY, VR = 9.0, 13.5, 1.2                                   # half size of the void, corner radius
GD = 3.0; WX, WY = VX + GD, VY + GD                           # gallery depth, outer walls
Z1, Z2, ZC = 3.9, 7.5, 11.1                                   # gallery floors, ceiling
SLAB = .45; PT = .34; PTOP = .92                              # slab, parapet thickness and height
OX, OY = 8.25, 12.75; ZL = 11.70                              # roof opening (half), underside of the lid
BAY = 4.5; LB = [-13.5, -9, -4.5, 0, 4.5, 9, 13.5]; SB = [-9, -4.5, 0, 4.5, 9]       # bay centres, long and short sides
COL_L = [-11.25, -6.75, -2.25, 2.25, 6.75, 11.25]; COL_S = [-6.75, -2.25, 2.25, 6.75]; COLD = .74; COLR = .29
COR = dict(y=-4.5, w=1.9, h=2.45, x0=-20.0)                   # corridor off the first gallery, west
RISE = Z1 / 23; TREAD = .30; SY = (-11.9, -10.3); SX = -9.0; LAND = 1.2
STAIR_END = SX + 10 * TREAD + LAND + 11 * TREAD               # x of the last riser
PIT = dict(cx=0., cy=8.2, hx=4.5, hy=3.2, r=.9, z=-.54, gap=1.1)
PL = dict(x=.66, y0=-.94, y1=.82, z=.545)                     # plinth of the model: half width, south and north ends, top
def stair_z(x):
    """height of the walking line over the stair"""
    x = np.asarray(x, float); a = SX + 10 * TREAD; b = a + LAND; zl = Z1 - 11 * RISE
    return np.where(x < SX, Z1, np.where(x < a, Z1 + (zl - Z1) * (x - SX) / (a - SX), np.where(x < b, zl, np.where(x < STAIR_END, zl * (1 - (x - b) / (STAIR_END - b)), 0.))))
def rrect(hx, hy, r, n=8, cx=0., cy=0.):
    """rounded rectangle, counter clockwise from the middle of the east side: points and outward normals"""
    P, N = [], []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n + 1)): P.append((cx + sx * (hx - r) + r * np.cos(a), cy + sy * (hy - r) + r * np.sin(a))); N.append((np.cos(a), np.sin(a)))
    return np.array(P), np.array(N)
# lamps: (kind, x, y, z, group, level 0..1).  groups: 0 sky (the room above the glass), 1 galleries, 2 lobby, 3 globes and lounge
def lamps():
    L = []; dead = {(Z1, 3), (Z1, 8), (Z2, 1), (Z2, 6), (Z2, 10), (Z2, 15)}
    ring = [(-VX - 1.75, y) for y in LB[::-1]] + [(x, -VY - 1.75) for x in SB] + [(VX + 1.75, y) for y in LB] + [(x, VY + 1.75) for x in SB[::-1]]
    for z, top in ((Z1, Z2 - SLAB), (Z2, ZC)):
        for i, (x, y) in enumerate(ring): L.append(('can', x, y, top, 1, 0. if (z, i) in dead else 1.))
    for i, (x, y) in enumerate(ring): L.append(('can', x, y, Z1 - SLAB, 2, 0. if i in (2, 17) else 1.))
    for x in (-13.2, -17.2): L.append(('cor', x, COR['y'], Z1 + COR['h'], 1, 1. if x > -15 else .35))
    g = np.random.default_rng(4)
    for i in range(13): a = i * 2.39996; r = .42 * np.sqrt(i + .4); L.append(('globe', .0 + r * np.cos(a) * 1.15, 8.67 + r * np.sin(a), 5.2 + 3.4 * ((i * .618) % 1) + g.uniform(-.1, .1), 3, 0. if i == 7 else 1.))
    return L
