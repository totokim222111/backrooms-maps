"""Every measure of The Sixth Floor, in metres.  The place is the inside of a cube; each of its six faces is ground.
World axes: z up for floor 1, origin in the middle of the cube."""
import numpy as np
H, R = 128., 20.; F = H - R; ARC = np.pi / 2 * R                                   # half side, radius of the round edges, half of the flat part, length of an edge
FACE = {1: ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 2: ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), 3: ((0, 0, -1), (0, 1, 0), (1, 0, 0)), 4: ((1, 0, 0), (0, 0, 1), (0, -1, 0)), 5: ((1, 0, 0), (0, 0, -1), (0, 1, 0)), 6: ((-1, 0, 0), (0, 1, 0), (0, 0, -1))}      # ex, ey, up
FACE = {k: np.array(v, float) for k, v in FACE.items()}
def ground(k, u, v, h=0., yaw=0.):
    """4x4 matrix of a thing that stands on face k at (u, v), h metres up, turned by yaw (degrees).  u or v beyond +-F run up the round edge"""
    ex, ey, up = FACE[k]; p = -up * H; r = np.stack([ex, ey, up], 1)
    def edge(c, e):
        s = np.sign(c); d = min(max(abs(c) - F, 0.), ARC); a = d / R; return s * F + s * R * np.sin(a), R * (1 - np.cos(a)), s * a
    if abs(u) > F: x, y, a = edge(u, ex); p = p + ex * x + up * y + ey * v; c, s = np.cos(a), np.sin(a); r = np.stack([ex * c + up * s, ey, up * c - ex * s], 1)
    elif abs(v) > F: x, y, a = edge(v, ey); p = p + ey * x + up * y + ex * u; c, s = np.cos(a), np.sin(a); r = np.stack([ex, ey * c + up * s, up * c - ey * s], 1)
    else: p = p + ex * u + ey * v
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); M = np.eye(4); M[:3, :3] = r @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); M[:3, 3] = p + r[:, 2] * h; return M
# ------------------------------------------------ the ring 1 > 2 > 6 > 3 > 1: s metres along the road, y across, h up
SIDE = 2 * F + ARC; RING = 4 * SIDE; ORDER = (1, 2, 6, 3)
def ring(s):
    """face, u on that face, angle turned.  s = x on floor 1"""
    q = s + F; k = int(np.floor(q / SIDE)); r = q - k * SIDE; a = k * np.pi / 2; return (ORDER[k % 4], r - F, a + max(r - 2 * F, 0.) / R)
def ring_xyz(s, y, h):
    """vectorised: ring coordinates -> world, and the angle"""
    s, y, h = np.broadcast_arrays(*(np.asarray(v, float) for v in (s, y, h))); q = s + F; k = np.floor(q / SIDE); r = q - k * SIDE; e = np.clip(r - 2 * F, 0, None) / R; u = np.minimum(r, 2 * F) - F
    x, z = np.where(e > 0, F + (R - h) * np.sin(e), u), np.where(e > 0, -F - (R - h) * np.cos(e), -H + h); a = k * np.pi / 2; c, t = np.cos(a), np.sin(a); return np.stack([x * c - z * t, y, x * t + z * c], -1), a + e
S2 = SIDE - F                                                                        # ring coordinate where the flat part of floor 2 begins (world z = -F)
S6 = 2 * SIDE - F; S3 = 3 * SIDE - F
# ------------------------------------------------ cross section of the ring, y
ROAD = (-12.5, -3.5); WALK_S = (-16., -12.5); WALK_N = (-3.5, -.6); CANAL = (0., 12.); QUAY = (12., 15.5); WATER = -1.1; DEEP = -2.4
# ------------------------------------------------ the start: a corridor that has been cut open
CORR = dict(x=80., w=3., h=2.9, y0=-41., y1=-24.); HOUSE = dict(x0=70.5, x1=89.5, y0=-41., y1=-24., floors=3, fh=3.4)
AVENUE = dict(x=80., road=(84., 91.), canal=(67., 76.))
# ------------------------------------------------ the window in floor 4 and the sun in it
WIN = dict(x0=-90., x1=90., z0=-96., z1=40., nx=6, nz=4, t=3.2, d=5.)
SUN = np.array([-.22, .92, .32]); SUN /= np.linalg.norm(SUN)
# ------------------------------------------------ concourse hall on floor 2, own coordinates 0..30; its platform (z = 6) is level with the street
HALL = dict(s0=S2 + 4., y0=-50., L=30., street=6., q=12., l=6., stair=(18., 20.2, 22.4), step=.25, door=(16., 2.4, 2.9), bridge=(24.5, 27., 20.))
def hall(x, y, z): """hall -> ring coordinates"""; return HALL['s0'] + np.asarray(x, float), HALL['y0'] + np.asarray(y, float), np.asarray(z, float) - HALL['street']
# ------------------------------------------------ the lift: along floor 2's up, then to floor 6
LIFT = dict(x=-10., y=-18.2, z=-F + 4. + 3., cab=(2.2, 2.2, 2.5)); TOWER = dict(y=-23., half=3., storey=4.)
GAP = 24.                                                                            # radius of the part in the middle where nothing falls
def gravity(p):
    """unit vector in which things fall at p (n, 3), zero in the middle"""
    p = np.atleast_2d(np.asarray(p, float)); q = np.clip(p, -F, F); d = p - q; n = np.linalg.norm(d, axis=1); g = np.zeros_like(p); o = n > 1e-6; g[o] = d[o] / n[o][:, None]; i = ~o; k = np.abs(p).argmax(1); g[i, k[i]] = np.sign(p[i, k[i]]); g[np.linalg.norm(p, axis=1) < GAP] = 0; return g
if __name__ == '__main__':
    for s in (-50, 80, 108, 120, S2, S2 + 20, S6, S6 + 60): k, u, a = ring(s); p, b = ring_xyz(s, -8, 1.); print(round(s, 1), k, round(u, 1), np.degrees(a).round(1), p.round(2), ground(k, u, -8, 1.)[:3, 3].round(2), np.degrees(b).round(1))
    print('ring', RING, 'sun elevation', np.degrees(np.arcsin(SUN[2])).round(1))
