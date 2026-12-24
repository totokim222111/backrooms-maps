"""dim.py: measures, frames and motion of the three shells. Metres, seconds of the film.
Every shell is built in its own frame: spin axis = z, a place on the inside is (phi, z, h): h metres above the ground of radius R, up = towards the axis.
master frame of a world = frame of shell A. A world's outside is the globe that hangs in the middle of shell C of the next bigger world (K times bigger)."""
import numpy as np
X, Y, Z = np.eye(3); unit = lambda a: np.asarray(a, float) / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
# ---- radii
RA = 200.; RB_OUT = 60.; RB = 55.; RW = 52.3; RD = 51.7; RC_OUT = 18.; RC = 14.2; ZC = 10.; RG = .25          # ground A | ceiling-tile ball | pool bottom, water, deck | glass-brick ball | carpet, half length | globe
RA_OUT = 225.; K = RA_OUT / RG                                                                                # 900
HA = 42.; ZA = 206.                                                                                           # polar opening of A: radius, z
NA = 12; NB = 8                                                                                               # cells round shell A (30 degrees) and B (45 degrees)
# terraces of A: from z (each side), ground radius
TA = [(0., 200.), (46., 196.5), (74., 188.), (100., 175.), (124., 157.), (146., 134.), (166., 108.), (184., 80.), (198., 56.), (ZA, HA)]
# floors of B: pool bottom, deck and galleries
TB = [(0., 55.), (16.5, RD), (24., 48.2), (30.5, 43.6), (36.5, 37.4), (42., 29.4), (46.6, 19.8), (50.4, 10.8), (52.6, 6.)]
def rA(z): z = abs(z); return [r for a, r in TA if z >= a - 1e-9][-1]
def rB(z): z = abs(z); return [r for a, r in TB if z >= a - 1e-9][-1]
# ---- motion: angles of the shells against the one around them
T_END = 500.; T_STOP = 420.                                                                                   # the ground stops at 3:00, seven minutes after the first words
WB, WC, WG = 2 * np.pi * 16 / (T_STOP + 2.5), 2 * np.pi * 32 / (T_STOP + 2.5), 2 * np.pi / 40.      # whole turns until everything stands: the end shows the same picture as the beginning
def spun(t, w, t0=T_STOP - 2., d=9.):
    """turned angle; the spin runs out within d seconds from t0"""
    t = np.asarray(t, float); u = np.clip((t - t0) / d, 0, 1); return w * (np.minimum(t, t0) + d * (u - u ** 3 + u ** 4 / 2))          # speed 1 - 3u^2 + 2u^3
def rate(t, t0=T_STOP - 2., d=9.): u = np.clip((t - t0) / d, 0, 1); return 1 - 3 * u * u + 2 * u ** 3
def rotz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
BASE_B = np.stack([Y, Z, X], 1)                    # frame B in A: its z is A's x, so the pole of B hangs over phi = 0 of A
BASE_C = np.stack([Z, X, Y], 1)                    # frame C in B: its z is B's y, over phi = 90 degrees of B
BASE_G = np.stack([Y, Z, X], 1)                    # frame of the globe in C: its poles point along C's x (so over phi = 0 and 180)
PB0, PC0 = 0., 0.
def frames(t):
    """rotations shell -> master frame of its world: A, B, C, globe"""
    B = BASE_B @ rotz(PB0 + spun(t, WB)); C = B @ BASE_C @ rotz(PC0 + spun(t, WC)); return np.eye(3), B, C, C @ BASE_G @ rotz(spun(t, WG))
def cyl(phi, z, r): return np.stack(np.broadcast_arrays(r * np.cos(phi), r * np.sin(phi), z), -1)
def local(phi):
    """axes of a person who stands at phi: along the spin, along z, up"""
    c, s = np.cos(phi), np.sin(phi); return np.array([-s, c, 0.]), np.array([0, 0, 1.]), np.array([-c, -s, 0.])
def stand(phi, z, r, yaw=0., k=1.):
    """4x4: thing standing on radius r at (phi, z); its x runs along the street (yaw 0), its z is up. right handed: (along, -axis, up)"""
    a, b, u = local(phi); b = -b; c, s = np.cos(yaw), np.sin(yaw); M = np.eye(4); M[:3, 0] = (a * c + b * s) * k; M[:3, 1] = (-a * s + b * c) * k; M[:3, 2] = u * k; M[:3, 3] = cyl(phi, z, r); return M
